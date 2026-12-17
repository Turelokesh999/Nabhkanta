"""Make web/vendor/india-sat.jpg: a true-colour satellite picture under the India map.

Source: EOxCloudless 2024 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024),
CC BY-NC-SA 4.0, https://cloudless.eox.at . So the picture made here is CC BY-NC-SA 4.0 too: credit EOX, no
commercial use, and share changes under the same licence. The 2016 layer is CC BY, but it has a hazy patch over
north-west India that shows as a light rectangle on the map.
The tiles are downloaded once into data/cache/eox/ and then warped onto the same drawing as
web/vendor/india-map.js, so pins and state lines sit exactly on the picture. Land outside India is dimmed.

Run:  python pipeline/make_india_base.py      (needs the internet once, then works from the cache)
"""
import concurrent.futures as cf
import math
import pathlib
import re
import time

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance
from scipy.ndimage import map_coordinates

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache" / "eox" / "2024"
OUT = ROOT / "web" / "vendor" / "india-sat.jpg"
MAP_JS = ROOT / "web" / "vendor" / "india-map.js"
TILE = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/g/{z}/{y}/{x}.jpg"
CREDIT = "EOxCloudless 2024 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024), CC BY-NC-SA 4.0"
ZOOM = 7          # about 1.1 km for each tile pixel over India
SCALE = 9         # picture pixels for each unit of the map drawing
LON0, LAT0, K = 68.0, 37.6, math.cos(math.radians(22))   # the same numbers as make_india_map.py
WIDTH, HEIGHT = 29.5 * K * 10, 311.0


def to_drawing(lon, lat):
    return (lon - LON0) * K * 10, (LAT0 - lat) * 10


def to_lonlat(x, y):
    return LON0 + x / (K * 10), LAT0 - y / 10


def tile_pixel(lon, lat, z):
    """Web Mercator: longitude and latitude to the pixel of the whole world at zoom z (256 px tiles)."""
    n = 256 * 2 ** z
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def path_mask(d, scale, size):
    """An SVG path of straight lines (M, L, Z) to a filled True/False mask of size (height, width)."""
    im = Image.new("L", (size[1], size[0]), 0)
    draw = ImageDraw.Draw(im)
    for shape in re.findall(r"M([^MZ]+)Z", d):
        pts = [tuple(float(v) * scale for v in p.split(",")) for p in shape.split("L")]
        if len(pts) >= 3:
            draw.polygon(pts, fill=1)
    return np.asarray(im, bool)


def shade(rgb, inside):
    """India in full colour, a little brighter. Everything else dark and grey, so India stands out."""
    out = rgb.astype("float32")
    grey = out.mean(2, keepdims=True)
    dim = (grey * 0.6 + out * 0.4) * 0.38
    lit = np.clip(out * 1.06, 0, 255)
    return np.where(inside[..., None], lit, dim).round().astype("uint8")


def fetch(z, x, y, session):
    f = CACHE / str(z) / str(y) / f"{x}.jpg"
    if not f.exists():
        for attempt in range(4):
            r = session.get(TILE.format(z=z, x=x, y=y), timeout=60)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(r.content)
                break
            time.sleep(2 ** attempt)
        else:
            raise RuntimeError(f"tile {z}/{y}/{x} failed: HTTP {r.status_code}")
    return x, y, np.asarray(Image.open(f).convert("RGB"))


def mosaic():
    """All tiles over the map, stuck together, with the world pixel of their top-left corner."""
    x0, y0 = tile_pixel(LON0, LAT0, ZOOM)
    x1, y1 = tile_pixel(*to_lonlat(WIDTH, HEIGHT), ZOOM)
    tx = range(int(x0 // 256), int(x1 // 256) + 1)
    ty = range(int(y0 // 256), int(y1 // 256) + 1)
    big = np.zeros((len(ty) * 256, len(tx) * 256, 3), "uint8")
    with requests.Session() as s, cf.ThreadPoolExecutor(4) as ex:
        s.headers["User-Agent"] = "nabhkanta-map-builder/1.0"
        for x, y, img in ex.map(lambda t: fetch(ZOOM, t[0], t[1], s), [(x, y) for y in ty for x in tx]):
            big[(y - ty[0]) * 256:(y - ty[0] + 1) * 256, (x - tx[0]) * 256:(x - tx[0] + 1) * 256] = img
    return big, tx[0] * 256, ty[0] * 256


def main():
    big, left, top = mosaic()
    w, h = round(WIDTH * SCALE), round(HEIGHT * SCALE)
    cols, rows = np.meshgrid((np.arange(w) + 0.5) / SCALE, (np.arange(h) + 0.5) / SCALE)
    lon, lat = to_lonlat(cols, rows)
    n = 256 * 2 ** ZOOM
    s = np.sin(np.radians(lat))
    px = (lon + 180) / 360 * n - left - 0.5
    py = (0.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)) * n - top - 0.5
    rgb = np.stack([map_coordinates(big[..., c], [py, px], order=1, mode="nearest") for c in range(3)], -1)
    outline = re.search(r'outline: "([^"]+)"', MAP_JS.read_text(encoding="utf-8")).group(1)
    pic = Image.fromarray(shade(rgb, path_mask(outline, SCALE, (h, w))))
    pic = ImageEnhance.Color(pic).enhance(1.1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pic.save(OUT, quality=80, optimize=True, progressive=True)
    print(OUT, pic.size, OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
