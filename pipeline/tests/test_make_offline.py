"""Tests for the offline zip. Built from a small invented web folder in a temporary place."""
import pathlib
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import make_offline


class OfflineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = pathlib.Path(self.tmp.name)
        self.web, self.backup = t / "web", t / "backup"
        for path, text in {"index.html": "<p>hi</p>", "data/sites.json": "{}", "list/done.js": "NK.done = 1;",
                           "list/empty.js": "NK.empty = function () {\n  // TODO\n};", "tools/lost.js": "// TODO",
                           "list/done.test.html": "tests", "js/app.js": "// TODO is fine outside part folders"}.items():
            (self.web / path).parent.mkdir(parents=True, exist_ok=True)
            (self.web / path).write_text(text, encoding="utf-8")
        self.backup.mkdir()
        (self.backup / "empty.js").write_text("NK.empty = function () { return 1; };", encoding="utf-8")
        self.zip = t / "out.zip"
        self.swapped = make_offline.build(self.zip, self.web, self.backup)
        self.z = zipfile.ZipFile(self.zip)

    def tearDown(self):
        self.z.close()
        self.tmp.cleanup()

    def read(self, name):
        return self.z.read("nabhkanta/" + name).decode("utf-8")

    def test_an_empty_part_is_taken_from_the_backup(self):
        self.assertEqual(self.swapped, ["web/list/empty.js"])
        self.assertIn("return 1", self.read("web/list/empty.js"))

    def test_finished_parts_and_other_files_are_copied_as_they_are(self):
        self.assertEqual(self.read("web/list/done.js"), "NK.done = 1;")
        self.assertEqual(self.read("web/js/app.js"), "// TODO is fine outside part folders")
        self.assertEqual(self.read("web/data/sites.json"), "{}")

    def test_an_empty_part_without_a_backup_stays_empty(self):
        self.assertEqual(self.read("web/tools/lost.js"), "// TODO")

    def test_part_tests_are_left_out(self):
        self.assertNotIn("nabhkanta/web/list/done.test.html", self.z.namelist())

    def test_start_scripts_serve_web_on_this_computer_only(self):
        for name in ("start.bat", "start.sh"):
            self.assertIn("http.server 8000 --bind 127.0.0.1 --directory web", self.read(name))
        self.assertIn("\r\n", self.read("start.bat"))
        self.assertEqual(self.z.getinfo("nabhkanta/start.sh").external_attr >> 16, 0o755)


if __name__ == "__main__":
    unittest.main()
