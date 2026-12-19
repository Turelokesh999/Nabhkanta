"""Tests for the files the website reads. They are written to a temporary folder."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import export
from validate import validate


class ExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.folder.name)
        shutil.copy(ROOT / "web/data/model_card.json", cls.out)
        shutil.copytree(ROOT / "web/data/images", cls.out / "images")
        shutil.copytree(ROOT / "web/data/disposal", cls.out / "disposal")
        (cls.out / "sites").mkdir()
        (cls.out / "sites" / "old-site.json").write_text("{}", encoding="utf-8")
        export.export(cls.out)
        cls.list = json.loads((cls.out / "sites.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def site(self, slug):
        return json.loads((self.out / "sites" / f"{slug}.json").read_text(encoding="utf-8"))

    def test_the_validator_accepts_everything(self):
        self.assertEqual(validate(self.out, real=True), [])

    def test_81_sites_and_no_left_over_file(self):
        self.assertEqual(self.list["totals"]["sites"], 81)
        self.assertEqual(len(list((self.out / "sites").glob("*.json"))), 81)

    def test_only_a_satellite_or_laser_check_can_make_a_site_consistent(self):
        for s in self.list["sites"]:
            if s["verdict"] == "consistent":
                self.assertIn("consistent", (s["checks"]["land"], s["checks"]["height"]), s["slug"])

    def test_the_gates_come_from_the_model_card_and_the_laser_run(self):
        self.assertEqual(self.list["gates"], {"land": "passed", "activity": "failed", "height": "passed"})

    def test_a_check_that_was_not_run_says_why(self):
        nanded, ghazipur = self.site("nanded-waghala")["checks"], self.site("ghazipur")["checks"]
        self.assertEqual(nanded[2]["result"], "not_run")
        self.assertIn("no mapped outline", nanded[2]["headline"])
        self.assertEqual(ghazipur[3]["result"], "not_run")
        self.assertIn("radar test did not pass", ghazipur[3]["headline"])
        mysuru = self.site("mysuru")["checks"][4]
        self.assertEqual(mysuru["result"], "not_run")
        self.assertIn("only for Bhalswa and Ghazipur", mysuru["headline"])

    def test_the_height_check_runs_where_laser_heights_were_saved(self):
        ran = sorted(s["slug"] for s in self.list["sites"] if s["checks"]["height"] != "not_run")
        self.assertEqual(ran, ["bhalswa", "ghazipur"])
        for slug in ran:
            site = self.site(slug)
            self.assertTrue(site["height_passes"], slug)
            self.assertTrue(any("ICESat-2" in s["title"] for s in site["sources"]), slug)
            self.assertTrue(any("Copernicus DEM" in s["title"] for s in site["sources"]), slug)
        self.assertEqual(self.site("mysuru")["height_passes"], [])
        self.assertFalse(any("ICESat-2" in s["title"] for s in self.site("mysuru")["sources"]))

    def test_a_weak_laser_pass_is_shown_but_never_decides(self):
        passes = self.site("bhalswa")["height_passes"]
        self.assertTrue(any(p["weak"] for p in passes))
        latest_strong = [p for p in passes if not p["weak"]][-1]
        self.assertIn(latest_strong["date"][:4], self.site("bhalswa")["checks"][4]["headline"])

    def test_the_land_check_runs_on_the_13_outlined_sites(self):
        ran = [s["slug"] for s in self.list["sites"] if s["checks"]["land"] != "not_run"]
        self.assertEqual(len(ran), 13)

    def test_a_site_where_the_model_is_weak_gets_cannot_tell(self):
        for slug in ("mandur", "mavallipura", "jind", "ludhiana-jamalpur"):  # bugs_and_risks.csv B-P4-02
            land = self.site(slug)["checks"][2]
            self.assertEqual(land["result"], "cannot_tell", slug)
            self.assertIn("does not recognise", land["headline"], slug)
            self.assertIsNone(self.site(slug)["years"][0]["waste_acres"], slug)

    def test_every_paper_used_is_listed_as_a_source(self):
        site = self.site("ghazipur")
        listed = {s["url"] for s in site["sources"]}
        used = {f["source_url"] for c in site["checks"] for f in c["findings"] if f["source_url"]}
        self.assertTrue(used <= listed, used - listed)
        self.assertTrue(any("openstreetmap" in u for u in listed))

    def test_13_sites_have_nine_pictures_with_dates_and_corners(self):
        with_images = [s["slug"] for s in self.list["sites"] if s["has_satellite"]]
        self.assertEqual(len(with_images), 13)
        site = self.site("ghazipur")
        self.assertEqual([y["season"] for y in site["years"]][::8], ["2018-19", "2026-27"])
        self.assertEqual(site["years"][0]["image"], "images/ghazipur/2018-19.jpg")
        first = site["years"][0]
        self.assertLessEqual(first["waste_acres_low"], first["waste_acres"])
        self.assertLessEqual(first["waste_acres"], first["waste_acres_high"])
        self.assertTrue(site["years"][0]["dates"][0].startswith("2018-11"))
        west, south, east, north = site["image_bounds"]
        self.assertTrue(west < site["lon"] < east and south < site["lat"] < north)

    def test_the_satellite_data_is_credited_where_it_is_shown(self):
        credited = lambda slug: any("Copernicus Sentinel" in s["title"] for s in self.site(slug)["sources"])
        self.assertTrue(credited("ghazipur"))
        self.assertFalse(credited("nanded-waghala"))

    def test_files_have_unix_line_endings(self):
        self.assertNotIn(b"\r", (self.out / "sites.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
