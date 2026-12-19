"""F15 Proof-of-Disposal: the soil-and-stones sum, the place-versus-nearby-fields test on invented
pictures, the wording rules, and the validator's rules for the field."""
import copy
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import disposal
from validate import validate

BANNED = ("fraud", "fake", "scam", "lie", "false", "forged", "illegal")


def square(size=400, at=(200, 200), half=4):
    m = np.zeros((size, size), bool)
    m[at[0] - half:at[0] + half, at[1] - half:at[1] + half] = True
    return m


class SoilStonesTest(unittest.TestCase):
    def test_share_and_rounding(self):
        d = disposal.soil_stones(972634.525)
        self.assertEqual((d["cleared_t"], d["soil_stones_t_low"], d["soil_stones_t_high"]), (972635, 748900, 924000))
        self.assertEqual(d["share_source"]["url"], "https://cseindia.org/content/downloadreports/11417")

    def test_nothing_cleared_gives_nothing(self):
        self.assertIsNone(disposal.soil_stones(0))
        self.assertIsNone(disposal.soil_stones(None))


class CompareTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(1)
        noise = np.random.default_rng(2)
        self.d_ndvi = noise.normal(0, 0.03, (400, 400))
        self.d_bare = noise.normal(0, 0.03, (400, 400))
        self.place = square()

    def test_a_field_that_turned_bare_stands_out(self):
        self.d_ndvi[self.place] -= 0.3
        self.d_bare[self.place] += 0.2
        n = disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place, self.rng)
        self.assertTrue(n["changed"])
        self.assertEqual(n["fields_beaten_pct"], 100)
        self.assertEqual(n["fields_compared"], 300)

    def test_a_field_like_its_neighbours_does_not(self):
        n = disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place, self.rng)
        self.assertFalse(n["changed"])

    def test_greener_is_not_counted_as_fill(self):
        self.d_ndvi[self.place] += 0.3
        self.d_bare[self.place] -= 0.2
        self.assertFalse(disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place, self.rng)["changed"])

    def test_nearby_fields_never_touch_the_places(self):
        other = square(at=(200, 260))
        self.d_ndvi[other] -= 5  # if a copy landed here it would win, making the place look ordinary
        self.d_ndvi[self.place] -= 0.3
        n = disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place | other, self.rng)
        self.assertEqual(n["fields_beaten_pct"], 100)

    def test_no_room_for_fields_is_an_error(self):
        with self.assertRaises(RuntimeError):
            disposal.compare(self.d_ndvi, self.d_bare, self.place, np.ones((400, 400), bool), self.rng)

    def test_same_seed_same_answer(self):
        a = disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place, np.random.default_rng(15))
        b = disposal.compare(self.d_ndvi, self.d_bare, self.place, self.place, np.random.default_rng(15))
        self.assertEqual(a, b)


class WordingTest(unittest.TestCase):
    PLACE = {"before": ["2023-24"], "after": ["2025-26"]}

    def test_results_are_never_inconsistent_and_never_accuse(self):
        for changed, pct in ((True, 100), (False, 40)):
            result, text, could_be = disposal.verdict(self.PLACE, {"changed": changed, "fields_beaten_pct": pct, "fields_compared": 300})
            self.assertIn(result, ("consistent", "cannot_tell"))
            self.assertTrue(could_be)
            for word in BANNED:
                self.assertNotIn(word, (text + " ".join(could_be)).lower())

    def test_the_places_file_names_no_people(self):
        places = json.loads(disposal.PLACES.read_text(encoding="utf-8"))["places"]
        self.assertTrue(places)
        for p in places:
            self.assertEqual(set(p), {"site", "id", "name", "kind", "record", "record_source", "points", "before", "after"})
            self.assertNotIn("owner", json.dumps(p).lower())
            self.assertTrue(p["record_source"]["url"].startswith("https://www.greentribunal.gov.in/"))


class FieldTest(unittest.TestCase):
    PLACE = {"id": "pit-a", "name": "Somewhere: pit A", "kind": "inspection", "record": "An inspection found waste here.",
             "record_source": {"title": "Sample record", "url": "https://example.com/r", "accessed": "2026-12-20"},
             "points": [{"lat": 20.1, "lon": 78.1, "acres": 2.0}], "image_bounds": [78.0, 20.0, 78.2, 20.2],
             "before": {"season": "2023-24", "dates": ["2023-12-01"], "image": "disposal/sample-a/pit-a/before.jpg"},
             "after": {"season": "2025-26", "dates": ["2025-12-01"], "image": "disposal/sample-a/pit-a/after.jpg"},
             "result": "consistent", "text": "It changed more than 99% of nearby fields.",
             "numbers": {"ndvi_change": -0.1, "bare_change": 0.1, "fields_beaten_pct": 99, "fields_compared": 300},
             "could_be": ["Building work"]}

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.copy = pathlib.Path(folder.name) / "data"
        shutil.copytree(ROOT / "mocks", self.copy)
        for k in ("before", "after"):
            (self.copy / "disposal" / "sample-a" / "pit-a").mkdir(parents=True, exist_ok=True)
            (self.copy / "disposal" / "sample-a" / "pit-a" / f"{k}.jpg").write_bytes(b"jpg")

    def problems(self, change, slug="sample-a", record_in_sources=True):
        path = self.copy / "sites" / f"{slug}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        if record_in_sources:
            data["sources"].append(self.PLACE["record_source"])
        path.write_text(json.dumps(data), encoding="utf-8")
        return validate(self.copy)

    def with_place(self, **edit):
        def change(data):
            data["disposal"]["places"] = [{**copy.deepcopy(self.PLACE), **edit}]
        return change

    def test_the_samples_and_a_good_place_are_accepted(self):
        self.assertEqual(validate(ROOT / "mocks"), [])
        self.assertEqual(self.problems(self.with_place()), [])

    def test_wrong_sums_are_refused(self):
        def change(data):
            data["disposal"]["soil_stones_t_high"] += 100
        self.assertTrue(any("soil_stones_t_high" in p for p in self.problems(change)))

    def test_missing_field_for_cleared_waste_is_refused(self):
        def change(data):
            data["disposal"] = None
        self.assertTrue(any("disposal is missing" in p for p in self.problems(change)))

    def test_inconsistent_is_never_allowed(self):
        self.assertTrue(any("result" in p for p in self.problems(self.with_place(result="inconsistent"))))

    def test_consistent_needs_95_percent(self):
        numbers = {**self.PLACE["numbers"], "fields_beaten_pct": 80}
        self.assertTrue(any("95%" in p for p in self.problems(self.with_place(numbers=numbers))))

    def test_record_must_be_in_sources(self):
        self.assertTrue(any("sources" in p for p in self.problems(self.with_place(), record_in_sources=False)))

    def test_missing_picture_is_refused(self):
        after = {**self.PLACE["after"], "image": "disposal/sample-a/pit-a/later.jpg"}
        self.assertTrue(any("does not exist" in p for p in self.problems(self.with_place(after=after))))

    def test_after_must_come_after_before(self):
        before = {**self.PLACE["before"], "season": "2026-27"}
        self.assertTrue(any("before must come before after" in p for p in self.problems(self.with_place(before=before))))


if __name__ == "__main__":
    unittest.main()
