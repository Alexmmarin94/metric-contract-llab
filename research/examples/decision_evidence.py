"""Reproduce the observed figures in two cases where correct SQL can mislead."""

import argparse
from fractions import Fraction
import json
from pathlib import Path

import duckdb


def taxi_summary(connection, path):
    return connection.execute("""
        SELECT payment_type, count(*) AS trips, count(tip_amount) AS stored_tips,
               count_if(tip_amount = 0) AS stored_zeros, avg(tip_amount) AS mean_stored_tip
        FROM read_parquet(?)
        WHERE lpep_pickup_datetime >= '2024-01-01'
          AND lpep_pickup_datetime < '2024-02-01'
          AND payment_type IN (1, 2) AND fare_amount > 0
        GROUP BY payment_type ORDER BY payment_type
    """, [str(path)]).fetchall()


def experiment_summary(connection, path):
    rows = connection.execute("""
        SELECT segment, count(*) AS assigned, sum(visit) AS visited,
               sum(conversion) AS purchases,
               sum(conversion) FILTER (WHERE visit = 1) AS purchases_among_visitors
        FROM read_csv_auto(?)
        WHERE segment IN ('Mens E-Mail', 'No E-Mail')
        GROUP BY segment ORDER BY segment
    """, [str(path)]).fetchall()
    (_, sent, sent_visited, sent_bought, sent_bought_visited), (
        _, control, control_visited, control_bought, control_bought_visited
    ) = rows
    assigned_diff = 100 * (Fraction(sent_bought, sent) - Fraction(control_bought, control))
    visitor_diff = 100 * (
        Fraction(sent_bought_visited, sent_visited) - Fraction(control_bought_visited, control_visited)
    )
    return {
        "columns": ["assigned_group", "assigned", "visited", "purchases", "purchases_among_visitors"],
        "groups": rows,
        "difference_pp_assigned": round(float(assigned_diff), 4),
        "difference_pp_among_visitors": round(float(visitor_diff), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--taxi", type=Path, required=True, help="NYC Green Taxi January 2024 Parquet")
    parser.add_argument("--email", type=Path, required=True, help="Hillstrom CSV or CSV.GZ")
    args = parser.parse_args()
    with duckdb.connect() as connection:
        output = {
            "taxi": {
                "columns": ["payment_type", "trips", "stored_tips", "stored_zeros", "mean_stored_tip"],
                "groups": taxi_summary(connection, args.taxi),
            },
            "email_experiment": experiment_summary(connection, args.email),
        }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
