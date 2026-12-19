"""People near the dump: the counting on a small invented grid, and the validator's rules for the field."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

import numpy as np
from rasterio.transform import from_origin

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import neighbours
from validate import validate

# On the equator one pixel of 0.001 degrees is about 111 m by 111 m.
STEP = 0.001
GRID = from_origin(0, 0.05, STEP, STEP)  # 100 x 100 pixels, west 0, north 0.05
BOX = {"type": "Polygon", "coordinates": [[[0.049, 0.024], [0.051, 0.024], [0.051, 0.026], [0.049, 0.026], [0.049, 0.024]]]}
WORLDPOP = {"title": "Population: WorldPop 2020, constrained, 100 m (CC BY 4.0, doi:10.5258/SOTON/WP00684)",
            "url": "https://hub.worldpop.org/geodata/summary?id=49804", "accessed": "2026-12-20"}
NEAR = {"source": "WorldPop 2020, constrained, 100 m", "year": 2020,
        "bands": [{"within_m": 500, "people": 1000}, {"within_m": 1000, "people": 2000}, {"within_m": 2000, "people": 5000}]}


class CountTest(unittest.TestCase):
    def test_people_on_the_dump_are_left_out(self):
        people = np.zeros((100, 100))
        people[24:26, 49:51] = 1000  # all inside the outline
        self.assertEqual([b["people"] for b in neighbours.count(people, GRID, BOX, 0.0)], [0, 0, 0])

    def test_wider_bands_include_the_smaller_ones(self):
        people = np.full((100, 100), 10.0)
        bands = [b["people"] for b in neighbours.count(people, GRID, BOX, 0.0)]
        self.assertTrue(0 < bands[0] < bands[1] < bands[2])
        self.assertTrue(all(p % 100 == 0 for p in bands))

    def test_a_house_3_km_away_is_not_counted(self):
        people = np.zeros((100, 100))
        people[25, 77] = 500  # 27 pixels east of the outline: about 3 km
        self.assertEqual(neighbours.count(people, GRID, BOX, 0.0)[2]["people"], 0)

    def test_no_data_and_negative_cells_count_as_nobody(self):
        people = np.full((100, 100), -99999.0)
        people[30, 50] = np.nan
        self.assertEqual([b["people"] for b in neighbours.count(people, GRID, BOX, 0.0)], [0, 0, 0])


class FieldTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.copy = pathlib.Path(folder.name) / "data"
        shutil.copytree(ROOT / "mocks", self.copy)

    def problems(self, slug, near, sources_extra=(WORLDPOP,)):
        path = self.copy / "sites" / f"{slug}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["neighbours"], data["sources"] = near, data["sources"] + list(sources_extra)
        path.write_text(json.dumps(data), encoding="utf-8")
        return validate(self.copy)

    def test_a_good_field_is_accepted(self):
        self.assertEqual(self.problems("sample-a", NEAR), [])

    def test_needs_an_outline(self):
        self.assertTrue(any("outline" in p for p in self.problems("sample-c", NEAR)))

    def test_needs_worldpop_in_sources(self):
        self.assertTrue(any("WorldPop" in p for p in self.problems("sample-a", NEAR, ())))

    def test_bad_bands_are_refused(self):
        for bands in ([{"within_m": 500, "people": 1050}, {"within_m": 1000, "people": 2000}, {"within_m": 2000, "people": 5000}],
                      [{"within_m": 500, "people": 3000}, {"within_m": 1000, "people": 2000}, {"within_m": 2000, "people": 5000}],
                      [{"within_m": 1000, "people": 2000}, {"within_m": 2000, "people": 5000}]):
            with self.subTest(bands):
                self.assertTrue(any("neighbours" in p for p in self.problems("sample-a", {**NEAR, "bands": bands})))


if __name__ == "__main__":
    unittest.main()
