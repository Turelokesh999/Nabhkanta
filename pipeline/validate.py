"""Check a data folder against contracts.md. Prints every problem and exits with 1 if there is any.

Run:  python pipeline/validate.py web/data      (or mocks)
"""
import datetime as dt
import json
import pathlib
import re
import sys

from verdict import decide

RESULTS = ("consistent", "inconsistent", "cannot_tell", "not_run")
CHECK_IDS = ("records", "physics", "land", "activity", "height")
NEVER = re.compile(r"\b(fraud\w*|fake\w*|scam\w*|lie|lies|lying|false)\b", re.I)


# ---- small tests for one value ----

def text(v):
    return isinstance(v, str) and bool(v.strip())


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def amount(v):
    return number(v) and v >= 0


def size(v):  # 0 would mean "unknown", which must be null
    return number(v) and v > 0


def whole(v):
    return isinstance(v, int) and not isinstance(v, bool)


def flag(v):
    return isinstance(v, bool)


def date(v):
    try:
        return bool(re.fullmatch(r"\d{4}-\d\d-\d\d", v)) and bool(dt.date.fromisoformat(v))
    except (TypeError, ValueError):
        return False


def moment(v):
    return isinstance(v, str) and bool(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", v))


def slug(v):
    return isinstance(v, str) and bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", v))


def season(v):
    return isinstance(v, str) and bool(re.fullmatch(r"\d{4}-\d\d", v)) and (int(v[:4]) + 1) % 100 == int(v[5:])


def empty(v):
    return v is None


def anything(v):
    return True


def maybe(test):
    return lambda v: v is None or test(v)


def one_of(*allowed):
    return lambda v: isinstance(v, str) and v in allowed


def list_of(test):
    return lambda v: isinstance(v, list) and all(test(x) for x in v)


def share(v):
    return number(v) and 0 <= v <= 1


def point(p):
    return isinstance(p, list) and len(p) == 2 and all(map(number, p)) and 68 < p[0] < 98 and 6 < p[1] < 38


def shape(g):
    if not isinstance(g, dict) or g.get("type") not in ("Polygon", "MultiPolygon"):
        return False
    parts = [g.get("coordinates")] if g["type"] == "Polygon" else g.get("coordinates")
    return list_of(list_of(lambda ring: list_of(point)(ring) and len(ring) >= 4 and ring[0] == ring[-1]))(parts) and all(parts)


def bounds(b):
    return isinstance(b, list) and len(b) == 4 and point(b[:2]) and point(b[2:]) and b[0] < b[2] and b[1] < b[3]


def near(v):
    """People near the dump: three bands at 500, 1000 and 2000 m, rounded to 100, never fewer in a wider band."""
    if not (isinstance(v, dict) and set(v) == {"source", "year", "bands"} and text(v["source"]) and whole(v["year"])):
        return False
    b = v["bands"]
    return (isinstance(b, list) and [x.get("within_m") for x in b if isinstance(x, dict)] == [500, 1000, 2000]
            and all(set(x) == {"within_m", "people"} and whole(x["people"]) and x["people"] >= 0 and x["people"] % 100 == 0 for x in b)
            and b[0]["people"] <= b[1]["people"] <= b[2]["people"])


# ---- the fields of each file ----

COMMON = {
    "drap_id": whole, "slug": slug, "label": text, "city": text, "state": text,
    "lat": lambda v: number(v) and 6 < v < 38, "lon": lambda v: number(v) and 68 < v < 98, "precision": one_of("site", "area", "city"),
    "status": maybe(text), "legacy_t": maybe(size), "remediated_t": maybe(amount), "area_acres": maybe(size),
    "reclaimed_acres": maybe(amount), "height_m": maybe(size), "verdict": one_of(*RESULTS[:3]), "reason": text,
    "decided_by": list_of(one_of(*CHECK_IDS))}
HEAD = {"schema_version": lambda v: v == 1, "is_sample": flag}
LIST_ENTRY = {**COMMON, "has_satellite": flag, "checks": anything}
SITE = {**HEAD, "snapshot_date": date, **COMMON, "site_name": maybe(text), "address": maybe(text), "last_update": maybe(date),
        "start_year": maybe(lambda v: whole(v) and 1900 < v < 2100), "logged_out_t": maybe(amount), "fresh_in_t": maybe(amount),
        "checks": anything, "outline": maybe(shape), "outline_source": maybe(text), "image_bounds": maybe(bounds),
        "years": anything, "height_passes": anything, "story": empty, "neighbours": maybe(near), "disposal": anything,
        "sources": anything}
DISPOSAL = {"cleared_t": size, "soil_stones_pct_low": size, "soil_stones_pct_high": size, "soil_stones_t_low": amount,
            "soil_stones_t_high": amount, "share_source": anything, "places": anything}
PLACE = {"id": slug, "name": text, "kind": one_of("declared", "inspection"), "record": text, "record_source": anything,
         "points": anything, "image_bounds": bounds, "before": anything, "after": anything,
         "result": one_of("consistent", "cannot_tell"), "text": text, "numbers": anything, "could_be": list_of(text)}
PLACE_POINT = {"lat": lambda v: number(v) and 6 < v < 38, "lon": lambda v: number(v) and 68 < v < 98, "acres": size}
PLACE_SEASON = {"season": season, "dates": list_of(date), "image": text}
PLACE_NUMBERS = {"ndvi_change": number, "bare_change": number, "fields_beaten_pct": lambda v: whole(v) and 0 <= v <= 100,
                 "fields_compared": whole}
SUMMARY = {**HEAD, "snapshot_date": date, "generated_at": moment, "totals": anything, "gates": anything, "sites": anything}
CHECK = {"id": one_of(*CHECK_IDS), "code": text, "name": text, "question": text, "result": one_of(*RESULTS), "headline": text, "findings": anything}
FINDING = {"level": one_of("bad", "warn", "ok", "info"), "text": text, "could_be": list_of(text),
           "numbers": lambda v: isinstance(v, dict), "source": text, "source_url": maybe(text)}
YEAR = {"season": season, "image": text, "dates": list_of(date), "waste_acres": maybe(amount),
        "waste_acres_low": maybe(amount), "waste_acres_high": maybe(amount)}
PASS = {"date": date, "points_on_site": whole, "change_m": number, "noise_m": amount, "weak": flag, "profile": anything}
PROFILE = {"distance_m": amount, "old_m": maybe(number), "new_m": maybe(number), "on_site": flag}
SOURCE = {"title": text, "url": maybe(text), "accessed": maybe(date)}
CARD = {**HEAD, "model": text, "validation": text, "sites": maybe(whole), "pixels": maybe(whole), "auc_unseen_sites": maybe(share),
        "auc_bare_soil_index": maybe(share), "precision": maybe(share), "recall": maybe(share),
        "gate": one_of("pending", "passed", "failed"), "per_site": anything, "known_limits": list_of(text)}
CARD_SITE = {"slug": slug, "auc": maybe(share), "recall": maybe(share), "false_alarm": maybe(share)}


def _refuse(value):
    raise ValueError(f"{value} is not allowed")


class Report:
    """Collects the problems of one data folder."""

    def __init__(self, folder):
        self.folder, self.problems = pathlib.Path(folder), []

    def say(self, where, problem):
        self.problems.append(f"{where}: {problem}")

    def read(self, name):
        try:
            return json.loads((self.folder / name).read_text(encoding="utf-8"), parse_constant=_refuse)
        except (OSError, ValueError) as e:
            self.say(name, f"cannot be read ({e})")

    def fields(self, where, data, expected):
        """True if the object has exactly these fields, each with an allowed value."""
        if not isinstance(data, dict):
            self.say(where, "is not an object")
            return False
        before = len(self.problems)
        for name in expected.keys() - data.keys():
            self.say(where, f"{name} is missing")
        for name in data.keys() - expected.keys():
            self.say(where, f"{name} is not in the contract")
        for name in expected.keys() & data.keys():
            if not expected[name](data[name]):
                self.say(where, f"{name} has a wrong value: {str(data[name])[:80]}")
        return len(self.problems) == before

    def rows(self, where, data, expected):
        """The same for a list of objects."""
        if not isinstance(data, list):
            self.say(where, "is not a list")
            return False
        return all([self.fields(f"{where}[{i}]", row, expected) for i, row in enumerate(data)])

    def words(self, where, sentence):
        hit = NEVER.search(sentence)
        if hit:
            self.say(where, f'uses the word "{hit[0]}"')

    # ---- each file ----

    def summary(self, data):
        where = "sites.json"
        if not self.fields(where, data, SUMMARY) or not self.rows(f"{where} sites", data["sites"], LIST_ENTRY):
            return []
        sites = data["sites"]
        for name in ("slug", "drap_id"):
            values = [s[name] for s in sites]
            for v in {v for v in values if values.count(v) > 1}:
                self.say(where, f"{name} {v} is used twice")
        counts = {"sites": len(sites), **{v: sum(s["verdict"] == v for s in sites) for v in RESULTS[:3]}}
        if data["totals"] != counts:
            self.say(where, f"totals are {data['totals']}, but the list gives {counts}")
        if not isinstance(data["gates"], dict) or set(data["gates"]) != set(CHECK_IDS[2:]) \
                or not all(map(one_of("pending", "passed", "failed"), data["gates"].values())):
            self.say(where, "gates must hold land, activity and height, each pending, passed or failed")
        for s in sites:
            here, results = f"{where} {s['slug']}", s["checks"]
            self.words(here, s["reason"])
            if not isinstance(results, dict) or tuple(results) != CHECK_IDS or not all(map(one_of(*RESULTS), results.values())):
                self.say(here, "checks must hold a result for all five checks, in order")
                continue
            verdict, _, by = decide(results)
            if s["verdict"] != verdict:
                self.say(here, f"verdict is {s['verdict']}, but the rule gives {verdict}")
            if s["decided_by"] != by:
                self.say(here, f"decided_by is {s['decided_by']}, but the rule gives {by}")
        return sites

    def check(self, where, c):
        if not self.fields(where, c, CHECK) or not self.rows(f"{where} findings", c["findings"], FINDING):
            return
        found = c["findings"]
        if not found:
            return self.say(where, "findings is empty")
        for f in found:
            for sentence in (f["text"], *f["could_be"]):
                self.words(where, sentence)
            if f["level"] in ("bad", "warn") and not f["could_be"]:
                self.say(where, f"could_be is empty for: {f['text'][:60]}")
        if c["headline"] != found[0]["text"] or found[0]["level"] != min((f["level"] for f in found), key=("bad", "warn", "ok", "info").index):
            self.say(where, "headline is not the most serious finding, listed first")
        levels = {f["level"] for f in found}
        if c["result"] == "not_run":
            if len(found) != 1 or levels != {"info"}:
                self.say(where, "a check that was not run needs one info finding")
        elif c["id"] in ("records", "physics"):
            rule = "inconsistent" if "bad" in levels else "cannot_tell" if "warn" in levels or "ok" not in levels else "consistent"
            if c["result"] != rule:
                self.say(where, f"result is {c['result']}, but the findings give {rule}")

    def site(self, entry, snapshot_date):
        where = f"sites/{entry['slug']}.json"
        s = self.read(where)
        if s is None or not self.fields(where, s, SITE):
            return
        for name in (*COMMON, "snapshot_date"):
            if s[name] != (snapshot_date if name == "snapshot_date" else entry[name]):
                self.say(where, f"{name} differs from sites.json")
        if not isinstance(s["checks"], list) or [c.get("id") for c in s["checks"] if isinstance(c, dict)] != list(CHECK_IDS):
            self.say(where, "checks must be the five checks, in order")
        else:
            for c in s["checks"]:
                self.check(f"{where} {c['id']}", c)
            if {c["id"]: c.get("result") for c in s["checks"]} != entry["checks"]:
                self.say(where, "checks differ from sites.json")
        if (s["outline"] is None) != (s["outline_source"] is None):
            self.say(where, "outline and outline_source must be given together")
        if s["neighbours"] is not None and s["outline"] is None:
            self.say(where, "neighbours needs an outline: without one we do not know where the dump is")
        if s["neighbours"] is not None and not any("WorldPop" in str(x.get("title")) for x in s["sources"] if isinstance(x, dict)):
            self.say(where, "neighbours needs WorldPop in sources")
        if self.rows(f"{where} sources", s["sources"], SOURCE) and not s["sources"]:
            self.say(where, "sources is empty")
        self.years(where, s, entry["has_satellite"])
        self.passes(where, s["height_passes"])
        self.disposal(where, s)

    def disposal(self, where, s):
        d = s["disposal"]
        if d is None:
            if s["remediated_t"]:
                self.say(where, "disposal is missing although tonnes are recorded as cleared")
            return
        if not self.fields(f"{where} disposal", d, DISPOSAL):
            return
        if d["cleared_t"] != round(s["remediated_t"] or 0):
            self.say(where, "disposal cleared_t must be remediated_t")
        low, high = d["soil_stones_pct_low"], d["soil_stones_pct_high"]
        if not (0 < low <= high <= 100):
            self.say(where, "disposal shares must be 0 < low <= high <= 100")
        for t, pct in (("soil_stones_t_low", low), ("soil_stones_t_high", high)):
            if d[t] % 100 or d[t] != round(d["cleared_t"] * pct / 100, -2):
                self.say(where, f"disposal {t} must be cleared_t x {pct}%, rounded to 100")
        titles = {x.get("title") for x in s["sources"] if isinstance(x, dict)}
        needed = [d["share_source"]]
        if isinstance(d["places"], list):
            needed += [p.get("record_source") for p in d["places"] if isinstance(p, dict)]
        for src in needed:
            if not (isinstance(src, dict) and self.fields(f"{where} disposal source", src, SOURCE)) or src["title"] not in titles:
                self.say(where, "every disposal source must be in sources")
        if not self.rows(f"{where} disposal places", d["places"], PLACE):
            return
        for p in d["places"]:
            w = f"{where} disposal {p['id']}"
            if not self.rows(f"{w} points", p["points"], PLACE_POINT) or not p["points"]:
                self.say(w, "points must be a non-empty list of lat, lon, acres")
            self.fields(f"{w} numbers", p["numbers"], PLACE_NUMBERS)
            for k in ("before", "after"):
                if self.fields(f"{w} {k}", p[k], PLACE_SEASON):
                    if p[k]["image"] != f"disposal/{s['slug']}/{p['id']}/{k}.jpg" or not (self.folder / p[k]["image"]).is_file():
                        self.say(w, f"image {p[k]['image']} does not exist or has a wrong name")
            if isinstance(p["before"], dict) and isinstance(p["after"], dict) and not str(p["before"].get("season")) < str(p["after"].get("season")):
                self.say(w, "before must come before after")
            if p["result"] == "consistent" and isinstance(p["numbers"], dict) and not p["numbers"].get("fields_beaten_pct", 0) >= 95:
                self.say(w, "consistent needs the place to beat at least 95% of nearby fields")

    def years(self, where, s, has_satellite):
        if not self.rows(f"{where} years", s["years"], YEAR):
            return
        seasons = [y["season"] for y in s["years"]]
        if seasons != sorted(set(seasons)):
            self.say(where, "years are not in time order")
        if has_satellite != bool(seasons):
            self.say(where, "has_satellite does not match the years")
        if (s["image_bounds"] is None) == bool(seasons):
            self.say(where, "image_bounds must be given exactly when there are images")
        for y in s["years"]:
            if y["image"] != f"images/{s['slug']}/{y['season']}.jpg" or not (self.folder / y["image"]).is_file():
                self.say(where, f"image {y['image']} does not exist or has a wrong name")
            acres = [y["waste_acres_low"], y["waste_acres"], y["waste_acres_high"]]
            if acres.count(None) not in (0, 3) or (None not in acres and acres != sorted(acres)):
                self.say(where, f"waste_acres of {y['season']} must be low, middle, high, or all null")

    def passes(self, where, passes):
        if not self.rows(f"{where} height_passes", passes, PASS):
            return
        for p in passes:
            self.rows(f"{where} {p['date']} profile", p["profile"], PROFILE)
            if p["weak"] != (p["points_on_site"] < 10):
                self.say(where, f"weak must be true below 10 points ({p['date']})")

    def card(self, data):
        where = "model_card.json"
        if not self.fields(where, data, CARD) or not self.rows(f"{where} per_site", data["per_site"], CARD_SITE):
            return
        auc, index = data["auc_unseen_sites"], data["auc_bare_soil_index"]
        if data["gate"] != "pending":
            passed = None not in (auc, index) and auc >= 0.85 and round(auc - index, 6) >= 0.05
            if (data["gate"] == "passed") != passed:
                self.say(where, f"gate is {data['gate']}, but the scores are {auc} and {index}")


def validate(folder, real=False):
    """A list of problems, empty if the folder follows the contract. `real` also refuses sample data."""
    report = Report(folder)
    data, card = report.read("sites.json"), report.read("model_card.json")
    sites = report.summary(data) if data is not None else []
    for entry in sites:
        report.site(entry, data["snapshot_date"])
    if sites:
        for path in sorted((report.folder / "sites").glob("*.json")):
            if path.stem not in {s["slug"] for s in sites}:
                report.say(f"sites/{path.name}", "is not in sites.json")
    if card is not None:
        report.card(card)
    if real:
        for name in ["sites.json", "model_card.json", *(f"sites/{s['slug']}.json" for s in sites)]:
            if (report.folder / name).is_file() and '"is_sample": true' in (report.folder / name).read_text(encoding="utf-8"):
                report.say(name, "is_sample is true, but this is the real data folder")
    return report.problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python pipeline/validate.py <folder>")
    folder = pathlib.Path(sys.argv[1])
    found = validate(folder, real=folder.resolve() == pathlib.Path(__file__).resolve().parents[1] / "web" / "data")
    print(*found, sep="\n")
    print(f"{folder}: {len(found)} problems")
    sys.exit(bool(found))
