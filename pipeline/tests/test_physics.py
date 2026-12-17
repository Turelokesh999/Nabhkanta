"""Tests for T2, Physics: could that much waste fit there, and move that fast?"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import claims

# 10 acres x 4,046.86 m2 x 5 m = 202,343 cubic metres
GOOD = {"drap_id": 500, "legacy_t": 202343, "area_acres": 10, "height_m": 5, "joined": "2026-01-10", "daily": [], "mapped_acres": None}


def check(**changes):
    return claims.check_physics({**GOOD, **changes})


def texts(result, level):
    return [f["text"] for f in result["findings"] if f["level"] == level]


class FitTest(unittest.TestCase):
    def test_a_normal_site_is_consistent(self):
        result = check()
        self.assertEqual(result["result"], "consistent")
        self.assertEqual(result["findings"][0]["numbers"]["needed_density"], 1)

    def test_limits_of_the_needed_density(self):
        for density, result in ((1.299, "consistent"), (1.301, "cannot_tell"), (1.699, "cannot_tell"), (1.701, "inconsistent")):
            with self.subTest(density=density):
                self.assertEqual(check(legacy_t=202343 * density)["result"], result)

    def test_rock_is_mentioned_only_when_the_waste_would_be_heavier_than_rock(self):
        self.assertIn("Rock", texts(check(legacy_t=202343 * 3), "bad")[0])
        self.assertNotIn("Rock", texts(check(legacy_t=202343 * 2), "bad")[0])

    def test_height_above_70_m_is_probably_a_wrong_unit(self):
        self.assertEqual(check(height_m=70)["result"], "consistent")
        result = check(height_m=70.1)
        self.assertEqual(result["result"], "cannot_tell")
        self.assertIn("70.1 m", texts(result, "warn")[0])

    def test_a_missing_number_gives_cannot_tell_even_with_a_normal_log(self):
        for field in ("legacy_t", "area_acres", "height_m"):
            with self.subTest(field=field):
                self.assertEqual(check(**{field: None}, daily=[("2026-03-01", 100)])["result"], "cannot_tell")
        self.assertIn("no height", texts(check(height_m=None), "warn")[0])
        self.assertIn("no area and no height", texts(check(height_m=None, area_acres=None), "warn")[0])

    def test_a_larger_mapped_outline_that_solves_the_problem_is_mentioned(self):
        self.assertIn("0.50", texts(check(legacy_t=202343 * 5, mapped_acres=100), "info")[0])
        self.assertEqual(texts(check(mapped_acres=100), "info"), [])
        self.assertEqual(texts(check(legacy_t=202343 * 5, mapped_acres=11), "info"), [])  # about the same size


class DayTest(unittest.TestCase):
    def test_limit_for_one_day(self):
        self.assertEqual(check(daily=[("2026-03-01", 21500)])["result"], "consistent")
        result = check(daily=[("2026-03-01", 43200)])
        self.assertEqual(result["result"], "inconsistent")
        self.assertIn("every 20 seconds", texts(result, "bad")[0])
        self.assertIn("1 Mar 2026", texts(result, "bad")[0])

    def test_a_big_entry_within_7_days_of_joining_is_an_opening_balance(self):
        for day in ("2026-01-03", "2026-01-10", "2026-01-17"):
            with self.subTest(day=day):
                result = check(daily=[(day, 90000)])
                self.assertEqual(result["result"], "consistent")
                self.assertIn("opening balance", texts(result, "info")[0])
        self.assertEqual(check(daily=[("2026-01-18", 90000)])["result"], "inconsistent")

    def test_every_question_comes_with_an_innocent_explanation(self):
        for result in (check(legacy_t=1e7, height_m=80, daily=[("2026-05-01", 9e4)]), check(height_m=None), check(legacy_t=202343 * 1.5)):
            for f in result["findings"]:
                self.assertEqual(bool(f["could_be"]), f["level"] in ("bad", "warn"), f["text"])


class RealPhysicsTest(unittest.TestCase):
    def test_nanded_needs_waste_far_heavier_than_rock(self):
        site = next(c for c in claims.load_claims() if c["slug"] == "nanded-waghala")
        result = claims.check_physics(site)
        self.assertEqual(result["result"], "inconsistent")
        self.assertAlmostEqual(result["findings"][0]["numbers"]["needed_density"], 23.5, places=1)


if __name__ == "__main__":
    unittest.main()
