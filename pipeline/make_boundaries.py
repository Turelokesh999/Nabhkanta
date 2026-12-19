"""Build data/sites/boundaries.geojson from OpenStreetMap polygons matched to DRAP site ids.

Extra boundaries drawn by hand go in data/sites/manual_boundaries.geojson (same properties)
and are merged automatically; a hand-drawn one replaces the OpenStreetMap one.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OSM = {  # drap_id: (osm way ids, slug, label)
    1: (["w76727509"], "ghazipur", "Ghazipur, Delhi"),
    3: (["w29199633"], "kodungaiyur", "Kodungaiyur, Chennai"),
    11: (["w1418303886"], "patna-ramachak", "Ramachak Bairiya, Patna"),
    13: (["w364607640"], "ranchi-jhiri", "Jhiri, Ranchi"),
    14: (["w409736544"], "kottayam-vadavathoor", "Vadavathoor, Kottayam"),
    16: (["w414943488"], "bhalswa", "Bhalswa, Delhi"),
    25: (["w442154694"], "jind", "Hansi Road, Jind"),
    27: (["w135169264"], "mandur", "Mandur, Bengaluru"),
    28: (["w285786403"], "mavallipura", "Mavallipura, Bengaluru"),
    32: (["w1088522984", "w1088522983"], "ludhiana-jamalpur", "Jamalpur, Ludhiana"),
    34: (["w34263673"], "bandhwari", "Bandhwari, Gurugram"),
    39: (["w479665070"], "mysuru", "Vidyaranyapuram, Mysuru"),
    66: (["w124149282"], "hubballi", "HDMC dumpsite, Hubballi"),
}
REFERENCE = {  # large dumps outside the 81-site list: used to train and test the AI model only
    "okhla": ("w608169272", "Okhla, Delhi"),
    "mulund": ("w151861273", "Mulund, Mumbai"),
    "deonar": ("w289511744", "Deonar, Mumbai"),
    "perungudi": ("w84106307", "Perungudi, Chennai"),
    "dhapa": ("w325363390", "Dhapa, Kolkata"),
    "pirana": ("w321136517", "Pirana, Ahmedabad"),
    "brahmapuram": ("w1262085027", "Brahmapuram, Kochi"),
}


def main():
    raw = json.loads((ROOT / "data/raw/osm/osm_landfill_india_2026-12-17.json").read_text(encoding="utf-8"))
    el = {e["type"][0] + str(e["id"]): e for e in raw["elements"]}

    def ring(w):
        c = [[round(p["lon"], 7), round(p["lat"], 7)] for p in el[w]["geometry"]]
        return c if c[0] == c[-1] else c + [c[0]]

    feats = []
    for i, (ways, slug, label) in OSM.items():
        g = {"type": "Polygon", "coordinates": [ring(ways[0])]} if len(ways) == 1 else \
            {"type": "MultiPolygon", "coordinates": [[ring(w)] for w in ways]}
        feats.append({"type": "Feature", "geometry": g, "properties": {
            "drap_id": i, "slug": slug, "label": label, "role": "audit",
            "boundary_source": "OpenStreetMap " + ", ".join("way/" + w[1:] for w in ways), "drawn_by": "osm"}})
    for slug, (w, label) in REFERENCE.items():
        feats.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring(w)]}, "properties": {
            "drap_id": None, "slug": slug, "label": label, "role": "reference",
            "boundary_source": "OpenStreetMap way/" + w[1:], "drawn_by": "osm"}})
    manual = ROOT / "data/sites/manual_boundaries.geojson"
    if manual.exists():
        extra = json.loads(manual.read_text(encoding="utf-8"))["features"]
        ids = {f["properties"]["drap_id"] for f in extra}
        feats = [f for f in feats if f["properties"]["drap_id"] not in ids or f["properties"]["role"] == "reference"] + extra
    out = ROOT / "data/sites/boundaries.geojson"
    out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False), encoding="utf-8")
    print("wrote", out.name, len(feats), "sites")


if __name__ == "__main__":
    main()
