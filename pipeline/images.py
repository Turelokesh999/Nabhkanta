"""Make the yearly satellite pictures for the website: one JPG per site and season.

Every season of a site has the same crop and the same colours, so a change you see is a change on
the ground. The picture is turned to straight north-up, so the outline can be drawn on top exactly.

Run:  python pipeline/images.py     -> web/data/images/ and data/processed/images.json
"""
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_geom
from scipy.ndimage import distance_transform_edt

import sentinel
from fetch_all import SEASONS, sites

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "data" / "images"
INDEX = ROOT / "data" / "processed" / "images.json"
ZOOM = 3  # 3 picture pixels for each 10 m satellite pixel. More would only look sharper than it is
QUALITY = 88  # JPG quality: lower turns the fine detail of 10 m pixels into blocks


def corners(grid):
    """[west, south, east, north] of the picture: the largest straight box inside the download."""
    inner = transform_geom(f"EPSG:{grid.epsg}", "EPSG:4326", {"type": "MultiPoint", "coordinates": [
        (grid.x0, grid.y0), (grid.x0, grid.y1), (grid.x1, grid.y0), (grid.x1, grid.y1)]})["coordinates"]
    lon, lat = sorted(p[0] for p in inner), sorted(p[1] for p in inner)
    return [round(v, 6) for v in (lon[1], lat[1], lon[2], lat[2])]


def colour_range(years):
    """Darkest and brightest value of blue, green and red over ALL years of one site."""
    pixels = np.concatenate([img[:3].reshape(3, -1) for img in years], axis=1)
    return np.nanpercentile(pixels, 1, axis=1), np.nanpercentile(pixels, 99, axis=1)


def picture(grid, img, low, high):
    """Satellite values to an [h, w, red-green-blue] picture."""
    hidden = np.isnan(img[:3]).any(0)
    bands = img[:3]
    if hidden.any():  # a few pixels, mostly very bright roofs: show the nearest clear one
        nearest = distance_transform_edt(hidden, return_distances=False, return_indices=True)
        bands = bands[:, nearest[0], nearest[1]]
    west, south, east, north = corners(grid)
    width = round((east - west) * 111_320 * math.cos(math.radians((south + north) / 2)) / 10 * ZOOM)
    height = round((north - south) * 110_950 / 10 * ZOOM)
    out = np.zeros((3, height, width), "float32")
    reproject(bands.astype("float32"), out, src_transform=grid.transform, src_crs=f"EPSG:{grid.epsg}",
              dst_transform=from_bounds(west, south, east, north, width, height), dst_crs="EPSG:4326", resampling=Resampling.lanczos)
    scaled = np.clip((out - np.reshape(low, (3, 1, 1))) / np.reshape(high - low, (3, 1, 1)), 0, 1) ** 0.8
    return np.round(scaled[::-1].transpose(1, 2, 0) * 255).astype("uint8")


def finish(rgb):
    """The same light finish for every picture: crisper edges, a little more colour.

    Lanczos and unsharp masking only undo the softness of enlarging 10 m pixels. They add no detail.
    """
    im = Image.fromarray(rgb).filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=1))
    return np.asarray(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.05))


def main():
    index = {}
    for site in sites():
        if site["properties"]["role"] != "audit":
            continue  # reference sites never appear on the website
        slug, grid = site["properties"]["slug"], sentinel.Grid(site["geometry"])
        years = [(name, sentinel.s2_season(grid, start, end)) for name, start, end in SEASONS]
        low, high = colour_range([y["img"] for _, y in years])
        (OUT / slug).mkdir(parents=True, exist_ok=True)
        for name, year in years:
            Image.fromarray(finish(picture(grid, year["img"], low, high))).save(OUT / slug / f"{name}.jpg", quality=QUALITY, optimize=True)
        index[slug] = {"bounds": corners(grid),
                       "seasons": [{"season": name, "dates": [s["date"] for s in year["scenes"]]} for name, year in years]}
        print(slug, Image.open(OUT / slug / f"{SEASONS[0][0]}.jpg").size)
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
