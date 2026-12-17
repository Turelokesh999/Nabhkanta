"""Tests for the verdict rule of plan.md, section 2. The last test tries every possible combination."""
import itertools
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from verdict import decide

C, I, U, N = "consistent", "inconsistent", "cannot_tell", "not_run"


def run(records=C, physics=C, land=N, activity=N, height=N):
    return decide({"records": records, "physics": physics, "land": land, "activity": activity, "height": height})


class VerdictTest(unittest.TestCase):
    def test_records_physics_or_height_alone_is_enough_for_inconsistent(self):
        for check in ("records", "physics", "height"):
            with self.subTest(check=check):
                verdict, _, by = run(**{check: I})
                self.assertEqual((verdict, by), (I, [check]))

    def test_land_alone_never_makes_a_site_inconsistent(self):
        self.assertEqual(run(land=I)[0], U)
        self.assertEqual(run(land=I, activity=C, height=C)[0], U)

    def test_activity_alone_never_decides_anything(self):
        self.assertEqual(run(activity=I)[0], U)
        self.assertEqual(run(activity=C)[0], U)

    def test_land_and_activity_together_make_a_site_inconsistent(self):
        verdict, _, by = run(land=I, activity=I)
        self.assertEqual((verdict, by), (I, ["land", "activity"]))

    def test_land_or_height_can_make_a_site_consistent(self):
        self.assertEqual(run(land=C)[::2], (C, ["land"]))
        self.assertEqual(run(height=C)[::2], (C, ["height"]))
        self.assertEqual(run(land=C, height=C)[::2], (C, ["land", "height"]))

    def test_records_and_physics_alone_are_never_enough_for_consistent(self):
        verdict, reason, by = run()
        self.assertEqual((verdict, by), (U, []))
        self.assertIn("no satellite check", reason)

    def test_inconsistent_wins_over_a_supporting_satellite_check(self):
        self.assertEqual(run(records=I, land=C, height=C)[::2], (I, ["records"]))

    def test_the_reason_names_the_checks_that_decided(self):
        self.assertIn("Records and Physics", run(records=I, physics=I)[1])
        self.assertIn("Land", run(land=C)[1])
        self.assertIn("Land", run(land=I)[1])

    def test_the_sentences_read_well(self):
        self.assertIn("and Height supports the claim", run(height=C)[1])
        self.assertIn("and Land and Height support the claim", run(land=C, height=C)[1])

    def test_missing_or_unclear_figures_are_named_as_a_reason(self):
        self.assertIn("missing or unclear figures", run(physics=U)[1])
        self.assertIn("missing or unclear figures", run(records=U, land=U)[1])
        self.assertNotIn("missing", run()[1])

    def test_the_unclear_official_check_is_named(self):
        self.assertTrue(run(physics=U)[1].startswith("Physics has missing or unclear figures"))
        self.assertTrue(run(records=U, physics=U)[1].startswith("Records and Physics have missing or unclear figures"))

    def test_every_combination_follows_the_rule_and_uses_fair_words(self):
        for r, p, l, a, h in itertools.product((C, I, U, N), repeat=5):
            verdict, reason, by = run(r, p, l, a, h)
            if I in (r, p, h) or (l == I and a == I):
                expected = I
            elif I not in (r, p, l, a, h) and C in (l, h):
                expected = C
            else:
                expected = U
            self.assertEqual(verdict, expected, (r, p, l, a, h))
            self.assertEqual(bool(by), verdict != U)
            self.assertTrue(reason.endswith(".") and reason.count(".") == 1, reason)
            for word in ("fraud", "fake", "scam", " lie", "false"):
                self.assertNotIn(word, reason.lower())


if __name__ == "__main__":
    unittest.main()
