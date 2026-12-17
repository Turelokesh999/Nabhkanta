"""Tests for T1, Records. Each rule is tested at its limit and just past it."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import claims

GOOD = {"drap_id": 500, "status": "On-Going", "legacy_t": 100000, "remediated_t": 80000, "area_acres": 10, "reclaimed_acres": 8,
        "height_m": 5, "logged_out_t": 50000, "fresh_in_t": 0, "last_update": "2026-12-10", "joined": "2026-01-10",
        "daily": [], "mapped_acres": None}


def check(earlier=(), **changes):
    return claims.check_records({**GOOD, **changes}, list(earlier))


def paper(metric, value):
    return {"drap_id": "500", "metric": metric, "value": str(value), "as_of": "2024-06-30",
            "source_name": "Old report", "source_url": "https://example.com/report"}


class RecordsTest(unittest.TestCase):
    def assertLevel(self, level, words, result):
        hits = [f for f in result["findings"] if words in f["text"]]
        self.assertEqual([f["level"] for f in hits], [level], [f["text"] for f in result["findings"]])
        expected = {"bad": "inconsistent", "warn": "cannot_tell", "ok": "consistent"}[level]
        self.assertEqual(result["result"], expected)

    def assertNothing(self, words, result):
        self.assertFalse([f["text"] for f in result["findings"] if words in f["text"]])

    def test_a_normal_site_is_consistent(self):
        self.assertEqual(check()["result"], "consistent")

    def test_waste_cleared_but_land_not_reclaimed(self):
        self.assertLevel("bad", "only 4.9 of 10 acres", check(remediated_t=95000, reclaimed_acres=4.9))
        self.assertEqual(check(remediated_t=95000, reclaimed_acres=5)["result"], "consistent")
        self.assertEqual(check(remediated_t=94900, reclaimed_acres=4.9)["result"], "consistent")

    def test_land_reclaimed_but_waste_not_cleared(self):
        self.assertLevel("bad", "only 59.9%", check(remediated_t=59900, reclaimed_acres=9.5))
        self.assertEqual(check(remediated_t=60000, reclaimed_acres=9.5)["result"], "consistent")
        self.assertEqual(check(remediated_t=59900, reclaimed_acres=9.4)["result"], "consistent")

    def test_log_larger_than_the_total(self):
        self.assertLevel("bad", "more than the total", check(logged_out_t=84001))
        self.assertNothing("more than the total", check(logged_out_t=84000))
        self.assertLevel("bad", "more than the total", check(remediated_t=0, reclaimed_acres=0, logged_out_t=44000))

    def test_a_ratio_of_about_1000_is_a_unit_mix_up_in_either_direction(self):
        self.assertLevel("warn", "1,000 times", check(logged_out_t=80000 * 1002))
        self.assertLevel("warn", "1,000 times", check(logged_out_t=80))
        self.assertLevel("bad", "more than the total", check(logged_out_t=80000 * 1200))

    def test_a_running_total_cannot_fall(self):
        for metric, now in (("remediated_t", 80000), ("reclaimed_acres", 8)):
            with self.subTest(metric=metric):
                self.assertLevel("bad", "cannot fall", check([paper(metric, now * 1.021)]))
                self.assertNothing("cannot fall", check([paper(metric, now * 1.02)]))
                self.assertLevel("ok", "Old report", check([paper(metric, now * 0.5)]))

    def test_two_figures_for_the_original_waste(self):
        self.assertLevel("bad", "original waste", check([paper("legacy_total_t", 111200)]))
        self.assertLevel("bad", "original waste", check([paper("legacy_total_t", 89900)]))
        self.assertLevel("ok", "original waste", check([paper("legacy_total_t", 111000)]))
        self.assertLevel("ok", "original waste", check([paper("legacy_total_t", 90000)]))

    def test_dates_and_small_amounts_are_easy_to_read(self):
        self.assertLevel("ok", "by 30 Jun 2024", check([paper("remediated_t", 70000)]))
        self.assertEqual([claims.tonnes(t) for t in (0, 0.3, 1.6, 62252, 5761000)],
                         ["0 tonnes", "0.3 tonnes", "1.6 tonnes", "62,252 tonnes", "57.61 lakh tonnes"])

    def test_an_old_paper_about_another_site_is_ignored(self):
        self.assertNothing("Old report", check([{**paper("remediated_t", 1e9), "drap_id": "501"}]))

    def test_the_old_paper_is_named_as_the_source(self):
        found = [f for f in check([paper("remediated_t", 1e6)])["findings"] if f["level"] == "bad"][0]
        self.assertEqual((found["source"], found["source_url"]), ("Old report", "https://example.com/report"))

    def test_fresh_waste_arriving_during_the_work(self):
        self.assertLevel("warn", "fresh waste", check(fresh_in_t=500))
        self.assertNothing("fresh waste", check(fresh_in_t=499))          # under 1% of what left
        self.assertNothing("fresh waste", check(fresh_in_t=500, logged_out_t=0))

    def test_no_update_for_over_90_days(self):
        self.assertLevel("warn", "No new log entry for 91 days", check(last_update="2026-09-17"))
        self.assertNothing("No new log entry", check(last_update="2026-09-18"))
        self.assertNothing("No new log entry", check(last_update="2026-01-01", status="Completed"))
        self.assertLevel("warn", "has no entry", check(last_update=None))
        self.assertNothing("has no entry", check(last_update=None, joined="2026-12-01"))

    def test_mapped_outline_of_a_very_different_size(self):
        self.assertLevel("warn", "mapped outline", check(mapped_acres=20.1))
        self.assertLevel("warn", "mapped outline", check(mapped_acres=4.9))
        self.assertNothing("mapped outline", check(mapped_acres=20))
        self.assertNothing("mapped outline", check(mapped_acres=5))

    def test_missing_numbers_give_cannot_tell(self):
        for field in ("legacy_t", "remediated_t", "area_acres", "reclaimed_acres"):
            with self.subTest(field=field):
                self.assertEqual(check(**{field: None})["result"], "cannot_tell")

    def test_every_question_comes_with_an_innocent_explanation(self):
        result = check([paper("legacy_total_t", 1e6), paper("remediated_t", 1e6)], remediated_t=99000, reclaimed_acres=1,
                       logged_out_t=2e5, fresh_in_t=9000, last_update=None, mapped_acres=90)
        asked = [f for f in result["findings"] if f["level"] in ("bad", "warn")]
        self.assertEqual(len(asked), 7)
        self.assertTrue(all(f["could_be"] for f in asked))
        self.assertEqual(result["headline"], result["findings"][0]["text"])
        self.assertEqual(result["findings"][0]["level"], "bad")


class RealRecordsTest(unittest.TestCase):
    def test_ghazipur_total_fell_between_two_official_papers(self):
        site = next(c for c in claims.load_claims() if c["slug"] == "ghazipur")
        texts = [f["text"] for f in claims.check_records(site, claims.load_earlier())["findings"] if f["level"] == "bad"]
        self.assertTrue(any("57.61 lakh" in t and "46.03 lakh" in t for t in texts), texts)


if __name__ == "__main__":
    unittest.main()
