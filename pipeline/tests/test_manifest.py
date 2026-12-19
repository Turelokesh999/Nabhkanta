"""Tests for the evidence fingerprints. Built in a small temporary git repo."""
import hashlib
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import manifest


def run(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        run(self.root, "init", "-q")
        run(self.root, "config", "user.email", "test@example.com")
        run(self.root, "config", "user.name", "test")
        run(self.root, "config", "core.autocrlf", "false")
        for name, text in {"web/data/sites.json": "{}\n", "data/raw/drap/a.json": "[1]\n",
                           "web/data/manifest.json": "old\n", "other/x.txt": "not evidence\n"}.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_bytes(text.encode())
        run(self.root, "add", ".")
        run(self.root, "commit", "-q", "-m", "x")

    def tearDown(self):
        self.tmp.cleanup()

    def test_fingerprints_committed_bytes(self):
        m = manifest.build(self.root, ["web/data", "data/raw/drap"])
        self.assertEqual(m["files"]["web/data/sites.json"], hashlib.sha256(b"{}\n").hexdigest())
        self.assertEqual(m["files"]["data/raw/drap/a.json"], hashlib.sha256(b"[1]\n").hexdigest())

    def test_skips_itself_and_other_folders(self):
        m = manifest.build(self.root, ["web/data", "data/raw/drap"])
        self.assertNotIn("web/data/manifest.json", m["files"])
        self.assertNotIn("other/x.txt", m["files"])

    def test_ignores_uncommitted_edits(self):
        (self.root / "web/data/sites.json").write_bytes(b"changed\n")
        m = manifest.build(self.root, ["web/data"])
        self.assertEqual(m["files"]["web/data/sites.json"], hashlib.sha256(b"{}\n").hexdigest())

    def test_records_commit(self):
        m = manifest.build(self.root, ["web/data"])
        self.assertEqual(len(m["commit"]), 40)
        self.assertEqual(m["algorithm"], "sha256")


if __name__ == "__main__":
    unittest.main()
