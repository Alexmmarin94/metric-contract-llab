"""Execute approved SQL in DuckDB and cross-check an independent event oracle."""

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256

import duckdb

from .fixtures import Family, Ledger

V1, V2 = "v1", "v2"
REVISIONS = (V1, V2)

QUERIES = {
    Family.ACTIVATION: {
        V1: """SELECT count(*) FILTER (WHERE paid_hours BETWEEN 0 AND 48), count(*)
               FROM events WHERE eligible GROUP BY arm ORDER BY arm""",
        V2: """SELECT count(*) FILTER (
                   WHERE paid_hours BETWEEN 0 AND 48
                     AND (refund_hours IS NULL OR refund_hours < paid_hours OR refund_hours > 168)
               ), count(*) FROM events WHERE eligible GROUP BY arm ORDER BY arm""",
    },
    Family.REVENUE: {
        V1: "SELECT sum(sale) - sum(CASE WHEN posted_day IS NOT NULL THEN refund ELSE 0 END) FROM events",
        V2: "SELECT sum(sale) - sum(CASE WHEN posted_day BETWEEN 1 AND 30 THEN refund ELSE 0 END) FROM events",
    },
    Family.SLA: {
        V1: "SELECT count(*) FILTER (WHERE hours_to_reply <= 4), count(*) FROM events",
        V2: """SELECT count(*) FILTER (WHERE hours_to_reply <= 4), count(*)
               FROM events WHERE NOT auto_check""",
    },
}


@dataclass(frozen=True)
class Reading:
    counts: tuple[tuple, ...]
    value: Fraction
    review: bool


def reading(family, counts):
    if family == Family.ACTIVATION:
        (control, n_control), (variant, n_variant) = counts
        value = Fraction(variant, n_variant) - Fraction(control, n_control)
        review = value >= Fraction(1, 100)
    elif family == Family.REVENUE:
        value = Fraction(counts[0][0])
        review = value < 95_000
    else:
        within, total = counts[0]
        value = Fraction(within, total)
        review = value < Fraction(9, 10)
    return Reading(tuple(counts), value, review)


def oracle(ledger, revision):
    """The event conditions and calculations are implemented independently of the SQL."""
    rows = ledger.rows
    if ledger.family == Family.ACTIVATION:
        def converts(payment, refund):
            if payment is None or not 0 <= payment <= 48:
                return False
            full_refund = refund is not None and payment <= refund <= 7 * 24
            return revision == V1 or not full_refund

        totals = []
        for arm in (0, 1):
            eligible = [(payment, refund) for group, allowed, payment, refund in rows if group == arm and allowed]
            totals.append((sum(converts(*user) for user in eligible), len(eligible)))
        control, variant = (Fraction(numerator, denominator) for numerator, denominator in totals)
        lift = variant - control
        return Reading(tuple(totals), lift, lift >= Fraction(1, 100))
    if ledger.family == Family.REVENUE:
        balance = 0
        for sale, refund, refund_day in rows:
            balance += sale
            if refund_day is not None and (revision == V1 or refund_day in range(1, 31)):
                balance -= refund
        return Reading(((balance,),), Fraction(balance), balance < 95_000)
    responses = [hours for automatic, hours in rows if revision == V1 or not automatic]
    elapsed_in_limit = sum(hours is not None and hours <= 4 for hours in responses)
    return Reading(
        ((elapsed_in_limit, len(responses)),),
        Fraction(elapsed_in_limit, len(responses)),
        elapsed_in_limit * 10 < len(responses) * 9,
    )


def sql_digest(family, revision):
    return sha256(QUERIES[family][revision].encode()).hexdigest()


def sql_readings(connection, ledger: Ledger):
    schema = ", ".join(ledger.columns)
    parameters = ", ".join(f"unnest(?::{column.split()[1]}[])" for column in ledger.columns)
    connection.execute(f"CREATE OR REPLACE TEMP TABLE events ({schema})")
    connection.execute(f"INSERT INTO events SELECT {parameters}", list(zip(*ledger.rows, strict=True)))
    return {
        version: reading(ledger.family, connection.execute(query).fetchall())
        for version, query in QUERIES[ledger.family].items()
    }


def connection():
    return duckdb.connect(config={"threads": 1})
