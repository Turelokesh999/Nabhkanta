"""Turn the saved DRAP snapshot into clean claims, one per site."""
import csv
import datetime as dt
import json
import math
import pathlib
import re

from pyproj import Geod

ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "raw" / "drap" / "drap_2026-12-17.json"  # fixed, so results can be repeated
SNAPSHOT_DATE = SNAPSHOT.stem[5:]
ACRE = 4046.86  # square metres


def number(value, zero_is_unknown=False):
    """A number, or None for anything empty, unreadable or negative."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x) or x < 0 or (x == 0 and zero_is_unknown):
        return None
    return int(x) if x == int(x) else x


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def outline_acres(geometry):
    """Real area on the ground of a Polygon or MultiPolygon."""
    parts = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    size = lambda ring: abs(Geod(ellps="WGS84").polygon_area_perimeter(*zip(*ring))[0])
    return sum(size(p[0]) - sum(size(hole) for hole in p[1:]) for p in parts) / ACRE


def clean_claim(site, point, outline=None):
    """One site of the snapshot, with the contract's field names and units."""
    row, x = site["list_row"], site["details"]["data"][0]  # when there are more rows, they are copies
    cards, trend = site["cards_since_oct_2025"]["data"], site["chart_since_oct_2025"]["data"]["trendData"]
    year = number(x["yearOfStart"], zero_is_unknown=True)
    known = outline["properties"] if outline else {}
    return {
        "drap_id": row["Id"], "slug": known.get("slug") or slugify(point["city"]),
        "label": known.get("label") or f"{point['city']} dumpsite", "city": point["city"], "state": point["state"],
        "lat": float(point["lat"]), "lon": float(point["lon"]), "precision": point["precision"],
        "site_name": x["name"].strip() or None, "address": x["address"],
        "status": {"APPROVEDBYCENTRE": "Approved by centre"}.get(x["presetStatus"], x["presetStatus"]),
        "start_year": int(year) if year else None,
        "legacy_t": number(x["wasteQuantity"], zero_is_unknown=True), "remediated_t": number(x["quantityLegacy"]),
        "area_acres": number(x["area"], zero_is_unknown=True), "reclaimed_acres": number(x["approxExtentLand"]),
        "height_m": number(x["height"], zero_is_unknown=True),
        "last_update": (row["lastUpdatedDate"] or "")[:10] or None, "joined": row["Createdat"][:10],
        # the dashboard keeps these two in kilograms, although the page labels them as tonnes
        "logged_out_t": number(cards["remediationWaste"] / 1000), "fresh_in_t": number(cards["freshWaste"] / 1000),
        "daily": sorted((dt.datetime.strptime(day, "%d-%m-%Y").date().isoformat(), number(tonnes) or 0)
                        for day, tonnes in zip(trend["series"], trend["amount"], strict=True)),
        "outline": outline["geometry"] if outline else None, "outline_source": known.get("boundary_source"),
        "mapped_acres": outline_acres(outline["geometry"]) if outline else None}


def make_slugs_unique(claims):
    used = [c["slug"] for c in claims]
    for c in claims:
        if used.count(c["slug"]) > 1:
            c["slug"] += f"-{c['drap_id']}"


def load_claims():
    """All sites of the snapshot, in the order of their official number."""
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    with open(ROOT / "data/reference/city_points.csv", encoding="utf-8", newline="") as f:
        points = {int(r["drap_id"]): r for r in csv.DictReader(f)}
    shapes = json.loads((ROOT / "data/sites/boundaries.geojson").read_text(encoding="utf-8"))["features"]
    outlines = {s["properties"]["drap_id"]: s for s in shapes if s["properties"]["role"] == "audit"}
    claims = [clean_claim(s, points[s["list_row"]["Id"]], outlines.get(s["list_row"]["Id"])) for s in snapshot["sites"]]
    make_slugs_unique(claims)
    return sorted(claims, key=lambda c: c["drap_id"])
