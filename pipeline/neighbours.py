"""Who lives next to the dump: estimated people within 500 m, 1 km and 2 km of the outline's edge.

Source: WorldPop 2020, constrained, 100 m (CC BY 4.0, doi:10.5258/SOTON/WP00684). It is a model that spreads
census counts over mapped buildings, so every number is an estimate, rounded to the nearest 100. People
inside the outline are left out: the model sometimes places people on the dump itself.
2 km follows Elliott et al., BMJ 2001 (doi:10.1136/bmj.323.7309.363), who used it around 9,565 landfills.

Download once (about 490 MB, no account) into data/cache/worldpop/:
  https://worldpop-public-data.soton.ac.uk/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/IND/ind_ppp_2020_UNadj_constrained.tif

Run:  python pipeline/neighbours.py     -> data/processed/neighbours.json
"""
import json

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from scipy import ndimage

import claims

POP = claims.ROOT / "data" / "cache" / "worldpop" / "ind_ppp_2020_UNadj_constrained.tif"
OUT = claims.ROOT / "data" / "processed" / "neighbours.json"
BANDS = (500, 1000, 2000)
SOURCE = "WorldPop 2020, constrained, 100 m"
SOURCE_URL = "https://hub.worldpop.org/geodata/summary?id=49804"


def count(people, transform, outline, lat):
    """Estimated people outside `outline` and within each of BANDS metres of its edge, rounded to 100.
    `people` is a grid in degrees (WorldPop), so a pixel's size in metres depends on the latitude."""
    people = np.where(np.isfinite(people) & (people > 0), people, 0)
    inside = rasterize([outline], out_shape=people.shape, transform=transform).astype(bool)
    metres = (abs(transform.e) * 110540, transform.a * 111320 * np.cos(np.radians(lat)))
    dist = ndimage.distance_transform_edt(~inside, sampling=metres)
    return [{"within_m": b, "people": int(round(float(people[~inside & (dist <= b)].sum()), -2))} for b in BANDS]


def main():
    found = {}
    with rasterio.open(POP) as ds:
        for c in claims.load_claims():
            if not c["outline"]:
                continue
            pad = 0.035  # about 3.5 km around the point: more than 2 km beyond any outline we have
            win = from_bounds(c["lon"] - pad, c["lat"] - pad, c["lon"] + pad, c["lat"] + pad, ds.transform).round_offsets().round_lengths()
            found[c["slug"]] = count(ds.read(1, window=win), ds.window_transform(win), c["outline"], c["lat"])
    OUT.write_text(json.dumps({"source": SOURCE, "year": 2020, "sites": found}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(found)} sites -> {OUT.relative_to(claims.ROOT)}")


if __name__ == "__main__":
    main()
