"""Make web/vendor/india-map.js from DataMeet's India outline and state lines (CC BY 4.0).

Download india-composite.geojson and website/docs/data/geojson/states.geojson from
https://github.com/datameet/maps into one folder, then run:  python pipeline/make_india_map.py <folder>
"""
import json, math, sys
S = sys.argv[1]; LON0, LAT0, K = 68.0, 37.6, math.cos(math.radians(22))
def xy(p): return ((p[0] - LON0) * K * 10, (LAT0 - p[1]) * 10)   # 10 units per degree
def dp(pts, tol):
    if len(pts) < 3: return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1e-9
    i, d = max(((i, abs(dy * (p[0] - x1) - dx * (p[1] - y1)) / L) for i, p in enumerate(pts[1:-1], 1)), key=lambda t: t[1])
    return dp(pts[:i + 1], tol)[:-1] + dp(pts[i:], tol) if d > tol else [pts[0], pts[-1]]
def area(r): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))) / 2
def path(geom, tol, min_area):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    out = []
    for poly in polys:
        r = [xy(p) for p in poly[0]]
        if area(r) < min_area: continue
        h = len(r) // 2
        r = dp(r[:h + 1], tol)[:-1] + dp(r[h:], tol)  # a closed ring has no straight line from start to end
        if len(r) >= 4: out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in r[:-1]) + "Z")
    return "".join(out)
india = json.load(open(f"{S}/india.geojson", encoding="utf8"))
states = json.load(open(f"{S}/states.geojson", encoding="utf8"))
outline = "".join(path(f["geometry"], 0.25, 0.4) for f in india["features"])
lines = "".join(path(f["geometry"], 0.3, 2) for f in states["features"])
xs = [xy((68, 37.6)), xy((97.5, 6.5))]
js = f"""// India for the map, drawn without any internet. P4 owns this file.
// Outline: DataMeet India community, india-composite.geojson. Faint state lines: DataMeet states.geojson (before 2019).
// Both CC BY 4.0, https://github.com/datameet/maps . Simplified for the screen; not for measuring.
window.NK = window.NK || {{}};
NK.INDIA = {{
  width: {xs[1][0]:.0f}, height: {xs[1][1]:.0f},
  // From longitude and latitude to the drawing: the same sum as the paths below
  place: (lon, lat) => [(lon - {LON0}) * {K:.6f} * 10, ({LAT0} - lat) * 10],
  outline: "{outline}",
  states: "{lines}",
}};
"""
open("web/vendor/india-map.js", "w", encoding="utf8", newline="\n").write(js)
print(len(js), xs)
