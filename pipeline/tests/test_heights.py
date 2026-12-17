"""Tests for T5 Height: laser points against the 2011-15 height map, and the T5 result. Invented numbers only."""
import pathlib
import sys
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import heights


def claim(cleared_pct):
    return {"legacy_t": 100000, "remediated_t": None if cleared_pct is None else 1000 * cleared_pct}


def a_pass(date="2024-01-01", points=20, change=-5.0, noise=1.0):
    return {"date": date, "points_on_site": points, "change_m": change, "noise_m": noise, "weak": points < 10, "profile": []}


class BinLineTest(unittest.TestCase):
    def test_takes_the_median_of_each_20_m_step(self):
        y = np.repeat([0.0, 20.0], 6)
        h = np.array([10, 10, 10, 11, 11, 11, 20, 20, 20, 21, 21, 21], float)
        X, Y, H = heights.bin_line(np.zeros(12), y, h)
        self.assertEqual(list(H), [10.5, 20.5])
        self.assertEqual(list(Y), [0, 20])

    def test_drops_steps_with_too_few_photons_or_too_much_spread(self):
        y = np.array([0.0] * 5 + [40.0] * 6)
        h = np.array([1] * 5 + [0, 0, 0, 30, 30, 30], float)  # 5 photons; then a 30 m spread (a tree or tower)
        X, Y, H = heights.bin_line(np.zeros(11), y, h)
        self.assertEqual(len(H), 0)


class CompareTest(unittest.TestCase):
    def setUp(self):
        n = 30
        self.Y = np.arange(n) * 20.0
        self.X = np.zeros(n)
        self.inside = np.zeros(n, bool)
        self.inside[10:22] = True  # 12 points on the site
        self.outside = ~self.inside
        self.old = np.full(n, 200.0)
        self.H = np.full(n, 230.0)  # a different datum: everything 30 m higher
        self.H[self.inside] = 222.0  # the site is 8 m lower than the old map

    def test_removes_the_datum_offset_found_outside_the_site(self):
        p = heights.compare("2024-01-01", self.X, self.Y, self.H, self.old, self.inside, self.outside)
        self.assertEqual(p["change_m"], -8.0)
        self.assertEqual(p["noise_m"], 0.0)
        self.assertEqual(p["points_on_site"], 12)
        self.assertFalse(p["weak"])
        self.assertEqual(p["profile"][0], {"distance_m": 0, "old_m": 200.0, "new_m": 200.0, "on_site": False})
        self.assertEqual(p["profile"][15]["new_m"], 192.0)

    def test_weak_below_10_points_on_site(self):
        self.inside[:] = False
        self.inside[10:19] = True  # 9 points
        p = heights.compare("2024-01-01", self.X, self.Y, self.H, self.old, self.inside, ~self.inside)
        self.assertEqual(p["points_on_site"], 9)
        self.assertTrue(p["weak"])

    def test_points_with_no_old_height_are_left_out(self):
        self.old[10:15] = np.nan
        p = heights.compare("2024-01-01", self.X, self.Y, self.H, self.old, self.inside, self.outside)
        self.assertEqual(p["points_on_site"], 7)
        self.assertEqual(len(p["profile"]), 25)

    def test_no_pass_without_enough_ground_outside(self):
        self.outside[:] = False
        self.outside[:4] = True
        self.assertIsNone(heights.compare("2024-01-01", self.X, self.Y, self.H, self.old, self.inside, self.outside))

    def test_no_pass_if_the_line_misses_the_site(self):
        self.inside[:] = False
        self.assertIsNone(heights.compare("2024-01-01", self.X, self.Y, self.H, self.old, self.inside, ~self.inside))


class CheckTest(unittest.TestCase):
    def result(self, cleared, passes):
        return heights.check(claim(cleared), passes)

    def test_consistent_at_30_percent_cleared_and_lower_by_more_than_twice_the_noise(self):
        t5 = self.result(30, [a_pass(change=-2.1, noise=1.0)])
        self.assertEqual(t5["result"], "consistent")
        self.assertEqual(t5["findings"][0]["level"], "ok")

    def test_cannot_tell_just_under_30_percent_cleared(self):
        self.assertEqual(self.result(29.9, [a_pass(change=-9)])["result"], "cannot_tell")

    def test_cannot_tell_when_the_drop_is_exactly_twice_the_noise(self):
        self.assertEqual(self.result(50, [a_pass(change=-2.0, noise=1.0)])["result"], "cannot_tell")

    def test_inconsistent_at_95_percent_cleared_and_higher_by_more_than_twice_the_noise(self):
        t5 = self.result(95, [a_pass(change=2.1, noise=1.0)])
        self.assertEqual(t5["result"], "inconsistent")
        self.assertTrue(t5["findings"][0]["could_be"])

    def test_cannot_tell_just_under_95_percent_cleared_even_if_higher(self):
        t5 = self.result(94.9, [a_pass(change=9)])
        self.assertEqual(t5["result"], "cannot_tell")
        self.assertIn("only when 95% or more", t5["headline"])

    def test_a_change_within_the_noise_says_so(self):
        self.assertIn("within the noise", self.result(50, [a_pass(change=-0.1, noise=2.9)])["headline"])

    def test_cannot_tell_when_higher_by_exactly_twice_the_noise(self):
        self.assertEqual(self.result(99, [a_pass(change=2.0, noise=1.0)])["result"], "cannot_tell")

    def test_uses_the_latest_pass_with_10_or_more_points(self):
        passes = [a_pass("2020-01-01", change=-9), a_pass("2022-01-01", points=10, change=0.0), a_pass("2024-01-01", points=3, change=-9)]
        t5 = self.result(50, passes)
        self.assertEqual(t5["result"], "cannot_tell")
        self.assertIn("2022", t5["findings"][0]["text"])

    def test_only_weak_passes_give_cannot_tell(self):
        t5 = self.result(99, [a_pass(points=9, change=20)])
        self.assertEqual(t5["result"], "cannot_tell")
        self.assertIn("under 10 points", t5["headline"])

    def test_no_pass_gives_cannot_tell(self):
        self.assertEqual(self.result(99, [])["result"], "cannot_tell")

    def test_missing_cleared_figure_gives_cannot_tell(self):
        self.assertEqual(self.result(None, [a_pass(change=-9)])["result"], "cannot_tell")

    def test_every_finding_has_a_source_and_bad_ones_have_innocent_reasons(self):
        for t5 in (self.result(99, [a_pass(change=9)]), self.result(50, [a_pass()]), self.result(None, [])):
            for f in t5["findings"]:
                self.assertTrue(f["source"])
                self.assertTrue(f["level"] not in ("bad", "warn") or f["could_be"])


class GateTest(unittest.TestCase):
    def test_passes_only_with_profiles_for_bhalswa_and_ghazipur(self):
        self.assertEqual(heights.gate({"bhalswa": [a_pass()], "ghazipur": [a_pass()]}), "passed")
        self.assertEqual(heights.gate({"bhalswa": [a_pass()], "ghazipur": []}), "failed")
        self.assertEqual(heights.gate({"bhalswa": [a_pass()]}), "failed")


if __name__ == "__main__":
    unittest.main()
