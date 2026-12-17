"""Tests for T3 Land: waste-surface acres per season and the T3 result. Invented numbers only."""
import pathlib
import sys
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import land

ACRE_PIXELS = 1 / land.ACRES_PER_PIXEL  # about 40.5 pixels of 10 m make one acre
STRONG = {"slug": "x", "auc": 0.95, "recall": 0.8, "false_alarm": 0.02}


def claim(**k):
    base = {"slug": "x", "start_year": None, "legacy_t": 100000, "remediated_t": 50000, "area_acres": 30.0, "reclaimed_acres": 10.0}
    return {**base, **k}


def acres(**by_season):
    """{season: middle acres} -> the seasons map with a +-1 acre range"""
    return {s: None if a is None else [max(0, a - 1), a, a + 1] for s, a in by_season.items()}


class MeasureTest(unittest.TestCase):
    def test_counts_dump_pixels_inside_the_outline_at_three_cut_offs(self):
        p = np.zeros((20, 20), "float32")
        p[:10] = 0.55   # 200 pixels between the 0.5 and 0.6 cut-offs
        p[10:12] = 0.45  # 40 pixels between 0.4 and 0.5
        site = np.ones((20, 20), bool)
        low, mid, high = land.measure(p, site)
        self.assertAlmostEqual(low, 0)
        self.assertAlmostEqual(mid, 200 * land.ACRES_PER_PIXEL)
        self.assertAlmostEqual(high, 240 * land.ACRES_PER_PIXEL)

    def test_pixels_outside_the_outline_do_not_count(self):
        p = np.ones((10, 10), "float32")
        site = np.zeros((10, 10), bool)
        site[:2] = True
        self.assertAlmostEqual(land.measure(p, site)[1], 20 * land.ACRES_PER_PIXEL)

    def test_a_season_with_too_much_of_the_site_hidden_is_not_measured(self):
        p = np.ones((10, 10), "float32")
        p[:3] = np.nan  # 30% hidden by cloud
        self.assertIsNone(land.measure(p, np.ones((10, 10), bool)))

    def test_a_little_hidden_ground_is_counted_as_the_share_seen(self):
        p = np.ones((10, 10), "float32")
        p[0, :5] = np.nan  # 5% hidden
        mid = land.measure(p, np.ones((10, 10), bool))[1]
        self.assertAlmostEqual(mid, 100 * land.ACRES_PER_PIXEL)


class RuleTest(unittest.TestCase):
    def test_a_weak_model_is_never_used(self):
        for entry in ({**STRONG, "auc": None}, {**STRONG, "auc": 0.79}, {**STRONG, "recall": 0.29}, {**STRONG, "false_alarm": 0.16}, None):
            self.assertTrue(land.weak(entry), entry)
        self.assertFalse(land.weak(STRONG))

    def test_the_start_season(self):
        seasons = ["2018-19", "2019-20", "2024-25", "2025-26", "2026-27"]
        self.assertEqual(land.start_season(None, seasons), "2018-19")
        self.assertEqual(land.start_season(1984, seasons), "2018-19")
        self.assertEqual(land.start_season(2025, seasons), "2024-25")  # the last dry season before the work

    def run_check(self, entry=STRONG, **k):
        a = k.pop("seasons", acres(**{"2018-19": 20, "2026-27": 6}))
        return land.check(claim(**k), {"seasons": a, "outline_acres": k.get("outline", 30.0)}, entry)

    def test_a_big_enough_drop_supports_the_claim(self):
        c = self.run_check()  # 20 -> 6 acres, error 3, claim 10 acres reclaimed
        self.assertEqual(c["result"], "consistent")
        self.assertIn("20 acres in 2018-19", c["headline"])
        self.assertIn("6 acres in 2026-27", c["headline"])

    def test_a_drop_smaller_than_half_the_claim_does_not_support_it(self):
        c = self.run_check(seasons=acres(**{"2018-19": 20, "2026-27": 16}))  # 4 acres drop, claim 10
        self.assertEqual(c["result"], "cannot_tell")

    def test_a_drop_within_the_error_does_not_support_it(self):
        c = self.run_check(reclaimed_acres=2.0, seasons=acres(**{"2018-19": 20, "2026-27": 17.5}))  # error is 3
        self.assertEqual(c["result"], "cannot_tell")

    def test_under_2_acres_claimed_can_never_be_supported(self):
        self.assertEqual(self.run_check(reclaimed_acres=1.5)["result"], "cannot_tell")

    def test_almost_all_cleared_but_the_surface_is_still_there(self):
        c = self.run_check(remediated_t=96000, seasons=acres(**{"2018-19": 20, "2026-27": 15}))
        self.assertEqual(c["result"], "inconsistent")
        bad = [f for f in c["findings"] if f["level"] == "bad"]
        self.assertTrue(bad and bad[0]["could_be"])

    def test_almost_all_land_reclaimed_but_the_surface_is_still_there(self):
        c = self.run_check(reclaimed_acres=29.0, seasons=acres(**{"2018-19": 20, "2026-27": 18}))
        self.assertEqual(c["result"], "inconsistent")

    def test_a_weak_model_gives_cannot_tell_and_says_why(self):
        c = self.run_check(entry={**STRONG, "recall": 0.1})
        self.assertEqual(c["result"], "cannot_tell")
        self.assertIn("does not recognise", c["headline"])

    def test_a_hidden_season_gives_cannot_tell(self):
        c = self.run_check(seasons={"2018-19": None, "2026-27": [5, 6, 7]})
        self.assertEqual(c["result"], "cannot_tell")

    def test_too_little_dump_seen_at_the_start_gives_cannot_tell(self):
        c = self.run_check(seasons=acres(**{"2018-19": 0.8, "2026-27": 0.2}))
        self.assertEqual(c["result"], "cannot_tell")

    def test_the_check_has_the_contract_shape(self):
        c = self.run_check()
        self.assertEqual((c["id"], c["code"], c["name"]), ("land", "T3", "Land"))
        self.assertEqual(c["headline"], c["findings"][0]["text"])
        for f in c["findings"]:
            self.assertIn(f["level"], ("bad", "warn", "ok", "info"))
            if f["level"] in ("bad", "warn"):
                self.assertTrue(f["could_be"])
        self.assertTrue(any("Oct" in f["text"] for f in c["findings"]))  # the latest season is shorter, and says so


if __name__ == "__main__":
    unittest.main()
