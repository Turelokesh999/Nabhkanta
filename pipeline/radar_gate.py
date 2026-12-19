"""T4 gate (plan.md section 3): does radar activity tell a worked site from an idle one?

active_share = the part of the site where the radar signal (VV, dB) varies over time more than
on 95% of the land around it, so about 5% is normal (plan.md, "T4 result").

Two sites with outlines, picked by the work they log since Oct 2025 (DRAP, saved 17 Dec 2026):
Ghazipur 15.5 lakh t logged out (heavy work) and Kodungaiyur 1.6 t (almost none).
Rule set before any number was looked at: PASS if Ghazipur's share is 15% or more (the "worked"
level of the T4 rule) and at least twice Kodungaiyur's. Otherwise T4 is not_run everywhere.

Writes data/processed/radar_gate.json. Uses saved radar in data/cache/ when it is there.
Run:  python pipeline/radar_gate.py
"""
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed" / "radar_gate.json"
RADAR = ("2025-10-01", "2026-12-17")
BUSY, IDLE = "ghazipur", "kodungaiyur"
NEED_SHARE, NEED_RATIO = 0.15, 2


def active_share(vv, site):
    """vv[t,h,w] in dB, site[h,w] True inside the outline -> (share, threshold in dB)."""
    seen = np.isfinite(vv).sum(0) >= max(5, len(vv) // 2)  # pixels seen on at least half the dates
    spread = np.full(site.shape, np.nan, "float32")
    spread[seen] = np.nanstd(vv[:, seen], axis=0)
    threshold = float(np.percentile(spread[seen & ~site], 95))
    return float((spread[seen & site] > threshold).mean()), threshold


def passes(busy, idle):
    return busy >= NEED_SHARE and busy >= NEED_RATIO * idle


def main():
    import sentinel
    outlines = {f["properties"]["slug"]: f["geometry"]
                for f in json.loads((ROOT / "data/sites/boundaries.geojson").read_text(encoding="utf-8"))["features"]}
    sites = {}
    for slug in (BUSY, IDLE):
        grid = sentinel.Grid(outlines[slug])
        s = sentinel.s1_series(grid, *RADAR, every_days=12)
        share, threshold = active_share(s["vv"], grid.site)
        sites[slug] = {"active_share": round(share, 3), "threshold_db": round(threshold, 2), "dates": len(s["scenes"]),
                       "first": s["scenes"][0]["date"], "last": s["scenes"][-1]["date"], "orbit": s["scenes"][0]["orbit"]}
        print(slug, sites[slug])
    gate = "passed" if passes(sites[BUSY]["active_share"], sites[IDLE]["active_share"]) else "failed"
    result = {"gate": gate, "rule": f"{BUSY} active_share >= {NEED_SHARE} and >= {NEED_RATIO} x {IDLE}",
              "source": "Sentinel-1 RTC via Microsoft Planetary Computer, one repeat orbit, every 12 days", "sites": sites}
    OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("gate", gate)


if __name__ == "__main__":
    main()
