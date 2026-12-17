"""Tests for the satellite picture under the India map. Invented numbers only."""
import pathlib
import sys
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import make_india_base as base


class PlaceTest(unittest.TestCase):
    def test_a_drawing_point_turns_back_into_its_longitude_and_latitude(self):
        lon, lat = base.to_lonlat(*base.to_drawing(80.0, 20.0))
        self.assertAlmostEqual(lon, 80.0, places=6)
        self.assertAlmostEqual(lat, 20.0, places=6)

    def test_the_drawing_matches_the_map_of_the_website(self):
        x, y = base.to_drawing(68.0, 37.6)
        self.assertEqual((round(x, 6), round(y, 6)), (0, 0))
        x, y = base.to_drawing(97.5, 6.5)
        self.assertAlmostEqual(x, 29.5 * base.K * 10, places=6)
        self.assertAlmostEqual(y, 311, places=6)

    def test_tile_pixels_follow_the_web_mercator_sums(self):
        self.assertEqual(base.tile_pixel(0, 0, 0), (128.0, 128.0))      # the centre of the one tile at zoom 0
        x, y = base.tile_pixel(-180, 85.0511287798, 1)
        self.assertAlmostEqual(x, 0, places=4)
        self.assertAlmostEqual(y, 0, places=3)


class MaskTest(unittest.TestCase):
    def test_a_path_square_fills_only_its_inside(self):
        mask = base.path_mask("M1,1L3,1L3,3L1,3Z", 10, (40, 40))
        self.assertTrue(mask[20, 20])
        self.assertFalse(mask[5, 5])
        self.assertFalse(mask[35, 35])

    def test_two_shapes_in_one_path_are_both_filled(self):
        mask = base.path_mask("M0,0L1,0L1,1L0,1ZM2,2L3,2L3,3L2,3Z", 10, (40, 40))
        self.assertTrue(mask[5, 5] and mask[25, 25])
        self.assertFalse(mask[15, 15])


class LookTest(unittest.TestCase):
    def test_land_outside_india_is_dimmed_and_india_is_not(self):
        rgb = np.full((4, 4, 3), 120, "uint8")
        inside = np.zeros((4, 4), bool)
        inside[:2] = True
        out = base.shade(rgb, inside)
        self.assertGreaterEqual(out[0, 0].mean(), 120)
        self.assertLess(out[3, 3].mean(), 60)


if __name__ == "__main__":
    unittest.main()
