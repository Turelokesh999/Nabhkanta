"""Download the yearly satellite images of every outline into data/cache/. Safe to run again: it resumes.

Run:  python pipeline/fetch_all.py            all 20 sites
      python pipeline/fetch_all.py ghazipur   only the named sites
"""
import json
import pathlib
import sys

import numpy as np

import sentinel

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Dry season only, so the sky is clear. The latest season is shorter because it is still running.
SEASONS = [(f"{y}-{(y + 1) % 100}", f"{y}-11-01", f"{y + 1}-02-28") for y in range(2018, 2026)]
SEASONS.append(("2026-27", "2026-10-15", "2026-12-17"))


def sites():
    return json.loads((ROOT / "data/sites/boundaries.geojson").read_text(encoding="utf-8"))["features"]


def main():
    sys.stdout.reconfigure(line_buffering=True)
    wanted, ready, problems = set(sys.argv[1:]), 0, []
    chosen = [s for s in sites() if not wanted or s["properties"]["slug"] in wanted]
    for site in chosen:
        slug, grid = site["properties"]["slug"], sentinel.Grid(site["geometry"])
        for season, start, end in SEASONS:
            try:
                img = sentinel.s2_season(grid, start, end)["img"]
            except Exception as e:  # keep going, and report it at the end
                problems.append(f"{slug} {season}: {e}")
                continue
            ready += 1
            gap = 100 * np.isnan(img).any(0)[grid.site].mean()
            if gap > 1:
                problems.append(f"{slug} {season}: {gap:.0f}% of the site has no clear view")
        print("checked", slug)
    print(f"{ready} of {len(chosen) * len(SEASONS)} images ready, {len(problems)} problems")
    print(*problems, sep="\n")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
