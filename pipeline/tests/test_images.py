"""Tests for the yearly pictures on the website. Invented pixels only, except the last class."""
import json
import pathlib
import sys
import unittest

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import images
import sentinel

SITE = {"type": "Polygon", "coordinates": [[[77.32, 28.62], [77.33, 28.62], [77.33, 28.63], [77.32, 28.63], [77.32, 28.62]]]}


class PictureTest(unittest.TestCase):
    def setUp(self):
        self.grid = sentinel.Grid(SITE)
        self.flat = np.full((6, self.grid.h, self.grid.w), 0.1, "float32")

    def test_every_year_uses_the_same_colour_range(self):
        dull, bright = self.flat.copy(), self.flat * 3
        low, high = images.colour_range([dull, bright])
        first, second = (images.picture(self.grid, i, low, high) for i in (dull, bright))
        self.assertLess(first.mean(), second.mean())  # a brighter year must look brighter
        self.assertEqual(first.shape, second.shape)

    def test_colours_are_in_the_order_red_green_blue(self):
        img = self.flat.copy()
        img[2] = 0.3  # band 3 is red
        red, green, blue = images.picture(self.grid, img, np.zeros(3), np.full(3, 0.4)).reshape(-1, 3).mean(0)
        self.assertGreater(red, green)
        self.assertAlmostEqual(green, blue, delta=1)

    def test_a_hidden_pixel_takes_its_neighbours_colour(self):
        img = self.flat.copy()
        img[:, 50, 50] = np.nan
        out = images.picture(self.grid, img, np.zeros(3), np.full(3, 0.2))
        self.assertLessEqual(int(out.max()) - int(out.min()), 1)

    def test_corners_place_the_outline_exactly_on_the_picture(self):
        img = self.flat.copy()
        img[:, self.grid.site] = 0.4
        out = images.picture(self.grid, img, np.zeros(3), np.full(3, 0.5))[:, :, 0] > 170
        west, south, east, north = images.corners(self.grid)
        rows, cols = np.flatnonzero(out.any(1)), np.flatnonzero(out.any(0))
        h, w = out.shape
        found = (west + cols[0] / w * (east - west), west + (cols[-1] + 1) / w * (east - west),
                 north - (rows[-1] + 1) / h * (north - south), north - rows[0] / h * (north - south))
        for got, expected in zip(found, (77.32, 77.33, 28.62, 28.63)):
            self.assertAlmostEqual(got, expected, delta=0.0002)  # 20 m


class RealImagesTest(unittest.TestCase):
    def setUp(self):
        self.index = json.loads(images.INDEX.read_text(encoding="utf-8"))

    def test_13_sites_with_nine_dated_seasons(self):
        self.assertEqual(len(self.index), 13)
        for slug, entry in self.index.items():
            self.assertEqual(len(entry["seasons"]), 9, slug)
            self.assertTrue(all(s["dates"] for s in entry["seasons"]), slug)

    def test_all_pictures_of_a_site_have_the_same_size_and_are_small(self):
        for slug, entry in self.index.items():
            files = [images.OUT / slug / f"{s['season']}.jpg" for s in entry["seasons"]]
            self.assertEqual(len({Image.open(f).size for f in files}), 1, slug)
            self.assertLess(max(f.stat().st_size for f in files), 400_000, slug)


if __name__ == "__main__":
    unittest.main()
