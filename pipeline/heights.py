"""T5 Height: did the mound get lower? Laser heights against a height map surveyed in 2011-15.

old map : Copernicus DEM GLO-30, surveyed 2011-2015 (via Microsoft Planetary Computer)
laser   : NASA ICESat-2 ATL03 photons, saved in data/raw/laser/ (OpenAltimetry). No new download:
          the NASA server gave 502 and 504 errors on 18 Dec (bugs_and_risks.csv R-06).

Each laser line crosses the site in a different place, so a pass is compared with the old map at the
same points, never with another pass. The two products use different height datums: that constant
offset is the median difference on ground outside the site. The noise is the spread of that difference
outside the site (1.4826 x median absolute deviation, a robust standard deviation).

The rule is plan.md section 9 (T5 result). A "point" is one 20 m step along the laser line.

Run:  python pipeline/heights.py    -> data/processed/heights.json   (then python pipeline/export.py)
"""
import json
import pathlib

import numpy as np

import claims

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "laser"
OUT = ROOT / "data" / "processed" / "heights.json"
GATE_SITES = ("bhalswa", "ghazipur")  # plan.md section 3: the T5 gate needs profiles for both
STEP_M = 20          # one point = the photons in 20 m of the line
MIN_PHOTONS = 6      # fewer photons in a step and the step is dropped
MAX_SPREAD_M = 8     # photons spread over more height than this are trees, towers or noise
MIN_OUTSIDE = 5      # points on ground outside the site needed to find the offset and noise
WEAK_BELOW = 10      # plan.md: a pass with fewer points on the site is weak and decides nothing
SOURCE = ("Nabhkanta height check on NASA ICESat-2 laser heights and the Copernicus 2011-15 height map", None)
WHY_HIGHER = ["The 2011-15 map and the laser measure slightly different things, such as the top of plants or sheds",
              "Waste may have been added between 2015 and the start of the work",
              "The laser line may cross a part of the site that was not cleared yet"]


def bin_line(x, y, h):
    """Photons of one laser beam (metres, in a local map grid) -> median x, y, height of each 20 m step."""
    step = np.round(y / STEP_M).astype(int)  # the lines run nearly north to south over India
    rows = []
    for s in np.unique(step):
        m = step == s
        if m.sum() < MIN_PHOTONS or np.percentile(h[m], 75) - np.percentile(h[m], 25) > MAX_SPREAD_M:
            continue
        rows.append((np.median(x[m]), np.median(y[m]), np.median(h[m])))
    return tuple(np.array(rows).reshape(-1, 3).T)


def compare(date, X, Y, H, old, inside, outside):
    """One beam's points + the old map height at each point and where each point lies -> a height pass, or None."""
    ok = np.isfinite(old)
    if (inside & ok).sum() < 1 or (outside & ok).sum() < MIN_OUTSIDE:
        return None
    d = H - old
    offset = np.median(d[outside & ok])
    noise = 1.4826 * np.median(np.abs(d[outside & ok] - offset))
    order = [i for i in np.argsort(Y) if ok[i]]
    first = order[0]
    points = int((inside & ok).sum())
    return {"date": date, "points_on_site": points, "change_m": round(float(np.median((d - offset)[inside & ok])), 1),
            "noise_m": round(float(noise), 1), "weak": points < WEAK_BELOW,
            "profile": [{"distance_m": round(float(np.hypot(X[i] - X[first], Y[i] - Y[first]))), "old_m": round(float(old[i]), 1),
                         "new_m": round(float(H[i] - offset), 1), "on_site": bool(inside[i])} for i in order]}


def site_passes(raw, grid, old_map):
    """Saved photons of one site -> its height passes in time order, one per date: the beam with most points on site."""
    from pyproj import Transformer
    from scipy.ndimage import binary_dilation, map_coordinates
    to_grid = Transformer.from_crs("EPSG:4326", f"EPSG:{grid.epsg}", always_xy=True)
    near_site = binary_dilation(grid.site, iterations=6)  # 60 m: not "outside" if this close
    best = {}
    for p in raw:
        photons = p["photons"] or []
        for beam in sorted({q[0] for q in photons}):
            a = np.array([q[1:] for q in photons if q[0] == beam], float)  # lat, lon, height
            x, y = to_grid.transform(a[:, 1], a[:, 0])
            X, Y, H = bin_line(np.asarray(x), np.asarray(y), a[:, 2])
            if not len(X):
                continue
            col, row = (X - grid.x0) / 10 - 0.5, (grid.y1 - Y) / 10 - 0.5
            old = map_coordinates(old_map, [row, col], order=1, cval=np.nan)
            ci, ri = np.round(col).astype(int), np.round(row).astype(int)
            on_grid = (ci >= 0) & (ci < grid.w) & (ri >= 0) & (ri < grid.h)
            ci, ri = np.clip(ci, 0, grid.w - 1), np.clip(ri, 0, grid.h - 1)
            found = compare(p["date"], X, Y, H, old, on_grid & grid.site[ri, ci], on_grid & ~near_site[ri, ci])
            if found and found["points_on_site"] > best.get(p["date"], {"points_on_site": 0})["points_on_site"]:
                best[p["date"]] = found
    return [best[d] for d in sorted(best)]


def gate(by_site):
    """plan.md section 3: passed if Bhalswa and Ghazipur both have a profile from the saved photon files."""
    return "passed" if all(by_site.get(s) for s in GATE_SITES) else "failed"


def _pack(findings):
    """The same result rule as T1 and T2 (claims.pack), so the validator can re-derive it."""
    findings = sorted(findings, key=lambda f: claims.LEVELS.index(f["level"]))
    levels = {f["level"] for f in findings}
    result = "inconsistent" if "bad" in levels else "cannot_tell" if "warn" in levels or "ok" not in levels else "consistent"
    return {"id": "height", "code": "T5", "name": "Height", "question": "Did the mound get lower?",
            "result": result, "headline": findings[0]["text"], "findings": findings}


def _when(day):
    y, m, d = day.split("-")
    return f"{int(d)} {('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')[int(m) - 1]} {y}"


def check(claim, passes):
    """claim + the site's height passes -> T5, as in plan.md section 9."""
    say = lambda level, text, could_be=(), **numbers: claims.finding(level, text, could_be, numbers, SOURCE)
    unknown = say("info", "How much the mound grew between 2015 and the start of the work is unknown, so a surface "
                          "that did not change proves nothing either way.")
    strong = [p for p in passes if not p["weak"]]
    if not strong:
        text = ("No laser line crossed the site." if not passes else
                f"The laser lines touched the site at under {WEAK_BELOW} points each, too few to judge.")
        return _pack([say("info", text), unknown])
    p = strong[-1]
    cleared = None if not claim["legacy_t"] or claim["remediated_t"] is None else 100 * claim["remediated_t"] / claim["legacy_t"]
    change, limit = p["change_m"], 2 * p["noise_m"]
    numbers = {"change_m": change, "noise_m": p["noise_m"], "points_on_site": p["points_on_site"]}
    seen = (f"On {_when(p['date'])} the laser measured the site {abs(change):.1f} m {'lower' if change < 0 else 'higher'} "
            f"than in 2011-15, at {p['points_on_site']} points, give or take {p['noise_m']:.1f} m.")
    if cleared is not None and cleared >= 95 and change > limit:
        return _pack([say("bad", f"{seen} The dashboard says {cleared:.0f}% of the waste is cleared, but the surface is higher.",
                          WHY_HIGHER, **numbers), unknown])
    if cleared is not None and cleared >= 30 and change < -limit:
        return _pack([say("ok", f"{seen} That fits the {cleared:.0f}% of the waste claimed as cleared.", **numbers), unknown])
    why = ("The dashboard does not say how much waste was cleared." if cleared is None
           else f"A higher surface counts against the claim only when 95% or more is claimed as cleared; the dashboard says {cleared:.0f}%."
           if change > limit else
           f"A lower surface supports the claim only when 30% or more is claimed as cleared; the dashboard says {cleared:.0f}%."
           if change < -limit else
           f"That change is within the noise, so it cannot judge the {cleared:.0f}% claimed as cleared.")
    return _pack([say("info", f"{seen} {why}", **numbers), unknown])


def main():
    import sentinel
    from fetch_all import sites
    by_site = {}
    for site in sites():
        slug = site["properties"]["slug"]
        f = RAW / f"{slug}_icesat2.json"
        if site["properties"]["role"] != "audit" or not f.exists():
            continue
        grid = sentinel.Grid(site["geometry"])
        by_site[slug] = site_passes(json.loads(f.read_text(encoding="utf-8")), grid, baseline(grid))
        print(slug, [(p["date"], p["points_on_site"], p["change_m"], p["noise_m"]) for p in by_site[slug]])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"gate": gate(by_site), "sites": by_site}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("gate", gate(by_site))


def baseline(grid):
    """The 2011-15 height map on the site's 10 m grid, saved in data/cache/."""
    import sentinel
    f = sentinel.CACHE / f"dem_{grid.key}.npy"
    if f.exists():
        return np.load(f)
    out = np.full((grid.h, grid.w), np.nan, "float32")
    for ft in sentinel.search("cop-dem-glo-30", grid.bbox, "2010-01-01", "2026-12-31"):
        a = grid.crop("cop-dem-glo-30", ft["id"], ["data"], "bilinear")[0]
        out = np.where(np.isfinite(out), out, a)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.save(f, out)
    return out


if __name__ == "__main__":
    main()
