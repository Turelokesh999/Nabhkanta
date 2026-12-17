"""Write the files the website reads into web/data/, exactly as contracts.md describes them.

Run:  python pipeline/export.py
"""
import datetime as dt
import json
import pathlib
import re

import claims
from verdict import decide

OUT = claims.ROOT / "web" / "data"
IMAGES = claims.ROOT / "data" / "processed" / "images.json"  # written by images.py
SATELLITE = {"land": ("T3", "Land", "Does it still look like open dump?"),
             "activity": ("T4", "Activity", "Is the ground being worked?"),
             "height": ("T5", "Height", "Did the mound get lower?")}
PAPERS_READ = "2026-12-11"  # docs/research/round1_dossier.md
LIST_FIELDS = ("drap_id", "slug", "label", "city", "state", "lat", "lon", "precision", "status", "legacy_t",
               "remediated_t", "area_acres", "reclaimed_acres", "height_m")
EXTRA_FIELDS = ("site_name", "address", "last_update", "start_year", "logged_out_t", "fresh_in_t", "outline", "outline_source")


def not_run(check_id, claim):
    code, name, question = SATELLITE[check_id]
    why = "the satellite results are not ready yet" if claim["outline"] else "we have no mapped outline of it yet"
    text = f"Not run for this site: {why}."
    found = claims.finding("info", text, source=("Nabhkanta", None))
    return {"id": check_id, "code": code, "name": name, "question": question, "result": "not_run", "headline": text, "findings": [found]}


def years(slug, pictures):
    """The yearly pictures. The acres stay empty until the land check (T3) has run."""
    return [{"season": s["season"], "image": f"images/{slug}/{s['season']}.jpg", "dates": s["dates"],
             "waste_acres": None, "waste_acres_low": None, "waste_acres_high": None} for s in pictures["seasons"]]


def sources(claim, checks, pictures):
    """Every public source behind the page, each listed once."""
    listed = [(*claims.DASHBOARD, claims.SNAPSHOT_DATE)]
    listed += [(f["source"], f["source_url"], PAPERS_READ) for c in checks for f in c["findings"]
               if f["source_url"] not in (None, claims.DASHBOARD[1])]
    if pictures:
        first, last = (pictures["seasons"][i]["dates"][i][:4] for i in (0, -1))
        listed.append((f"Satellite images: contains modified Copernicus Sentinel data {first}-{last}, via Microsoft Planetary Computer",
                       "https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a", "2026-12-18"))
    if claim["outline"]:
        listed += [("Site outline: OpenStreetMap contributors", f"https://www.openstreetmap.org/{way}", "2026-12-17")
                   for way in re.findall(r"way/\d+", claim["outline_source"])]
    else:
        listed.append(("Map position: OpenStreetMap contributors", "https://www.openstreetmap.org/copyright", "2026-12-18"))
    return [{"title": title, "url": url, "accessed": day} for title, url, day in dict.fromkeys(listed)]


def build_site(claim, earlier, pictures=None):
    checks = [claims.check_records(claim, earlier), claims.check_physics(claim)] + [not_run(c, claim) for c in SATELLITE]
    verdict, reason, decided_by = decide({c["id"]: c["result"] for c in checks})
    return {"schema_version": 1, "is_sample": False, "snapshot_date": claims.SNAPSHOT_DATE,
            **{k: claim[k] for k in LIST_FIELDS}, "verdict": verdict, "reason": reason, "decided_by": decided_by,
            **{k: claim[k] for k in EXTRA_FIELDS}, "checks": checks, "image_bounds": pictures["bounds"] if pictures else None,
            "years": years(claim["slug"], pictures) if pictures else [],
            "height_passes": [], "story": None, "neighbours": None, "sources": sources(claim, checks, pictures)}


def list_entry(site):
    return {**{k: site[k] for k in (*LIST_FIELDS, "verdict", "reason", "decided_by")},
            "has_satellite": bool(site["years"]), "checks": {c["id"]: c["result"] for c in site["checks"]}}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def export(out=OUT):
    earlier = claims.load_earlier()
    pictures = json.loads(IMAGES.read_text(encoding="utf-8"))
    sites = [build_site(c, earlier, pictures.get(c["slug"])) for c in claims.load_claims()]
    verdicts = [s["verdict"] for s in sites]
    card = json.loads((out / "model_card.json").read_text(encoding="utf-8"))
    summary = {
        "schema_version": 1, "is_sample": False, "snapshot_date": claims.SNAPSHOT_DATE,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "totals": {"sites": len(sites), **{v: verdicts.count(v) for v in ("consistent", "inconsistent", "cannot_tell")}},
        "gates": {"land": card["gate"], "activity": "pending", "height": "pending"},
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
