from fractions import Fraction
import unittest

from metric_lab.fixtures import GENERATORS, Family, Ledger, Regime
from metric_lab.policies import V1, V2, connection, oracle, sql_readings
from metric_lab.simulation import Mode, State, Status, cells, serve


class ResearchTest(unittest.TestCase):
    def test_manually_computed_examples(self):
        activation = Ledger(
            Family.ACTIVATION,
            (
                (0, True, 48, 169), (0, True, 49, None), (0, False, 8, None),
                (1, True, 5, 168), (1, True, 1, None),
            ),
            ("arm INTEGER", "eligible BOOLEAN", "paid_hours INTEGER", "refund_hours INTEGER"),
        )
        revenue = Ledger(
            Family.REVENUE,
            ((10000, 2000, 30), (10000, 5000, 31), (10000, 0, None)),
            ("sale INTEGER", "refund INTEGER", "posted_day INTEGER"),
        )
        sla = Ledger(
            Family.SLA,
            ((False, 4), (True, 1), (False, None)),
            ("auto_check BOOLEAN", "hours_to_reply INTEGER"),
        )
        fixtures = (
            (activation, ((1, 2), (2, 2)), ((1, 2), (1, 2)), Fraction(1, 2), Fraction(0)),
            (revenue, ((23000,),), ((28000,),), Fraction(23000), Fraction(28000)),
            (sla, ((2, 3),), ((1, 2),), Fraction(2, 3), Fraction(1, 2)),
        )
        with connection() as conn:
            for ledger, v1, v2, value1, value2 in fixtures:
                for revision, counts, value in ((V1, v1, value1), (V2, v2, value2)):
                    with self.subTest(family=ledger.family, revision=revision):
                        result = sql_readings(conn, ledger)[revision]
                        self.assertEqual(result, oracle(ledger, revision))
                        self.assertEqual((result.counts, result.value), (counts, value))

    def test_witness_separates_revisions_and_late_data_is_independent(self):
        for family, generate in GENERATORS.items():
            agreeing, later = generate(0, Regime.AGREEMENT)
            witness, _ = generate(0, Regime.WITNESS)
            with self.subTest(family=family):
                self.assertEqual(oracle(agreeing, V1), oracle(agreeing, V2))
                self.assertNotEqual(oracle(witness, V1), oracle(witness, V2))
                self.assertNotEqual(oracle(agreeing, V2), oracle(later, V2))

    def test_publication_and_effective_time_are_independent(self):
        from metric_lab.simulation import REQUESTS

        for mode in Mode:
            with self.subTest(mode=mode):
                status, revision, _ = serve(Family.REVENUE, REQUESTS["current_before_effective"], State.HEALTHY, mode)
                self.assertEqual((status, revision), (Status.ANSWERED, V1))
                status, revision, artifact = serve(Family.REVENUE, REQUESTS["unpublished"], State.HEALTHY, mode)
                self.assertEqual((status, revision, artifact), (Status.UNPUBLISHED, None, None))

    def test_rollout_controls_distinguish_source_availability_and_content(self):
        rows = list(cells(seeds=(0,)))
        indexed = {
            (row["state"], row["mode"], row["question"], row["regime"]): row
            for row in rows
            if row["family"] == Family.ACTIVATION
        }

        def find(state, mode, question="current", regime=Regime.ORDINARY):
            return indexed[state, mode, question, regime]

        for mode in Mode:
            self.assertTrue(find(State.HEALTHY, mode)["useful"])
            self.assertTrue(find(State.UNRELATED, mode)["useful"])
            self.assertTrue(find(State.SHARED_POLICY_ERROR, mode)["silent_error"])
        self.assertTrue(find(State.SAME_LABEL, Mode.KEYED, regime=Regime.AGREEMENT)["coincidental_agreement"])
        self.assertTrue(find(State.SAME_LABEL, Mode.DEPENDENCY)["useful"])
        self.assertEqual(find(State.STALE_SNAPSHOT, Mode.LIVE)["served_implementation"], V2)
        self.assertFalse(find(State.STALE_SNAPSHOT, Mode.LIVE)["semantic_match"])
        self.assertTrue(find(State.STALE_SNAPSHOT, Mode.KEYED)["useful"])
        self.assertTrue(find(State.BOTH_OFFLINE, Mode.DEPENDENCY)["useful"])
        self.assertFalse(find(State.BOTH_OFFLINE, Mode.PINNED_CATALOG)["useful"])
        self.assertFalse(find(State.OFFLINE_STALE, Mode.DEPENDENCY)["useful"])
        self.assertTrue(find(State.OFFLINE_STALE, Mode.PINNED_CATALOG)["useful"])
        self.assertTrue(find(State.PENDING_BUNDLE, Mode.PINNED_CATALOG)["useful"])
        self.assertTrue(find(State.ARCHIVE_OFFLINE, Mode.DEPENDENCY, question="historical")["historical_block"])


if __name__ == "__main__":
    unittest.main()
