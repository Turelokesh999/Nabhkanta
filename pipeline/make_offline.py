"""Offline copy of the website for the demo: dist/nabhkanta-offline.zip (not committed).

The zip holds web/ and two start scripts. Unzip it, double-click start.bat (Windows) or run
./start.sh (Mac, Linux), and the site opens at http://localhost:8000 with no internet.

A part still marked "// TODO" (not finished yet) is replaced in the zip by P4's plain backup from
data/cache/backup_parts/ when one exists (plan.md section 9, "Backups"). The repo itself is never changed.

Run:  python pipeline/make_offline.py
"""
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
BACKUP = ROOT / "data" / "cache" / "backup_parts"
OUT = ROOT / "dist" / "nabhkanta-offline.zip"
PART_FOLDERS = ("list", "pages", "tools")
SKIP = (".test.html",)  # part tests are for building, not for the demo

START_BAT = """@echo off
cd /d "%~dp0"
echo Nabhkanta: opening http://localhost:8000  (close this window to stop)
start "" http://localhost:8000
python -m http.server 8000 --bind 127.0.0.1 --directory web || py -m http.server 8000 --bind 127.0.0.1 --directory web
pause
"""
START_SH = """#!/bin/sh
cd "$(dirname "$0")"
echo "Nabhkanta: opening http://localhost:8000  (Ctrl+C to stop)"
(sleep 1; open http://localhost:8000 2>/dev/null || xdg-open http://localhost:8000) &
python3 -m http.server 8000 --bind 127.0.0.1 --directory web
"""
README = """Nabhkanta offline copy

1. Unzip this folder.
2. Windows: double-click start.bat.  Mac or Linux: run ./start.sh
3. The site opens at http://localhost:8000. It needs Python 3 and no internet.
"""


def is_empty_part(path):
    return path.suffix == ".js" and path.parent.name in PART_FOLDERS and "// TODO" in path.read_text(encoding="utf-8")


def files(web=WEB, backup=BACKUP):
    """(path in the zip, file on disk, came from backup) for every file of the site."""
    out = []
    for f in sorted(p for p in web.rglob("*") if p.is_file()):
        if f.name.endswith(SKIP):
            continue
        swap = backup / f.name if is_empty_part(f) else None
        use = swap if swap and swap.is_file() else f
        out.append(("web/" + f.relative_to(web).as_posix(), use, use is not f))
    return out


def build(out=OUT, web=WEB, backup=BACKUP):
    listed = files(web, backup)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, f, _ in listed:
            z.write(f, "nabhkanta/" + name)
        z.writestr(zipfile.ZipInfo("nabhkanta/start.bat"), START_BAT.replace("\n", "\r\n"))
        info = zipfile.ZipInfo("nabhkanta/start.sh")
        info.external_attr = 0o755 << 16  # executable on Mac and Linux
        z.writestr(info, START_SH)
        z.writestr("nabhkanta/README.txt", README)
    return [name for name, _, swapped in listed if swapped]


if __name__ == "__main__":
    swapped = build()
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1e6:.1f} MB")
    print(f"{len(swapped)} unfinished parts taken from the backups:", *swapped, sep="\n  ")
    still = [f.relative_to(ROOT).as_posix() for f in WEB.rglob("*.js") if is_empty_part(f) and not (BACKUP / f.name).is_file()]
    if still:
        print("Still empty, no backup:", *still, sep="\n  ")
        sys.exit(1)
