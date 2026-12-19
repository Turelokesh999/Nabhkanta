"""Fingerprints of the evidence, so anyone can show later that it was not changed.

Writes web/data/manifest.json: the SHA-256 of every file the website reads from web/data/, of the saved DRAP
copy and of the saved laser files, plus the git commit they come from. Each fingerprint is taken from the
file as git stores it (the same bytes the website serves), not from the working copy, because Windows
checkouts change line endings.

Then time-stamp the manifest once with OpenTimestamps (free, no account; only the fingerprint leaves the
computer). The stamp proves the manifest existed no later than that time:
      ots stamp web/data/manifest.json        -> web/data/manifest.json.ots
      ots upgrade web/data/manifest.json.ots  (a few hours later, once Bitcoin has confirmed it)

Run:  python pipeline/manifest.py
"""
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "data" / "manifest.json"
FOLDERS = ["web/data", "data/raw/drap", "data/raw/laser"]
SKIP = {"web/data/manifest.json", "web/data/manifest.json.ots"}


def git(*args, root=ROOT):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def build(root=ROOT, folders=FOLDERS):
    """The manifest as a dict. Only committed files count, so the commit fully describes what was stamped."""
    commit = git("rev-parse", "HEAD", root=root).decode().strip()
    names = git("ls-files", "-z", "--", *folders, root=root).decode().split("\0")
    files = {}
    for name in sorted(n for n in names if n and n not in SKIP):
        files[name] = hashlib.sha256(git("cat-file", "blob", f"HEAD:{name}", root=root)).hexdigest()
    return {"schema_version": 1, "algorithm": "sha256", "commit": commit, "files": files}


def main():
    manifest = build()
    OUT.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(manifest['files'])} files fingerprinted at commit {manifest['commit'][:7]} -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
