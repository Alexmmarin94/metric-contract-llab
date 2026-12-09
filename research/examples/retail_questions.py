"""Show how a date window and a time-dependent segment affect real retail totals."""

import argparse
from datetime import datetime
from io import BytesIO
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from openpyxl import load_workbook


def read_orders(archive_path):
    """Keep distinct observed, non-cancelled orders with a known customer."""
    with ZipFile(archive_path) as archive:
        sheet_data = BytesIO(archive.read("Online Retail.xlsx"))
    workbook = load_workbook(sheet_data, read_only=True, data_only=True)
    try:
        rows = workbook.active.values
        assert next(rows) == (
            "InvoiceNo", "StockCode", "Description", "Quantity",
            "InvoiceDate", "UnitPrice", "CustomerID", "Country",
        )
        orders = {}
        conflicting_countries = set()
        for invoice, _, _, quantity, placed, price, buyer, country in rows:
            if (
                buyer is None or not isinstance(placed, datetime)
                or str(invoice).upper().startswith("C")
                or quantity is None or price is None or quantity <= 0 or price <= 0
            ):
                continue
            key = (int(buyer), str(invoice))
            existing = orders.get(key)
            row = (placed.isoformat(sep=" "), country)
            if existing is not None and existing[1] != country:
                conflicting_countries.add(key)
                continue
            # Use the earliest observed line time as the order's timestamp.
            if existing is None or row[0] < existing[0]:
                orders[key] = row
        return [
            (buyer, invoice, placed, country)
            for (buyer, invoice), (placed, country) in orders.items()
            if (buyer, invoice) not in conflicting_countries
        ]
    finally:
        workbook.close()


BUYERS = """
WITH window_orders AS (
    SELECT buyer, date(placed) AS day
    FROM orders
    WHERE placed >= '2011-11-09' AND placed < '2011-12-09'
      AND (:country IS NULL OR country = :country)
), days AS (
    SELECT count(DISTINCT buyer) AS buyers FROM window_orders GROUP BY day
)
SELECT
    (SELECT count(DISTINCT buyer) FROM window_orders) AS buyers_in_window,
    (SELECT sum(buyers) FROM days) AS sum_of_daily_buyers
"""

REGULARS = """
WITH ranked_orders AS (
    SELECT buyer, country, placed,
        row_number() OVER (PARTITION BY buyer ORDER BY placed, invoice) AS order_number,
        count(*) OVER (PARTITION BY buyer) AS orders_before_report_cutoff
    FROM orders
    WHERE placed < '2011-12-09'
)
SELECT
    count(*) FILTER (WHERE orders_before_report_cutoff >= 3) AS orders_by_regulars_as_of_report,
    count(*) FILTER (WHERE order_number > 3) AS orders_by_regulars_at_purchase
FROM ranked_orders
WHERE placed >= '2011-11-01' AND placed < '2011-12-01'
  AND (:country IS NULL OR country = :country)
"""

FOLLOW_UP = """
WITH population AS (
    SELECT DISTINCT buyer
    FROM orders
    WHERE placed >= '2011-11-09' AND placed < '2011-12-09' AND country = :country
), histories AS (
    SELECT buyer, count(*) AS observed_orders
    FROM orders
    WHERE placed < '2011-11-09'
    GROUP BY buyer
)
SELECT
    (SELECT count(*) FROM histories WHERE observed_orders >= 3) AS regulars_in_all_history,
    count(*) FILTER (WHERE observed_orders >= 3) AS regulars_among_previous_buyers
FROM population
LEFT JOIN histories USING (buyer)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="UCI Online Retail ZIP containing the original XLSX")
    args = parser.parse_args()
    orders = read_orders(args.archive)
    with sqlite3.connect(":memory:") as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("CREATE TABLE orders (buyer INTEGER, invoice TEXT, placed TEXT, country TEXT)")
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
        result = {}
        for label, country in (("all_countries", None), ("united_kingdom", "United Kingdom")):
            result[label] = dict(connection.execute(BUYERS, {"country": country}).fetchone())
            result[label].update(dict(connection.execute(REGULARS, {"country": country}).fetchone()))
        follow_up = connection.execute(FOLLOW_UP, {"country": "United Kingdom"}).fetchone()
        result["united_kingdom"].update(dict(follow_up))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
