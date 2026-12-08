"""Synthetic ledgers. Every family changes just one business rule."""

from dataclasses import dataclass, replace
from enum import StrEnum
import random


class Family(StrEnum):
    ACTIVATION = "activation"
    REVENUE = "net_revenue"
    SLA = "support_sla"


class Regime(StrEnum):
    ORDINARY = "ordinary"
    AGREEMENT = "agreement"
    WITNESS = "witness"


@dataclass(frozen=True)
class Ledger:
    family: Family
    rows: tuple[tuple, ...]
    columns: tuple[str, ...]


def activation(seed, regime):
    rng = random.Random(seed)
    rows = []
    paid = rng.randint(8, 24)
    for arm, captured in ((0, paid), (1, paid + rng.randint(-4, 8))):
        for i in range(100):
            refund = (
                50 + i if regime == Regime.ORDINARY and i < (2 + 3 * arm)
                else None
            )
            payment = i % 47 + 1 if i < captured else None
            eligible = i < 98
            rows.append((arm, eligible, payment, refund if payment is not None else None))
    if regime == Regime.WITNESS:
        rows[100] = (1, True, rows[100][2], 72)
    late = list(rows)
    late[197] = (1, True, 48, None)
    ledger = Ledger(Family.ACTIVATION, tuple(rows), ("arm INTEGER", "eligible BOOLEAN", "paid_hours INTEGER", "refund_hours INTEGER"))
    return ledger, replace(ledger, rows=tuple(late))


def revenue(seed, regime):
    rng = random.Random(seed)
    rows = []
    outside_count = rng.randint(2, 8)
    for i in range(50):
        sale = rng.randint(1800, 2400)
        if i < 3:
            refund, day = rng.randint(100, 1200), 20 + i
        elif i < 3 + outside_count and regime == Regime.ORDINARY:
            refund, day = rng.randint(100, 1500), 31 + i % 7
        else:
            refund, day = 0, None
        rows.append((sale, refund, day))
    if regime == Regime.WITNESS:
        rows[10] = (rows[10][0], 900, 33)
    late = list(rows)
    late[-1] = (rows[-1][0], 600, 28)
    ledger = Ledger(Family.REVENUE, tuple(rows), ("sale INTEGER", "refund INTEGER", "posted_day INTEGER"))
    return ledger, replace(ledger, rows=tuple(late))


def support_sla(seed, regime):
    rng = random.Random(seed)
    rows = []
    for i in range(60):
        elapsed = rng.randint(1, 4) if rng.random() < 0.87 else rng.randint(5, 15)
        automatic = i < 8 and regime == Regime.ORDINARY
        rows.append((automatic, 1 if automatic else elapsed))
    rows[-1] = (False, None)
    if regime == Regime.WITNESS:
        rows.append((True, 1))
    late = list(rows)
    late[59] = (False, 3)
    ledger = Ledger(Family.SLA, tuple(rows), ("auto_check BOOLEAN", "hours_to_reply INTEGER"))
    return ledger, replace(ledger, rows=tuple(late))


GENERATORS = {Family.ACTIVATION: activation, Family.REVENUE: revenue, Family.SLA: support_sla}
