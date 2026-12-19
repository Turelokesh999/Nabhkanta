import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import radar_gate  # noqa: E402


class ActiveShare(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.vv = rng.normal(-10, 1, (20, 40, 40)).astype("float32")  # calm land everywhere
        self.site = np.zeros((40, 40), bool)
        self.site[10:20, 10:20] = True

    def test_calm_site_is_about_five_percent(self):
        share, _ = radar_gate.active_share(self.vv, self.site)
        self.assertLess(share, 0.15)

    def test_a_site_whose_signal_jumps_is_active(self):
        self.vv[::2, 10:20, 10:20] += 6  # the ground changes every other date
        share, _ = radar_gate.active_share(self.vv, self.site)
        self.assertGreater(share, 0.9)

    def test_pixels_seen_on_too_few_dates_are_left_out(self):
        self.vv[3:, 10:15, 10:20] = np.nan
        self.vv[::2, 15:20, 10:20] += 6
        share, _ = radar_gate.active_share(self.vv, self.site)
        self.assertGreater(share, 0.9)


class Rule(unittest.TestCase):
    def test_gate_needs_both_a_high_share_and_a_clear_gap(self):
        self.assertTrue(radar_gate.passes(0.30, 0.05))
        self.assertFalse(radar_gate.passes(0.30, 0.20))   # not twice the idle site
        self.assertFalse(radar_gate.passes(0.055, 0.025))  # twice, but below the worked level


if __name__ == "__main__":
    unittest.main()
