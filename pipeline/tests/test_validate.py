"""The validator must accept the samples in mocks/ and notice every way of breaking them."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
from validate import validate

LIST, A, B, C, CARD = "sites.json", "sites/sample-a.json", "sites/sample-b.json", "sites/sample-c.json", "model_card.json"


def put(*path_and_value):
    """A change that sets one value deep inside the file."""
    *path, last, value = path_and_value

    def change(data):
        for step in path:
            data = data[step]
        data[last] = value
    return change


def drop(*path):
    def change(data):
        for step in path[:-1]:
            data = data[step]
        del data[path[-1]]
    return change


BROKEN = {
    "missing field in the list": (LIST, drop("sites", 0, "height_m"), "height_m"),
    "unknown extra field": (LIST, put("sites", 0, "colour", "red"), "colour"),
    "text where a number belongs": (LIST, put("sites", 0, "legacy_t", "500000"), "legacy_t"),
    "true where a number belongs": (LIST, put("sites", 0, "legacy_t", True), "legacy_t"),
    "zero used for unknown": (LIST, put("sites", 0, "height_m", 0), "height_m"),
    "unknown verdict": (LIST, put("sites", 0, "verdict", "fine"), "verdict"),
    "totals do not add up": (LIST, put("totals", "consistent", 2), "totals"),
    "two sites with one address": (LIST, put("sites", 1, "slug", "sample-a"), "slug"),
    "slug with capitals": (LIST, put("sites", 0, "slug", "Sample-A"), "slug"),
    "unknown gate": (LIST, put("gates", "land", "maybe"), "gates"),
    "position outside India": (LIST, put("sites", 0, "lat", 75.8), "lat"),
    "verdict that breaks the rule": (LIST, put("sites", 2, "verdict", "consistent"), "verdict"),
    "wrong deciding checks": (LIST, put("sites", 1, "decided_by", ["records"]), "decided_by"),
    "satellite flag without images": (LIST, put("sites", 2, "has_satellite", True), "has_satellite"),
    "check missing from the list": (LIST, drop("sites", 0, "checks", "height"), "checks"),
    "site file that disagrees with the list": (A, put("legacy_t", 1), "legacy_t"),
    "missing field in a site file": (A, drop("sources"), "sources"),
    "checks in the wrong order": (A, lambda d: d["checks"].reverse(), "checks"),
    "bad finding without an innocent explanation": (B, put("checks", 0, "findings", 0, "could_be", []), "could_be"),
    "check without findings": (B, put("checks", 0, "findings", []), "findings"),
    "headline that is not the first finding": (B, put("checks", 0, "headline", "Other"), "headline"),
    "result that does not follow from the findings": (C, put("checks", 0, "findings", 0, "level", "info"), "records"),
    "a word we never use": (B, put("checks", 2, "findings", 0, "text", "This is fake."), "fake"),
    "latitude and longitude swapped": (A, put("outline", "coordinates", 0, 0, [26.9, 75.8]), "outline"),
    "picture that does not exist": (A, put("years", 0, "image", "images/sample-a/1999-00.jpg"), "1999-00"),
    "years out of order": (A, lambda d: d["years"].reverse(), "years"),
    "low above high": (A, put("years", 0, "waste_acres_low", 99), "waste_acres"),
    "pictures without their corners": (A, put("image_bounds", None), "image_bounds"),
    "bad date": (A, put("last_update", "30-11-2026"), "last_update"),
    "source without a title": (A, drop("sources", 0, "title"), "title"),
    "field kept for later is filled": (A, put("story", "Once"), "story"),
    "laser pass marked strong with 5 points": (A, put("height_passes", [{
        "date": "2024-01-01", "points_on_site": 5, "change_m": -3, "noise_m": 1, "weak": False,
        "profile": [{"distance_m": 0, "old_m": 210, "new_m": 207, "on_site": True}]}]), "weak"),
    "model card without its gate": (CARD, drop("gate"), "gate"),
    "model card says passed with a low score": (CARD, lambda d: d.update(gate="passed", auc_unseen_sites=0.8, auc_bare_soil_index=0.6), "gate"),
}


class ValidateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.copy = pathlib.Path(folder.name) / "data"

    def fresh(self):
        shutil.rmtree(self.copy, ignore_errors=True)
        shutil.copytree(ROOT / "mocks", self.copy)

    def test_the_samples_are_valid(self):
        self.assertEqual(validate(ROOT / "mocks"), [])

    def test_every_broken_copy_is_noticed_and_the_message_names_the_problem(self):
        for name, (file, change, word) in BROKEN.items():
            with self.subTest(name):
                self.fresh()
                path = self.copy / file
                data = json.loads(path.read_text(encoding="utf-8"))
                change(data)
                path.write_text(json.dumps(data), encoding="utf-8")
                problems = validate(self.copy)
                self.assertTrue(any(word in p for p in problems), problems)

    def test_missing_extra_and_unreadable_files(self):
        self.fresh()
        (self.copy / A).unlink()
        self.assertTrue(any("sample-a" in p for p in validate(self.copy)))
        self.fresh()
        shutil.copy(self.copy / A, self.copy / "sites/ghost.json")
        self.assertTrue(any("ghost" in p for p in validate(self.copy)))
        self.fresh()
        (self.copy / LIST).write_text('{"sites": [NaN', encoding="utf-8")
        self.assertTrue(any("sites.json" in p for p in validate(self.copy)))

    def test_not_a_number_is_refused(self):
        self.fresh()
        path = self.copy / LIST
        path.write_text(path.read_text(encoding="utf-8").replace('"lat": 26.9', '"lat": NaN', 1), encoding="utf-8")
        self.assertTrue(any("NaN" in p for p in validate(self.copy)))

    def test_samples_may_not_be_published_as_real_data(self):
        self.assertTrue(any("is_sample" in p for p in validate(ROOT / "mocks", real=True)))


if __name__ == "__main__":
    unittest.main()
