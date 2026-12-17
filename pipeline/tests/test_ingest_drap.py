"""Tests for the dashboard snapshot. The network is replaced by a small stand-in."""
import json
import pathlib
import sys
import tempfile
import unittest

import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import ingest_drap as ingest

TODAY = "2026-12-18"


class FakeResponse:
    def __init__(self, body, status_code=200):
        self.body, self.status_code = body, status_code

    def json(self):
        return self.body


class FakeDashboard:
    """Answers like the dashboard. `replies` overrides the reply of one endpoint."""

    def __init__(self, listed=2, counted=None, **replies):
        self.listed, self.counted = listed, listed if counted is None else counted
        self.replies, self.asked = replies, []

    def request(self, method, url, json=None, timeout=None):
        name = url.removeprefix(ingest.BASE)
        self.asked.append((name, json))
        if name in self.replies:
            reply = self.replies[name]
            reply = reply.pop(0) if isinstance(reply, list) else reply
            if isinstance(reply, Exception):
                raise reply
            return reply
        if name == "dumpsiteList":
            return FakeResponse({"data": {"data": [
                {"stateId": 1, "ulb_id": str(n), "Dumpsite_id": f"id-{n}",
                 "dumpsiteName": {"ulbName": "Town", "name": f"Site {n}"}} for n in range(self.listed)]}})
        if name == "drapCardData":
            return FakeResponse({"status": True, "data": {"dumpsiteCount": self.counted}})
        return FakeResponse({"status": True, "data": ["ok"]})


class FetchTest(unittest.TestCase):
    def fetch(self, dashboard):
        return ingest.fetch_snapshot(dashboard, TODAY, pause=0)

    def test_keeps_every_listed_site_with_its_three_replies(self):
        snap = self.fetch(FakeDashboard(listed=3))
        self.assertEqual([s["list_row"]["Dumpsite_id"] for s in snap["sites"]], ["id-0", "id-1", "id-2"])
        for site in snap["sites"]:
            self.assertEqual(set(site), {"list_row", "details", "cards_since_oct_2025", "chart_since_oct_2025"})

    def test_asks_only_for_the_seven_allowed_endpoints(self):
        dashboard = FakeDashboard()
        self.fetch(dashboard)
        self.assertEqual({name for name, _ in dashboard.asked}, {
            "kipdetails", "center_dumpsiteDetailsCardData", "drapCardData", "dumpsiteList",
            "getDumpsiteDetails", "dumpsite_card_data", "getDumpsiteChartData"})

    def test_asks_for_logs_from_october_2025_to_the_snapshot_day(self):
        dashboard = FakeDashboard(listed=1)
        self.fetch(dashboard)
        body = dict(dashboard.asked)["dumpsite_card_data"]
        self.assertEqual((body["fromDateTime"], body["toDateTime"]), ("2025-10-01 00:00:00", "2026-12-18 23:59:59"))

    def test_tries_again_after_a_short_failure(self):
        good = FakeResponse({"status": True, "data": ["ok"]})
        dashboard = FakeDashboard(listed=1, getDumpsiteDetails=[FakeResponse(None, 502), requests.Timeout(), good])
        self.assertEqual(self.fetch(dashboard)["sites"][0]["details"]["data"], ["ok"])

    def test_accepts_201_because_the_dashboard_answers_post_calls_with_it(self):
        reply = FakeResponse({"status": True, "data": ["ok"]}, 201)
        snap = self.fetch(FakeDashboard(listed=1, getDumpsiteDetails=reply))
        self.assertEqual(snap["sites"][0]["details"]["data"], ["ok"])

    def test_stops_when_a_call_keeps_failing(self):
        with self.assertRaisesRegex(ingest.SnapshotError, "getDumpsiteDetails.*HTTP 500"):
            self.fetch(FakeDashboard(getDumpsiteDetails=FakeResponse(None, 500)))

    def test_stops_when_the_reply_says_it_failed(self):
        for flag in ("status", "Status", "success"):
            with self.subTest(flag=flag), self.assertRaisesRegex(ingest.SnapshotError, "dumpsite_card_data"):
                self.fetch(FakeDashboard(dumpsite_card_data=FakeResponse({flag: False, "data": []})))

    def test_stops_when_the_list_is_shorter_than_the_dashboard_total(self):
        with self.assertRaisesRegex(ingest.SnapshotError, "2 sites listed.*81"):
            self.fetch(FakeDashboard(listed=2, counted=81))


class SaveTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = pathlib.Path(folder.name) / "new" / "drap_2026-12-18.json"

    def test_saved_file_reads_back_the_same_with_unix_line_endings(self):
        snap = {"sites": [{"name": "नांदेड़"}]}
        ingest.save_snapshot(snap, self.path)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), snap)
        self.assertNotIn(b"\r", self.path.read_bytes())

    def test_never_replaces_a_saved_snapshot(self):
        ingest.save_snapshot({"sites": [1]}, self.path)
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            ingest.save_snapshot({"sites": [2]}, self.path)
        self.assertEqual(self.path.read_bytes(), before)


class CommittedSnapshotTest(unittest.TestCase):
    def test_17_dec_snapshot_has_81_different_sites_and_no_failed_calls(self):
        text = (ingest.OUT / "drap_2026-12-17.json").read_text(encoding="utf-8")
        ids = {s["list_row"]["Dumpsite_id"] for s in json.loads(text)["sites"]}
        self.assertEqual(len(ids), 81)
        self.assertNotIn('"_error"', text)


if __name__ == "__main__":
    unittest.main()
