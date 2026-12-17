"""Turn the saved DRAP snapshot into clean claims, one per site, and check them without a satellite.

T1 Records: do the official papers agree?
T2 Physics: could that much waste fit there, and move that fast?
"""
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


# ---- findings ----

DASHBOARD = (f"DRAP dashboard, saved {SNAPSHOT_DATE}", "https://sbmurban.org/drap/")
CHECKS = {"records": ("T1", "Records", "Do the official papers agree?"),
          "physics": ("T2", "Physics", "Is the claim physically possible?")}
LEVELS = ("bad", "warn", "ok", "info")


def finding(level, text, could_be=(), numbers=None, source=DASHBOARD):
    """One plain sentence. `could_be` lists innocent explanations, needed for every bad or warn."""
    return {"level": level, "text": text, "could_be": list(could_be), "numbers": numbers or {},
            "source": source[0], "source_url": source[1]}


def pack(check_id, findings):
    """Findings to a check, with the result rule of contracts.md for T1 and T2."""
    levels = {f["level"] for f in findings}
    result = "inconsistent" if "bad" in levels else "cannot_tell" if "warn" in levels or "ok" not in levels else "consistent"
    findings = sorted(findings, key=lambda f: LEVELS.index(f["level"]))
    code, name, question = CHECKS[check_id]
    return {"id": check_id, "code": code, "name": name, "question": question, "result": result,
            "headline": findings[0]["text"], "findings": findings}


def tonnes(t):
    if t >= 1e5:
        return f"{t / 1e5:.2f} lakh tonnes"
    return f"{t:,.0f} tonnes" if t >= 10 or t == 0 else f"{t:.1f} tonnes"


def date_text(iso):
    day = dt.date.fromisoformat(iso)
    return f"{day.day} {day:%b %Y}"


def percent(share):
    return f"{share * 100:.1f}".removesuffix(".0") + "%"


# ---- T1 Records ----

def load_earlier():
    """Figures that other official papers gave for the same sites."""
    with open(ROOT / "data/reference/crosscheck_claims.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_records(c, earlier):
    """The T1 rules of plan.md, section 9."""
    found, total, cleared = [], c["legacy_t"], c["remediated_t"]
    acres, reclaimed, out, fresh = c["area_acres"], c["reclaimed_acres"], c["logged_out_t"], c["fresh_in_t"]

    if None in (total, cleared, acres, reclaimed):
        found.append(finding("warn", "The record has gaps, so waste cleared and land reclaimed cannot be compared.",
                             ["The form was not filled in completely"]))
    else:
        waste, land = cleared / total, reclaimed / acres
        numbers = {"cleared_pct": round(waste * 100, 1), "reclaimed_pct": round(land * 100, 1)}
        if waste >= 0.95 and land < 0.5:
            found.append(finding("bad", f"{percent(waste)} of the waste is recorded as cleared, but only {reclaimed:g} of {acres:g} acres "
                                 f"({percent(land)}) as reclaimed.",
                                 ["Part of the plot never held waste", "The reclaimed-area field was not updated"], numbers))
        elif land >= 0.95 and waste < 0.6:
            found.append(finding("bad", f"{reclaimed:g} of {acres:g} acres are recorded as reclaimed, but only {percent(waste)} of the waste as cleared.",
                                 ["The total area was typed into the reclaimed-area field"], numbers))
        else:
            found.append(finding("ok", f"Waste cleared ({percent(waste)}) and land reclaimed ({percent(land)}) do not contradict each other.",
                                 numbers=numbers))

    if cleared is not None and out:
        ratio, numbers = out / cleared if cleared else float("inf"), {"logged_t": round(out), "total_t": round(cleared)}
        if cleared and (900 <= ratio <= 1100 or 900 <= 1 / ratio <= 1100):
            found.append(finding("warn", f"The daily log ({tonnes(out)}) and the total cleared ({tonnes(cleared)}) differ by about 1,000 times.",
                                 ["Kilograms and tonnes were mixed up", "Most of the work was done before daily logging began"], numbers))
        elif ratio > 1.05:
            found.append(finding("bad", f"The daily log since October 2025 ({tonnes(out)}) is more than the total ever cleared ({tonnes(cleared)}).",
                                 ["The same entries were typed twice", "The total was not updated after the log"], numbers))

    for paper in earlier:
        if int(paper["drap_id"]) != c["drap_id"]:
            continue
        before, now = float(paper["value"]), {"legacy_total_t": total, "remediated_t": cleared, "reclaimed_acres": reclaimed}[paper["metric"]]
        if now is None:
            continue
        what = {"legacy_total_t": "original waste", "remediated_t": "waste cleared", "reclaimed_acres": "land reclaimed"}[paper["metric"]]
        show = (lambda v: f"{v:g} acres") if paper["metric"] == "reclaimed_acres" else tonnes
        source, numbers = (paper["source_name"], paper["source_url"]), {"earlier": before, "now": now}
        if paper["metric"] == "legacy_total_t" and abs(now - before) / max(now, before) > 0.1:
            found.append(finding("bad", f"{paper['source_name']} gave {show(before)} as the original waste. The dashboard now says {show(now)}.",
                                 ["The site was surveyed again", "The two papers count different things"], numbers, source))
        elif paper["metric"] != "legacy_total_t" and before > now * 1.02:
            found.append(finding("bad", f"{paper['source_name']} gave {show(before)} of {what} by {date_text(paper['as_of'])}. The dashboard now says {show(now)}. "
                                 "A running total cannot fall.",
                                 ["The site was surveyed again", "The two papers count different things"], numbers, source))
        else:
            found.append(finding("ok", f"{paper['source_name']} gave {show(before)} of {what} by {date_text(paper['as_of'])}. "
                                 f"That fits the dashboard ({show(now)}).", (), numbers, source))

    if out and fresh >= 0.01 * out:  # under 1% is too little to ask about
        unit = total and fresh > total
        found.append(finding("warn", f"While {tonnes(out)} of old waste was logged out, {tonnes(fresh)} of fresh waste was logged in."
                             + (" That is more than the whole dump ever held." if unit else ""),
                             ["The entry is in the wrong unit"] if unit else ["Fresh waste may go to a separate plant on the same plot"],
                             {"out_t": round(out), "in_t": round(fresh)}))

    if c["status"] != "Completed":  # a finished site has nothing left to report
        days = (dt.date.fromisoformat(SNAPSHOT_DATE) - dt.date.fromisoformat(c["last_update"] or c["joined"])).days
        if days > 90:
            text = f"No new log entry for {days} days" if c["last_update"] else f"The daily log has no entry since the site joined {days} days ago"
            found.append(finding("warn", f"{text}, although the work is listed as \"{c['status']}\".",
                                 ["The work is paused or has not started", "The operator stopped reporting"], {"days": days}))

    mapped = c["mapped_acres"]
    if mapped and acres and not 0.5 <= mapped / acres <= 2:
        found.append(finding("warn", f"The record says {acres:g} acres, but the mapped outline covers {mapped:.0f} acres.",
                             ["Only the part still to be cleared was entered", "The outline includes a treatment plant or other land"],
                             {"official_acres": acres, "mapped_acres": round(mapped, 1)},
                             ("DRAP dashboard and OpenStreetMap outline", DASHBOARD[1])))
    return pack("records", found)


# ---- T2 Physics ----

USUAL_DENSITY, MAX_DENSITY, ROCK_DENSITY = 1.3, 1.7, 2.65  # tonnes per cubic metre
MAX_HEIGHT_M = 70
MAX_DAY_T = 21500
JOINING_DAYS = 7  # a large entry this close to joining is an opening balance
TRUCK_T = 10      # only to make a daily figure easy to picture


def check_physics(c):
    """The T2 rules of plan.md, section 9. A box filled to the top is the most generous case."""
    found, waste, acres, height = [], c["legacy_t"], c["area_acres"], c["height_m"]
    gaps = [name for name, value in (("original waste", waste), ("area", acres), ("height", height)) if value is None]
    if gaps:
        found.append(finding("warn", f"The official record has {' and '.join('no ' + g for g in gaps)}, so we cannot test whether the waste fits.",
                             ["The form was not filled in completely"]))
    else:
        space = acres * ACRE * height
        density = waste / space
        numbers = {"needed_density": round(density, 2), "space_m3": round(space)}
        size = f"{tonnes(waste)} on {acres:g} acres at {height:g} m"
        why = ["Part of the waste lies below ground level", "The area or height is only for the part still to be cleared",
               "One of the figures has a typing error"]
        if density > MAX_DENSITY:
            compare = f"Rock is about {ROCK_DENSITY}." if density > ROCK_DENSITY else "Old landfill waste is usually below 1.3."
            found.append(finding("bad", f"{size} needs at least {density:.1f} tonnes in every cubic metre. {compare}", why, numbers))
        elif density >= USUAL_DENSITY:
            found.append(finding("warn", f"{size} fits only if the waste is unusually dense: {density:.2f} tonnes in every cubic metre.", why, numbers))
        elif height <= MAX_HEIGHT_M:
            found.append(finding("ok", f"The waste could fit: {size} needs {density:.2f} tonnes in every cubic metre, which is normal.", numbers=numbers))
        if height > MAX_HEIGHT_M:
            found.append(finding("warn", f"The recorded height is {height:g} m, which is very tall for a dump. It is probably in another unit.",
                                 ["The height is in feet", "It is the height above sea level"], numbers))
        mapped = c["mapped_acres"]
        if density >= USUAL_DENSITY and mapped and mapped > 1.2 * acres:
            on_map = waste / (mapped * ACRE * height)
            found.append(finding("info", f"On the {mapped:.0f} acres of the mapped outline, the waste would need only {on_map:.2f} tonnes in every "
                                 "cubic metre. The recorded area may be the figure to check.", numbers={"needed_density_on_map": round(on_map, 2)}))

    joined = dt.date.fromisoformat(c["joined"])
    near_joining = lambda day: abs((dt.date.fromisoformat(day) - joined).days) <= JOINING_DAYS
    big = [(day, t) for day, t in c["daily"] if t > MAX_DAY_T]
    opening, running = [e for e in big if near_joining(e[0])], [e for e in big if not near_joining(e[0])]
    if opening:
        total = sum(t for _, t in opening)
        found.append(finding("info", f"{tonnes(total)} was entered at once when the site joined the dashboard. This is an opening balance, "
                             "so there is no daily record of that work.", numbers={"opening_balance_t": round(total)}))
    if running:
        day, most = max(running, key=lambda e: e[1])
        seconds = 86400 / (most / TRUCK_T)
        found.append(finding("bad", f"{tonnes(most)} was logged on one day, {date_text(day)}. That is a {TRUCK_T}-tonne truck leaving every "
                             f"{seconds:.0f} seconds, day and night.", ["Weeks or months of work were entered on one day"],
                             {"day": day, "tonnes": round(most), "seconds_per_truck": round(seconds, 1)}))
    return pack("physics", found)
