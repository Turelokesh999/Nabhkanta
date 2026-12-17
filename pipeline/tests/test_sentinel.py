"""Tests for the satellite images. No internet: searches and downloads are replaced."""
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import fetch_all
import sentinel


def box(west, south, east, north):
    return {"type": "Polygon", "coordinates": [[[west, south], [east, south], [east, north], [west, north], [west, south]]]}


SITE = box(77.320, 28.620, 77.330, 28.630)  # about 980 m x 1110 m
WHOLE = box(77, 28, 78, 29)
WEST_PART = box(77, 28, 77.325, 29)


def scene(name, day, cloud=1.0, footprint=WHOLE, baseline="05.11"):
    return {"id": name, "geometry": footprint, "properties": {
        "datetime": f"2025-{day}T05:00:00Z", "eo:cloud_cover": cloud, "s2:processing_baseline": baseline}}


class GridTest(unittest.TestCase):
    def test_pixels_are_10_m_and_the_mask_matches_the_real_area(self):
        grid = sentinel.Grid(SITE)
        self.assertEqual(grid.epsg, 32643)
        self.assertEqual(grid.transform.a, 10)
        self.assertEqual(grid.site.shape, (grid.h, grid.w))
        self.assertAlmostEqual(grid.site.sum() * 100 / 1e6, 0.978 * 1.108, delta=0.03)

    def test_coverage_is_the_share_of_the_picture_inside_the_scene(self):
        grid = sentinel.Grid(SITE)
        self.assertEqual(grid.coverage(WHOLE), 1)
        self.assertAlmostEqual(grid.coverage(WEST_PART), 0.5, delta=0.02)


class ChooseTest(unittest.TestCase):
    def names(self, *scenes):
        return [s["id"] for s in sentinel.rank_scenes(sentinel.Grid(SITE), scenes)]

    def test_on_one_day_the_tile_that_covers_the_site_wins_over_a_clearer_part_tile(self):
        self.assertEqual(self.names(scene("part", "01-01", 0, WEST_PART), scene("whole", "01-01", 9)), ["whole"])

    def test_whole_scenes_come_before_part_scenes_and_then_the_clearest(self):
        self.assertEqual(self.names(scene("part", "01-01", 0, WEST_PART), scene("hazy", "01-06", 9), scene("clear", "01-11", 2)),
                         ["clear", "hazy", "part"])


class ReflectanceTest(unittest.TestCase):
    def convert(self, value, baseline, scl=5):
        return sentinel.to_reflectance(np.array([[[value]]] * 6 + [[[scl]]], "float32"), baseline)[0, 0, 0]

    def test_offset_is_removed_from_baseline_4_onwards_only(self):
        self.assertAlmostEqual(self.convert(2000, "03.01"), 0.2, places=5)
        self.assertAlmostEqual(self.convert(3000, "04.00"), 0.2, places=5)
        self.assertAlmostEqual(self.convert(3000, "05.11"), 0.2, places=5)

    def test_cloud_shadow_and_empty_pixels_are_dropped(self):
        for scl in (0, 3, 8, 9, 10, 11):
            self.assertTrue(np.isnan(self.convert(2000, "03.01", scl)), scl)
        self.assertTrue(np.isnan(self.convert(0, "03.01")))

    def test_a_missing_baseline_is_an_error_not_a_guess(self):
        with self.assertRaises((TypeError, ValueError)):
            self.convert(2000, None)


class SeasonTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cache = pathlib.Path(folder.name)
        self.grid = sentinel.Grid(SITE)
        self.values, self.broken = {}, set()
        for target, new in ((("CACHE"), self.cache), ("search", lambda *a: self.found)):
            p = mock.patch.object(sentinel, target, new)
            p.start()
            self.addCleanup(p.stop)
        self.grid.crop = self.crop

    def crop(self, collection, item, assets, resampling):
        if item in self.broken:
            raise RuntimeError("HTTP 502")
        a = np.full((7, self.grid.h, self.grid.w), self.values.get(item, 2000), "float32")
        a[6] = 5
        return a

    def season(self, **k):
        return sentinel.s2_season(self.grid, "2025-01-01", "2025-02-28", **k)

    def test_picture_is_the_median_of_the_scenes(self):
        self.found = [scene(n, d) for n, d in (("a", "01-01"), ("b", "01-06"), ("c", "01-11"))]
        self.values = {"a": 2000, "b": 3000, "c": 9000}
        got = self.season()
        self.assertAlmostEqual(float(got["img"][0, 0, 0]), 0.2, places=5)
        self.assertEqual(got["n"].max(), 3)
        self.assertEqual([s["date"] for s in got["scenes"]], ["2025-01-01", "2025-01-06", "2025-01-11"])

    def test_a_broken_scene_is_replaced_by_the_next_best(self):
        self.found = [scene("a", "01-01", 1), scene("b", "01-06", 2), scene("c", "01-11", 3)]
        self.broken = {"a"}
        self.assertEqual([s["id"] for s in self.season(max_scenes=2)["scenes"]], ["b", "c"])

    def test_nothing_is_saved_when_every_scene_fails(self):
        self.found, self.broken = [scene("a", "01-01")], {"a"}
        with self.assertRaises(RuntimeError):
            self.season()
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_a_saved_picture_is_read_back_without_internet(self):
        self.found = [scene("a", "01-01")]
        first = self.season()
        self.broken, self.found = {"a"}, []
        again = self.season()
        np.testing.assert_array_equal(first["img"], again["img"])
        self.assertEqual(first["scenes"], again["scenes"])


class ListTest(unittest.TestCase):
    def test_nine_seasons_named_as_in_the_contract(self):
        self.assertEqual([s[0] for s in fetch_all.SEASONS],
                         ["2018-19", "2019-20", "2020-21", "2021-22", "2022-23", "2023-24", "2024-25", "2025-26", "2026-27"])
        self.assertEqual(fetch_all.SEASONS[0][1:], ("2018-11-01", "2019-02-28"))
        self.assertEqual(fetch_all.SEASONS[-1][1:], ("2026-10-15", "2026-12-17"))

    def test_there_are_20_outlines(self):
        self.assertEqual(len(fetch_all.sites()), 20)


if __name__ == "__main__":
    unittest.main()
