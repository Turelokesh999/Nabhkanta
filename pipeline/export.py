"""Write the files the website reads into web/data/, exactly as contracts.md describes them.

Run:  python pipeline/export.py
"""
import datetime as dt
import json
import pathlib
import re

import claims
import disposal
import heights
import land
from verdict import decide

OUT = claims.ROOT / "web" / "data"
IMAGES = claims.ROOT / "data" / "processed" / "images.json"  # written by images.py
LAND = land.OUT  # written by land.py
HEIGHTS = heights.OUT  # written by heights.py
RADAR = claims.ROOT / "data" / "processed" / "radar_gate.json"  # written by radar_gate.py
NEIGHBOURS = claims.ROOT / "data" / "processed" / "neighbours.json"  # written by neighbours.py
DISPOSAL = disposal.OUT  # written by disposal.py
WORLDPOP = ("Population: WorldPop 2020, constrained, 100 m (CC BY 4.0, doi:10.5258/SOTON/WP00684)",
            "https://hub.worldpop.org/geodata/summary?id=49804", "2026-12-20")
SATELLITE = {"land": ("T3", "Land", "Does it still look like open dump?"),
             "activity": ("T4", "Activity", "Is the ground being worked?"),
             "height": ("T5", "Height", "Did the mound get lower?")}
PAPERS_READ = "2026-12-11"  # docs/research/round1_dossier.md
LIST_FIELDS = ("drap_id", "slug", "label", "city", "state", "lat", "lon", "precision", "status", "legacy_t",
               "remediated_t", "area_acres", "reclaimed_acres", "height_m")
EXTRA_FIELDS = ("site_name", "address", "last_update", "start_year", "logged_out_t", "fresh_in_t", "outline", "outline_source")


def not_run(check_id, claim, gate="pending"):
    code, name, question = SATELLITE[check_id]
    why = ("the radar test did not pass our own check, so this check is off for every site" if gate == "failed"
           else "we have no mapped outline of it yet" if not claim["outline"]
           else "laser heights were saved only for Bhalswa and Ghazipur" if check_id == "height"
           else "the satellite results are not ready yet")
    text = f"Not run for this site: {why}."
    found = claims.finding("info", text, source=("Nabhkanta", None))
    return {"id": check_id, "code": code, "name": name, "question": question, "result": "not_run", "headline": text, "findings": [found]}


def years(slug, pictures, measured=None):
    """The yearly pictures, with the open dump acres where the land check (T3) ran."""
    acres = lambda season: (measured or {}).get("seasons", {}).get(season) or [None, None, None]
    return [{"season": s["season"], "image": f"images/{slug}/{s['season']}.jpg", "dates": s["dates"],
             **dict(zip(("waste_acres_low", "waste_acres", "waste_acres_high"), [None if a is None else round(a, 1) for a in acres(s["season"])]))}
            for s in pictures["seasons"]]


def sources(claim, checks, pictures, passes=()):
    """Every public source behind the page, each listed once."""
    listed = [(*claims.DASHBOARD, claims.SNAPSHOT_DATE)]
    listed += [(f["source"], f["source_url"], PAPERS_READ) for c in checks for f in c["findings"]
               if f["source_url"] not in (None, claims.DASHBOARD[1])]
    if pictures:
        first, last = (pictures["seasons"][i]["dates"][i][:4] for i in (0, -1))
        listed.append((f"Satellite images: contains modified Copernicus Sentinel data {first}-{last}, via Microsoft Planetary Computer",
                       "https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a", "2026-12-18"))
    if passes:
        listed += [("Laser heights: NASA ICESat-2 ATL03, via OpenAltimetry", "https://openaltimetry.earthdatacloud.nasa.gov/", "2026-12-18"),
                   ("Height map 2011-15: Copernicus DEM GLO-30, via Microsoft Planetary Computer",
                    "https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30", "2026-12-18")]
    if claim["outline"]:
        listed += [("Site outline: OpenStreetMap contributors", f"https://www.openstreetmap.org/{way}", "2026-12-17")
                   for way in re.findall(r"way/\d+", claim["outline_source"])]
    else:
        listed.append(("Map position: OpenStreetMap contributors", "https://www.openstreetmap.org/copyright", "2026-12-18"))
    return [{"title": title, "url": url, "accessed": day} for title, url, day in dict.fromkeys(listed)]


def build_site(claim, earlier, pictures=None, measured=None, model=None, passes=None, radar_gate="pending", near=None, places=()):
    """`measured` is the site's entry of land.json and `model` its entry of the model card's per_site.
    Both are None when T3 cannot run: no outline, or the model failed its gate.
    `passes` is the site's list in heights.json, or None when T5 did not run there.
    `near` is the site's bands in neighbours.json, used only when the site has an outline.
    `places` is the site's list in disposal.json: places a public record ties to its waste."""
    t3 = land.check(claim, measured, model) if measured and pictures else not_run("land", claim)
    t5 = heights.check(claim, passes) if passes is not None and claim["outline"] else not_run("height", claim)
    checks = [claims.check_records(claim, earlier), claims.check_physics(claim), t3, not_run("activity", claim, radar_gate), t5]
    verdict, reason, decided_by = decide({c["id"]: c["result"] for c in checks})
    gone = disposal.soil_stones(claim["remediated_t"])
    if gone:
        gone["places"] = list(places)
    return {"schema_version": 1, "is_sample": False, "snapshot_date": claims.SNAPSHOT_DATE,
            **{k: claim[k] for k in LIST_FIELDS}, "verdict": verdict, "reason": reason, "decided_by": decided_by,
            **{k: claim[k] for k in EXTRA_FIELDS}, "checks": checks, "image_bounds": pictures["bounds"] if pictures else None,
            "years": years(claim["slug"], pictures, measured if t3["result"] != "not_run" and not land.weak(model) else None) if pictures else [],
            "height_passes": passes if t5["result"] != "not_run" else [], "story": None,
            "neighbours": {"source": "WorldPop 2020, constrained, 100 m", "year": 2020, "bands": near} if near and claim["outline"] else None,
            "sources": sources(claim, checks, pictures, passes if t5["result"] != "not_run" else ()) + (
                [{"title": WORLDPOP[0], "url": WORLDPOP[1], "accessed": WORLDPOP[2]}] if near and claim["outline"] else []) + (
                disposal_sources(gone) if gone else []),
            "disposal": gone}


def disposal_sources(gone):
    """The share's source and every place's record, each once, with an extra line for the place images."""
    listed = [gone["share_source"], *(p["record_source"] for p in gone["places"])]
    if gone["places"]:
        dates = sorted(d for p in gone["places"] for k in ("before", "after") for d in p[k]["dates"])
        listed.append({"title": f"Place images: contains modified Copernicus Sentinel data {dates[0][:4]}-{dates[-1][:4]}, via Microsoft Planetary Computer",
                       "url": "https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a", "accessed": "2026-12-20"})
    return list({x["title"]: x for x in listed}.values())


def list_entry(site):
    return {**{k: site[k] for k in (*LIST_FIELDS, "verdict", "reason", "decided_by")},
            "has_satellite": bool(site["years"]), "checks": {c["id"]: c["result"] for c in site["checks"]}}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def export(out=OUT):
    earlier = claims.load_earlier()
    pictures = json.loads(IMAGES.read_text(encoding="utf-8"))
    card = json.loads((out / "model_card.json").read_text(encoding="utf-8"))
    measured = json.loads(LAND.read_text(encoding="utf-8")) if LAND.exists() and card["gate"] == "passed" else {}
    per_site = {e["slug"]: e for e in card.get("per_site", [])}
    laser = json.loads(HEIGHTS.read_text(encoding="utf-8")) if HEIGHTS.exists() else {"gate": "pending", "sites": {}}
    lines = laser["sites"] if laser["gate"] == "passed" else {}
    radar = json.loads(RADAR.read_text(encoding="utf-8"))["gate"] if RADAR.exists() else "pending"
    near = json.loads(NEIGHBOURS.read_text(encoding="utf-8"))["sites"] if NEIGHBOURS.exists() else {}
    gone = json.loads(DISPOSAL.read_text(encoding="utf-8"))["sites"] if DISPOSAL.exists() else {}
    sites = [build_site(c, earlier, pictures.get(c["slug"]), measured.get(c["slug"]), per_site.get(c["slug"]), lines.get(c["slug"]), radar, near.get(c["slug"]),
                        gone.get(c["slug"], []))
             for c in claims.load_claims()]
    verdicts = [s["verdict"] for s in sites]
    summary = {
        "schema_version": 1, "is_sample": False, "snapshot_date": claims.SNAPSHOT_DATE,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totals": {"sites": len(sites), **{v: verdicts.count(v) for v in ("consistent", "inconsistent", "cannot_tell")}},
        "gates": {"land": card["gate"], "activity": radar, "height": laser["gate"]},
        "sites": [list_entry(s) for s in sites]}
    for site in sites:
        write(out / "sites" / f"{site['slug']}.json", site)
    for old in (out / "sites").glob("*.json"):  # files of an earlier run whose slug no longer exists
        if old.stem not in {s["slug"] for s in sites}:
            old.unlink()
    write(out / "sites.json", summary)
    return summary


if __name__ == "__main__":
    print(export()["totals"])
