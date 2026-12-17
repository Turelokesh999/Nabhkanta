"""T3 Land: how much of each site still looks like open dump from space, season by season.

For every site the AI model that was trained WITHOUT that site does the scoring (waste_model.load), or
the result would be a cheat. A pixel counts as open dump at a chance of 0.5. The cut-offs 0.6 and 0.4
give the low and high ends of the range.

The rules below are plan.md section 9 (T3 result). The "weak model" rule was fixed on 18 Dec 2026 from
the model's own per-site test scores, BEFORE any T3 result was looked at (bugs_and_risks.csv B-P4-02).

Run:  python pipeline/land.py     -> data/processed/land.json   (then python pipeline/export.py)
"""
import json
import pathlib

import numpy as np

import claims

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed" / "land.json"
ACRES_PER_PIXEL = 100 / 4046.8564224  # one 10 m x 10 m pixel
CUTS = (0.6, 0.5, 0.4)                # low, middle, high
MAX_HIDDEN = 0.2                      # more of the site hidden than this, and the season is not measured
WEAK = {"auc": 0.80, "recall": 0.30, "false_alarm": 0.15}
SOURCE = ("Nabhkanta land check on Copernicus Sentinel-2 pictures", None)
WHY_NOT = ["Cleared ground can stay bare for a long time, and bare ground can look like open dump from space",
           "The mapped outline may not match the part of the site that was cleared",
           "The latest pictures are from October to December, the earlier ones from November to February"]


def measure(p, site):
    """Chance map + site mask -> [low, middle, high] acres of open dump, or None if too much is hidden."""
    seen = site & np.isfinite(p)
    if not site.any() or 1 - seen.sum() / site.sum() > MAX_HIDDEN:
        return None
    scale = site.sum() / seen.sum()  # the hidden part is counted like the part we can see
    return [float((p[seen] >= cut).sum() * scale * ACRES_PER_PIXEL) for cut in CUTS]


def weak(entry):
    """True if the model's test on this very site was too poor to trust it there."""
    return (entry is None or entry["auc"] is None or entry["auc"] < WEAK["auc"]
            or entry["recall"] < WEAK["recall"] or entry["false_alarm"] > WEAK["false_alarm"])


def start_season(start_year, seasons):
    """The last dry season before the work started, but never before the first picture."""
    if not start_year or start_year <= 2019:
        return seasons[0]
    wanted = f"{start_year - 1}-{str(start_year)[2:]}"
    return wanted if wanted in seasons else seasons[0]


def _acres(a):
    return f"{a:.0f}" if a >= 10 or a == round(a) else f"{a:.1f}"


def _pack(findings):
    """The same result rule as T1 and T2 (claims.pack), so the validator can re-derive it."""
    findings = sorted(findings, key=lambda f: claims.LEVELS.index(f["level"]))
    levels = {f["level"] for f in findings}
    result = "inconsistent" if "bad" in levels else "cannot_tell" if "warn" in levels or "ok" not in levels else "consistent"
    return {"id": "land", "code": "T3", "name": "Land", "question": "Does it still look like open dump?",
            "result": result, "headline": findings[0]["text"], "findings": findings}


def check(claim, measured, model_entry):
    """claim + {seasons: {season: [low, mid, high] or None}, outline_acres} + the model's test on this site -> T3."""
    seasons = sorted(measured["seasons"])
    s0, s1 = start_season(claim["start_year"], seasons), seasons[-1]
    note = claims.finding("info", f"The {s1} pictures were taken from October to December 2026. The earlier seasons are from November to "
                          "February, so a small part of any change may be the time of year.", source=SOURCE)
    say = lambda level, text, could_be=(), **numbers: claims.finding(level, text, could_be, numbers, SOURCE)

    if weak(model_entry):
        found = "too few clear pixels of this dump to test it" if not model_entry or model_entry["auc"] is None else \
            f"in testing it found {round(100 * model_entry['recall'])}% of this dump"
        return _pack([say("info", f"Our AI does not recognise this dump well enough to judge it ({found}), so we do not use it here."), note])
    a0, a1 = measured["seasons"][s0], measured["seasons"][s1]
    for season, a in ((s0, a0), (s1, a1)):
        if a is None:
            return _pack([say("info", f"Clouds or gaps hide too much of the site in {season}, so the change cannot be measured."), note])
    if a0[1] < 1:
        return _pack([say("info", f"Our AI sees under 1 acre of open dump here in {s0}, too little to measure a change."), note])

    error = max(0.1 * measured["outline_acres"], (a0[2] - a0[0]) / 2, (a1[2] - a1[0]) / 2)
    drop, claimed = a0[1] - a1[1], claim["reclaimed_acres"]
    numbers = {"start_acres": round(a0[1], 1), "latest_acres": round(a1[1], 1), "error_acres": round(error, 1)}
    seen = f"Open dump surface: {_acres(a0[1])} acres in {s0}, {_acres(a1[1])} acres in {s1}, give or take {_acres(error)}."
    share = lambda part, whole: None if part is None or not whole else 100 * part / whole
    shares = [p for p in (share(claim["remediated_t"], claim["legacy_t"]), share(claimed, claim["area_acres"])) if p is not None]

    if shares and max(shares) >= 95 and a1[1] >= 0.7 * a0[1]:
        return _pack([say("bad", f"{seen} The dashboard says {max(shares):.0f}% is done, but most of that surface is still there.", WHY_NOT, **numbers), note])
    if claimed is not None and claimed >= 2 and drop > error and drop >= 0.5 * claimed:
        return _pack([say("ok", f"{seen} That drop supports the {_acres(claimed)} acres claimed as reclaimed.", **numbers), note])
    why = (f"The dashboard claims {_acres(claimed)} acres reclaimed, too little to see from space." if claimed is not None and claimed < 2
           else "The dashboard does not say how much land was reclaimed." if claimed is None
           else f"That is not enough to confirm the {_acres(claimed)} acres claimed as reclaimed.")
    return _pack([say("info", f"{seen} {why}", **numbers), note])


def main():
    import sentinel
    import waste_model
    from fetch_all import SEASONS, sites
    result = {}
    for site in sites():
        if site["properties"]["role"] != "audit":
            continue  # reference sites trained the model and never appear on the website
        slug, grid = site["properties"]["slug"], sentinel.Grid(site["geometry"])
        model = waste_model.load(slug)  # trained without this site
        seasons = {}
        for name, start, end in SEASONS:
            a = measure(waste_model.waste_map(model, sentinel.s2_season(grid, start, end)["img"]), grid.site)
            seasons[name] = None if a is None else [round(v, 2) for v in a]
        result[slug] = {"seasons": seasons, "outline_acres": round(claims.outline_acres(site["geometry"]), 2)}
        print(slug, {k: v and v[1] for k, v in seasons.items()})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
