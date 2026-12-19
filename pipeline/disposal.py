"""F15 Proof-of-Disposal check: where did the cleared waste go?

Two parts, both in the `disposal` field of a site file (contracts.md):
1. How much of the cleared waste is soil and stones that needed somewhere to go. The share, 77 to 95%,
   is the range measured at four big-city dumps (CSE toolkit 2022, Graph 1: Mumbai, Ahmedabad,
   Hyderabad, Delhi). Shown as an estimate.
2. Places a public record ties to the site's waste (data/sites/disposal_places.json). For each, the
   same season two years apart is compared on Sentinel-2. The place counts as changed only if it lost
   more green (NDVI) or gained more bare ground (bare-soil index) than 95% of 300 nearby patches of
   the same shape, 300 m to 3 km away. The rule was set before any image was looked at.

The result is `consistent` (the land changed the way the record says) or `cannot_tell`. Never
`inconsistent`, and it never changes the site's verdict: an image cannot show what is under the
ground or where it came from.

Run:  python pipeline/disposal.py   -> data/processed/disposal.json and web/data/disposal/
"""
import json
import math

import numpy as np
from PIL import Image
from rasterio.features import rasterize
from rasterio.warp import transform_geom

import claims

PLACES = claims.ROOT / "data" / "sites" / "disposal_places.json"
OUT = claims.ROOT / "data" / "processed" / "disposal.json"
PICTURES = claims.ROOT / "web" / "data" / "disposal"
SHARE = (77, 95)  # soil + stones, % of excavated legacy waste
SHARE_SOURCE = {"title": "CSE, Legacy waste management and dumpsite remediation toolkit (2022), Graph 1",
                "url": "https://cseindia.org/content/downloadreports/11417", "accessed": "2026-12-20"}
CONTROLS = 300
RING_PX = (30, 300)  # 300 m to 3 km, in 10 m pixels
PASS = 0.95
SEED = 15


def soil_stones(cleared_t):
    """Tonnes of soil and stones implied by the cleared tonnes, low and high, rounded to 100."""
    if not cleared_t:
        return None
    t = round(cleared_t)
    return {"cleared_t": t, "soil_stones_pct_low": SHARE[0], "soil_stones_pct_high": SHARE[1],
            "soil_stones_t_low": int(round(t * SHARE[0] / 100, -2)),
            "soil_stones_t_high": int(round(t * SHARE[1] / 100, -2)), "share_source": SHARE_SOURCE}


def circle(lat, lon, acres, n=48):
    """A circle of the given area around a point, as a GeoJSON ring in degrees."""
    r = math.sqrt(acres * 4046.86 / math.pi)
    return [[lon + r * math.cos(2 * math.pi * k / n) / (111320 * math.cos(math.radians(lat))),
             lat + r * math.sin(2 * math.pi * k / n) / 110950] for k in range(n + 1)]


def shape(points):
    return {"type": "MultiPolygon", "coordinates": [[circle(p["lat"], p["lon"], p["acres"])] for p in points]}


def indices(img):
    """NDVI and bare-soil index from a [6, h, w] reflectance picture (blue green red nir swir1 swir2)."""
    b, _, r, n, s1, _ = img
    with np.errstate(invalid="ignore", divide="ignore"):
        return (n - r) / (n + r), ((s1 + r) - (n + b)) / ((s1 + r) + (n + b))


def compare(d_ndvi, d_bare, place, avoid, rng, controls=CONTROLS, ring=RING_PX):
    """Mean change inside `place` against `controls` copies of the same shape moved 300 m to 3 km away.
    `avoid` marks pixels a copy may not touch (the places themselves). Returns the numbers."""
    pix = np.argwhere(place)
    centre = pix.mean(0).astype(int)
    offsets = pix - centre
    h, w = place.shape
    score_n, score_b = float(np.nanmean(d_ndvi[place])), float(np.nanmean(d_bare[place]))
    got_n, got_b, tries = [], [], 0
    while len(got_n) < controls:
        tries += 1
        if tries > controls * 50:
            raise RuntimeError("not enough room around the place for the nearby fields")
        dist, angle = rng.uniform(*ring), rng.uniform(0, 2 * math.pi)
        p = offsets + [int(centre[0] + dist * math.sin(angle)), int(centre[1] + dist * math.cos(angle))]
        if p.min() < 0 or p[:, 0].max() >= h or p[:, 1].max() >= w or avoid[p[:, 0], p[:, 1]].any():
            continue
        n, b = np.nanmean(d_ndvi[p[:, 0], p[:, 1]]), np.nanmean(d_bare[p[:, 0], p[:, 1]])
        if np.isfinite(n) and np.isfinite(b):
            got_n.append(n)
            got_b.append(b)
    beat_n = float(np.mean(np.array(got_n) > score_n))  # share of fields that lost less green
    beat_b = float(np.mean(np.array(got_b) < score_b))  # share of fields that gained less bare ground
    return {"ndvi_change": round(score_n, 3), "bare_change": round(score_b, 3),
            "fields_beaten_pct": round(100 * max(beat_n, beat_b)), "fields_compared": controls,
            "changed": bool(max(beat_n, beat_b) >= PASS)}


def verdict(place, numbers):
    """The place's result, sentence and innocent explanations."""
    before, after = place["before"][0], place["after"][0]
    if numbers["changed"]:
        text = (f"Between winter {before} and winter {after} this land lost more green or gained more bare ground "
                f"than {numbers['fields_beaten_pct']}% of {numbers['fields_compared']} nearby fields. "
                "That fits the record. The image cannot show what is under the ground or where it came from.")
        return "consistent", text, ["The land was dug or levelled for another reason, such as building",
                                    "The field was left unsown that season"]
    text = (f"Between winter {before} and winter {after} this land changed no more than most nearby fields "
            f"(it beat {numbers['fields_beaten_pct']}% of {numbers['fields_compared']}). The images cannot confirm the record.")
    return "cannot_tell", text, ["Waste buried and covered with soil, then sown, can look like any field",
                                 "The place is smaller than a few 10 m satellite pixels"]


def run_place(place):
    """Download (cached), score and draw one place. Returns its entry for disposal.json."""
    import images  # needs the satellite libraries, so only imported when run
    import sentinel
    geom = shape(place["points"])
    grid = sentinel.Grid(geom, margin=3300)
    seasons = {k: sentinel.s2_season(grid, place[k][1], place[k][2], max_scenes=8) for k in ("before", "after")}
    to_grid = lambda g: rasterize([(transform_geom("EPSG:4326", f"EPSG:{grid.epsg}", g), 1)], (grid.h, grid.w),
                                  transform=grid.transform, dtype="uint8").astype(bool)
    mask = to_grid(geom)
    avoid = np.zeros_like(mask)
    for other in json.loads(PLACES.read_text(encoding="utf-8"))["places"]:
        avoid |= to_grid(shape(other["points"]))
    (nb, bb), (na, ba) = indices(seasons["before"]["img"]), indices(seasons["after"]["img"])
    numbers = compare(na - nb, ba - bb, mask, avoid, np.random.default_rng(SEED))
    result, text, could_be = verdict(place, numbers)

    view = sentinel.Grid(geom, margin=500)  # the picture: 500 m around the place
    pics = {k: sentinel.s2_season(view, place[k][1], place[k][2], max_scenes=8) for k in ("before", "after")}
    low, high = images.colour_range([p["img"] for p in pics.values()])
    folder = PICTURES / place["site"] / place["id"]
    folder.mkdir(parents=True, exist_ok=True)
    for k, p in pics.items():
        Image.fromarray(images.finish(images.picture(view, p["img"], low, high))).save(folder / f"{k}.jpg", quality=images.QUALITY, optimize=True)
    numbers.pop("changed")
    return {"id": place["id"], "name": place["name"], "kind": place["kind"], "record": place["record"],
            "record_source": place["record_source"], "points": place["points"], "image_bounds": images.corners(view),
            **{k: {"season": place[k][0], "dates": [s["date"] for s in pics[k]["scenes"]],
                   "image": f"disposal/{place['site']}/{place['id']}/{k}.jpg"} for k in ("before", "after")},
            "result": result, "text": text, "numbers": numbers, "could_be": could_be}


def main():
    found = {}
    for place in json.loads(PLACES.read_text(encoding="utf-8"))["places"]:
        entry = run_place(place)
        found.setdefault(place["site"], []).append(entry)
        print(place["site"], place["id"], entry["result"], entry["numbers"])
    OUT.write_text(json.dumps({"sites": found}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{sum(map(len, found.values()))} places -> {OUT.relative_to(claims.ROOT)}")


if __name__ == "__main__":
    main()
