"""Free Sentinel-2 satellite images for small sites, with no account and no API key.

They come from Microsoft Planetary Computer, which crops on the server, so a site costs
about 1 MB per date instead of a 100 MB download.

Everything is saved in data/cache/, so a second run needs no internet.
"""
import concurrent.futures as cf
import hashlib
import io
import json
import pathlib
import time
import warnings

import numpy as np
import requests
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import transform_geom

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache"
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
CROP = "https://planetarycomputer.microsoft.com/api/data/v1/item/bbox/"
BANDS = ["B02", "B03", "B04", "B08", "B11", "B12"]  # blue green red nir swir1 swir2
BAD_SCL = [0, 1, 3, 8, 9, 10, 11]  # no-data, saturated, shadow, cloud, cloud, cirrus, snow


def _retry(fn, tries=5):
    err = None
    for k in range(tries):
        try:
            r = fn()
            if r.ok:
                return r
            err = f"HTTP {r.status_code} {r.text[:120]}"
            if r.status_code in (400, 404):
                break
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(1.5 * 2 ** k)
    raise RuntimeError(err)


def search(collection, bbox, start, end, max_cloud=None):
    body = {"collections": [collection], "bbox": bbox, "limit": 500,
            "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z"}
    if max_cloud is not None:
        body["query"] = {"eo:cloud_cover": {"lt": max_cloud}}
    return _retry(lambda: requests.post(STAC, json=body, timeout=60)).json()["features"]


def _points(geom):
    """The outer corner points of every part of the outline."""
    parts = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return np.array([point for part in parts for point in part[0]])


class Grid:
    """10 m UTM grid around a site polygon, including a margin of neighbouring land."""

    def __init__(self, geom, margin=700):
        lon = _points(geom)[:, 0].mean()
        self.epsg = 32600 + int((lon + 180) // 6) + 1
        g = transform_geom("EPSG:4326", f"EPSG:{self.epsg}", geom)
        xy = _points(g)
        self.x0, self.y0 = (np.floor((xy.min(0) - margin) / 10) * 10).astype(int).tolist()
        self.x1, self.y1 = (np.ceil((xy.max(0) + margin) / 10) * 10).astype(int).tolist()
        self.w, self.h = (self.x1 - self.x0) // 10, (self.y1 - self.y0) // 10
        self.transform = from_origin(self.x0, self.y1, 10, 10)
        self.site = self._mask(g)
        box = {"type": "Polygon", "coordinates": [[(self.x0, self.y0), (self.x1, self.y0), (self.x1, self.y1),
                                                   (self.x0, self.y1), (self.x0, self.y0)]]}
        a = np.array(transform_geom(f"EPSG:{self.epsg}", "EPSG:4326", box)["coordinates"][0])
        self.bbox = [*a.min(0).tolist(), *a.max(0).tolist()]
        self.key = hashlib.sha1(json.dumps([geom, margin], sort_keys=True).encode()).hexdigest()[:10]

    def _mask(self, geom):
        return rasterize([(geom, 1)], (self.h, self.w), transform=self.transform, dtype="uint8").astype(bool)

    def coverage(self, footprint):
        """Share of the picture (0 to 1) that lies inside a scene's footprint."""
        return float(self._mask(transform_geom("EPSG:4326", f"EPSG:{self.epsg}", footprint)).mean())

    def crop(self, collection, item, assets, resampling):
        url = f"{CROP}{self.x0},{self.y0},{self.x1},{self.y1}/{self.w}x{self.h}.npy"
        q = [("collection", collection), ("item", item), ("coord_crs", f"epsg:{self.epsg}"),
             ("dst_crs", f"epsg:{self.epsg}"), ("asset_as_band", "true"), ("resampling", resampling)]
        q += [("assets", a) for a in assets]
        r = _retry(lambda: requests.get(url, params=q, timeout=90))
        a = np.load(io.BytesIO(r.content)).astype("float32")
        a[:-1, a[-1] == 0] = np.nan  # last band is the validity mask
        return a[:-1]


def rank_scenes(grid, found):
    """One scene per day, best first: those covering the whole picture, then the clearest.

    A site near a tile edge appears in two tiles on the same day. One may show only part of it.
    """
    best = {}
    for ft in found:
        p = ft["properties"]
        order = (-round(grid.coverage(ft["geometry"]), 2), p["eo:cloud_cover"], ft["id"])
        day = p["datetime"][:10]
        if day not in best or order < best[day][0]:
            best[day] = (order, ft)
    return [ft for _, ft in sorted(best.values(), key=lambda x: x[0])]


def to_reflectance(bands, baseline):
    """Raw numbers (6 bands, then the SCL scene class) to reflectance, with bad pixels as NaN."""
    # ESA added a fixed offset of 1000 from processing baseline 04.00 (Jan 2022) onwards
    offset = 1000 if float(baseline) >= 4 else 0
    bad = np.isin(bands[6], BAD_SCL) | (bands[0] == 0)
    return np.where(bad, np.nan, (bands[:6] - offset) / 10000)


def s2_season(grid, start, end, max_scenes=6, max_cloud=25):
    """Median clear-sky picture -> img[6,h,w] reflectance, n[h,w] clear looks, scenes[list]."""
    f = CACHE / f"s2_{grid.key}_{start}_{end}.npz"
    if f.exists():
        z = np.load(f, allow_pickle=False)
        return {"img": z["img"], "n": z["n"], "scenes": json.loads(str(z["scenes"]))}

    def load(ft):
        p = ft["properties"]
        try:
            img = to_reflectance(grid.crop("sentinel-2-l2a", ft["id"], BANDS + ["SCL"], "nearest"),
                                 p["s2:processing_baseline"])
        except (RuntimeError, KeyError, ValueError) as e:
            print("   skip", ft["id"], e)
            return None
        return img, {"id": ft["id"], "date": p["datetime"][:10], "cloud": round(p["eo:cloud_cover"], 1)}

    waiting, got = rank_scenes(grid, search("sentinel-2-l2a", grid.bbox, start, end, max_cloud)), []
    while waiting and len(got) < max_scenes:  # a broken scene is replaced by the next best
        need = max_scenes - len(got)
        batch, waiting = waiting[:need], waiting[need:]
        with cf.ThreadPoolExecutor(6) as ex:
            got += [r for r in ex.map(load, batch) if r is not None]
    if not got:
        raise RuntimeError(f"no usable scene from {start} to {end}")
    cube = np.stack([img for img, _ in got])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # a pixel with no clear look stays NaN
        img = np.nanmedian(cube, 0).astype("float32")
    n = np.isfinite(cube[:, 0]).sum(0).astype("uint8")
    scenes = sorted((s for _, s in got), key=lambda s: s["date"])
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, img=img, n=n, scenes=json.dumps(scenes))
    return {"img": img, "n": n, "scenes": scenes}


def s1_series(grid, start, end, every_days=24):
    """Radar backscatter (VV, VH in dB) from ONE repeat orbit, so dates are comparable."""
    f = CACHE / f"s1_{grid.key}_{start}_{end}_{every_days}.npz"
    if f.exists():
        z = np.load(f, allow_pickle=False)
        return {"vv": z["vv"], "vh": z["vh"], "scenes": json.loads(str(z["scenes"]))}
    orbits = {}
    for ft in search("sentinel-1-rtc", grid.bbox, start, end):
        p = ft["properties"]
        orbits.setdefault((p["sat:orbit_state"], p["sat:relative_orbit"]), []).append(ft)
    empty = {"vv": np.zeros((0, grid.h, grid.w), "float32"), "vh": np.zeros((0, grid.h, grid.w), "float32"), "scenes": []}
    if not orbits:
        return empty
    key = max(orbits, key=lambda k: len({x["properties"]["datetime"][:10] for x in orbits[k]}))
    picked, last = [], None
    for ft in sorted(orbits[key], key=lambda x: x["properties"]["datetime"]):
        t = np.datetime64(ft["properties"]["datetime"][:10])
        if last is None or (t - last).astype(int) >= every_days - 1:
            picked.append(ft)
            last = t

    def load(ft):
        try:
            a = grid.crop("sentinel-1-rtc", ft["id"], ["vv", "vh"], "bilinear")
        except Exception as e:
            print("   skip", ft["id"], e)
            return None
        a[~(a > 0)] = np.nan
        return 10 * np.log10(a), {"id": ft["id"], "date": ft["properties"]["datetime"][:10], "orbit": f"{key[0]}-{key[1]}"}

    with cf.ThreadPoolExecutor(6) as ex:
        got = [r for r in ex.map(load, picked) if r is not None]
    if not got:
        return empty
    a, scenes = np.stack([g[0] for g in got]), [g[1] for g in got]
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, vv=a[:, 0], vh=a[:, 1], scenes=json.dumps(scenes))
    return {"vv": a[:, 0], "vh": a[:, 1], "scenes": scenes}
