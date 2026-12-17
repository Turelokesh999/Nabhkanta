"""Tests for turning the saved dashboard snapshot into clean claims."""
import copy
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import claims

ROW = {
    "list_row": {"Id": 500, "lastUpdatedDate": "2026-11-27T00:00:00.000Z", "Createdat": "2026-09-23T07:06:18.000Z"},
    "details": {"data": [{"name": " Old dump ", "address": "Ring Road", "yearOfStart": "2019", "height": "14", "area": "21",
                          "approxExtentLand": 1, "wasteQuantity": "110000.000", "quantityLegacy": "13700.958",
                          "presetStatus": "On-Going"}]},
    "cards_since_oct_2025": {"data": {"remediationWaste": 13700958, "freshWaste": 2500}},
    "chart_since_oct_2025": {"data": {"trendData": {"series": ["05-10-2026", "01-11-2026", "04-10-2026"], "amount": [121, 234, 7]}}},
}
POINT = {"city": "Some Town", "state": "Bihar", "lat": "26.1", "lon": "85.3", "precision": "city"}


def clean(point=POINT, outline=None, **details):
    row = copy.deepcopy(ROW)
    row["details"]["data"][0].update(details)
    return claims.clean_claim(row, point, outline)


class CleanClaimTest(unittest.TestCase):
    def test_logs_are_turned_from_kilograms_into_tonnes(self):
        c = clean()
        self.assertEqual((c["logged_out_t"], c["fresh_in_t"]), (13700.958, 2.5))

    def test_text_numbers_become_numbers(self):
        c = clean()
        self.assertEqual((c["legacy_t"], c["remediated_t"], c["area_acres"], c["reclaimed_acres"], c["height_m"], c["start_year"]),
                         (110000, 13700.958, 21, 1, 14, 2019))

    def test_empty_or_zero_size_means_unknown(self):
        for empty in ("", None, "0.00", "n/a"):
            with self.subTest(empty=empty):
                c = clean(height=empty, area=empty, yearOfStart=empty)
                self.assertEqual((c["height_m"], c["area_acres"], c["start_year"]), (None, None, None))

    def test_zero_cleared_is_a_real_zero(self):
        c = clean(quantityLegacy="0.000", approxExtentLand=0)
        self.assertEqual((c["remediated_t"], c["reclaimed_acres"]), (0, 0))
        self.assertIsNone(clean(approxExtentLand=None)["reclaimed_acres"])

    def test_daily_log_is_in_date_order(self):
        self.assertEqual(clean()["daily"], [("2026-10-04", 7), ("2026-10-05", 121), ("2026-11-01", 234)])

    def test_name_position_and_dates(self):
        c = clean()
        self.assertEqual((c["label"], c["site_name"], c["city"], c["state"]), ("Some Town dumpsite", "Old dump", "Some Town", "Bihar"))
        self.assertEqual((c["lat"], c["lon"], c["precision"]), (26.1, 85.3, "city"))
        self.assertEqual((c["last_update"], c["joined"]), ("2026-11-27", "2026-09-23"))

    def test_an_outline_gives_its_name_and_its_size(self):
        square = [[77, 28.0], [77.01, 28.0], [77.01, 28.01], [77, 28.01], [77, 28.0]]  # about 983 m x 1108 m
        outline = {"properties": {"slug": "big-dump", "label": "Big dump, Town", "boundary_source": "OpenStreetMap way/1"},
                   "geometry": {"type": "Polygon", "coordinates": [square]}}
        c = clean(outline=outline)
        self.assertEqual((c["slug"], c["label"], c["outline_source"]), ("big-dump", "Big dump, Town", "OpenStreetMap way/1"))
        self.assertAlmostEqual(c["mapped_acres"], 983 * 1108 / 4046.86, delta=1)
        self.assertIsNone(clean()["mapped_acres"])


class SlugTest(unittest.TestCase):
    def test_same_slug_twice_is_made_unique_with_the_official_number(self):
        c = [{"slug": "town", "drap_id": 1}, {"slug": "town", "drap_id": 2}, {"slug": "other", "drap_id": 3}]
        claims.make_slugs_unique(c)
        self.assertEqual([x["slug"] for x in c], ["town-1", "town-2", "other"])


class RealSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.claims = claims.load_claims()

    def test_81_claims_each_with_its_own_address_and_a_position_in_india(self):
        self.assertEqual(len(self.claims), 81)
        self.assertEqual(len({c["slug"] for c in self.claims}), 81)
        self.assertEqual(len({c["label"] for c in self.claims}), 81)
        for c in self.claims:
            self.assertRegex(c["slug"], re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$"))
            self.assertTrue(6 < c["lat"] < 37 and 68 < c["lon"] < 98, c["slug"])

    def test_13_sites_have_an_outline(self):
        self.assertEqual(sum(c["outline"] is not None for c in self.claims), 13)

    def test_kilogram_logs_agree_with_the_daily_chart_in_tonnes(self):
        for c in self.claims:
            daily = sum(t for _, t in c["daily"])
            self.assertLessEqual(abs(daily - c["logged_out_t"]), max(60, 0.04 * daily), c["slug"])


if __name__ == "__main__":
    unittest.main()
