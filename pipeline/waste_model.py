"""The AI part: does this 10 m square look like the surface of an open dump?

It learns from 20 known Indian dumps and the land around them, using seasons from before most
clean-up work. Green land is left out on both sides, so the question is the hard one: open dump
or other bare ground (roofs, roads, soil)?

It is scored by leaving out one WHOLE SITE at a time. Testing on random pixels would look far
better and would be misleading. The model that skipped a site is saved, and only that model may
be used to judge that site.

Run:  python pipeline/waste_model.py    -> web/data/model_card.json and data/cache/models/<slug>.txt
"""
import json
import pathlib

import lightgbm as lgb
import numpy as np
from scipy.ndimage import binary_dilation, binary_erosion, uniform_filter
from sklearn.metrics import precision_score, recall_score, roc_auc_score

import sentinel
from fetch_all import SEASONS, sites

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODELS = ROOT / "data" / "cache" / "models"
TRAIN = SEASONS[1:4]  # 2019-20 to 2021-22, when the outlines really were open dump
CHECK = SEASONS[0]    # 2018-19, used only for an extra check after the model was chosen
GREEN = 0.3           # a plant index (NDVI) from here up is not bare ground
MIN_AUC, MIN_LEAD = 0.85, 0.05  # gate T3 in plan.md
MIN_PIXELS = 50       # fewer dump pixels than this is too few for a site's own score
WINDOWS = (11, 21)    # surroundings: 110 m and 210 m wide
NAMES = (["blue", "green", "red", "nir", "swir1", "swir2", "ndvi", "ndwi", "ndbi", "bsi", "bright", "swir_ratio",
          "rough_nir", "rough_swir", "mean_red", "mean_nir", "mean_swir", "mean_ndvi", "rough9_nir"]
         + [f"{n}_{w}" for w in WINDOWS for n in
            ("ndvi", "bsi", "bright", "swir_ratio", "ndbi", "rough_bright", "rough_swir", "bare_share")]
         + ["fine_rough_nir", "fine_rough_bright"])
PARAMS = {"objective": "binary", "learning_rate": 0.05, "num_leaves": 31, "min_data_in_leaf": 200,
          "feature_fraction": 0.7, "bagging_fraction": 0.7, "bagging_freq": 1, "lambda_l2": 5.0,
          "verbose": -1, "seed": 7, "deterministic": True, "force_row_wise": True}
TREES = 250


def _ratio(x, y):
    return (x - y) / (x + y + 1e-4)


def _mean(a, k):
    return uniform_filter(a, k, mode="nearest")


def _rough(a, k):
    return np.sqrt(np.clip(_mean(a * a, k) - _mean(a, k) ** 2, 0, None))


def features(img):
    """img[6,h,w] -> one row of numbers per pixel: its colour, its texture and its surroundings."""
    gaps = np.isnan(img)
    if gaps.any():  # a hidden pixel takes the usual value, so it does not disturb its neighbours
        img = np.where(gaps, np.nanmedian(img.reshape(len(img), -1), 1)[:, None, None], img)
    b, g, r, n, s1, s2 = img
    ndvi, ndbi, bright, swir = _ratio(n, r), _ratio(s1, n), (b + g + r) / 3, s1 / (s2 + 1e-4)
    bsi = ((s1 + r) - (n + b)) / (s1 + r + n + b + 1e-4)
    rough_n = _rough(n, 3)
    out = [b, g, r, n, s1, s2, ndvi, _ratio(g, n), ndbi, bsi, bright, swir,
           rough_n, _rough(s1, 3), _mean(r, 5), _mean(n, 5), _mean(s1, 5), _mean(ndvi, 5), _rough(n, 9)]
    for w in WINDOWS:
        out += [_mean(a, w) for a in (ndvi, bsi, bright, swir, ndbi)]
        out += [_rough(bright, w), _rough(s1, w), _mean((ndvi < GREEN).astype(float), w)]
    out += [_mean(rough_n, 11), _mean(_rough(bright, 3), 11)]
    return np.stack(out, -1).astype("float32")


def _bare(img):
    """Pixels with a clear view and no green cover."""
    return np.isfinite(img).all(0) & (_ratio(img[3], img[2]) < GREEN)


def label_masks(grid, img):
    """Pixels used as "open dump" and as "other land". Both are bare ground."""
    core = binary_erosion(grid.site, iterations=2)
    if core.sum() < 60:
        core = binary_erosion(grid.site, iterations=1)
    away = ~binary_dilation(grid.site, iterations=10)  # 100 m gap, because outlines are never exact
    return core & _bare(img), away & _bare(img)


def _pick(rows, *masks_and_limits, rng):
    """Random pixels from each mask -> X, y. The first mask is the dump."""
    X, y = [], []
    for label, (mask, limit) in zip((1, 0), masks_and_limits):
        i = np.flatnonzero(mask)
        i = rng.choice(i, min(limit, len(i)), replace=False)
        X.append(rows[i])
        y.append(np.full(len(i), label))
    return np.concatenate(X), np.concatenate(y)


def samples(feature, seasons, rng):
    grid, parts = sentinel.Grid(feature["geometry"]), []
    for _, start, end in seasons:
        img = sentinel.s2_season(grid, start, end)["img"]
        dump, other = label_masks(grid, img)
        parts.append(_pick(features(img).reshape(-1, len(NAMES)), (dump, 800), (other, 1600), rng=rng))
    return tuple(np.concatenate(p) for p in zip(*parts))


def fit(X, y):
    return lgb.train(PARAMS, lgb.Dataset(X, y, feature_name=NAMES), TREES)


def leave_one_out(data, fit=fit):
    """For each site, a model trained on all the OTHER sites."""
    models = {}
    for slug in data:
        others = [data[k] for k in data if k != slug]
        models[slug] = fit(np.concatenate([X for X, _ in others]), np.concatenate([y for _, y in others]))
    return models


def gate(auc, index_auc):
    return "passed" if auc >= MIN_AUC and round(auc - index_auc, 6) >= MIN_LEAD else "failed"


def pooled_auc(data, scores):
    return roc_auc_score(np.concatenate([y for _, y in data.values()]), np.concatenate([scores[k] for k in data]))


def model_card(data, scores, listed, notes=()):
    """The contract's model_card.json. `listed` names the sites that may appear on the website."""
    y, p = np.concatenate([y for _, y in data.values()]), np.concatenate([scores[k] for k in data])
    auc = pooled_auc(data, scores)
    index_auc = pooled_auc(data, {k: X[:, NAMES.index("bsi")] for k, (X, _) in data.items()})
    tidy = lambda v: round(float(v), 3)
    rows = []
    for slug in listed:
        truth, said = data[slug][1], scores[slug]
        enough = (truth == 1).sum() >= MIN_PIXELS
        rows.append({"slug": slug, "auc": tidy(roc_auc_score(truth, said)) if enough else None,
                     "recall": tidy((said[truth == 1] > 0.5).mean()) if enough else None,
                     "false_alarm": tidy((said[truth == 0] > 0.5).mean())})
    return {
        "schema_version": 1, "is_sample": False,
        "model": f"LightGBM, {TREES} trees, yearly dry-season Sentinel-2 images",
        "validation": "leave one whole site out", "sites": len(data), "pixels": len(y),
        "auc_unseen_sites": tidy(auc), "auc_bare_soil_index": tidy(index_auc),
        "precision": tidy(precision_score(y, p > 0.5)), "recall": tidy(recall_score(y, p > 0.5)),
        "gate": gate(auc, index_auc),
        "per_site": sorted(rows, key=lambda r: (r["auc"] is not None, r["auc"] or 0)),
        "known_limits": [
            "Bare construction land can look like dump surface",
            "It sees the surface only. It cannot tell a flat bare plot from a tall mound",
            "The examples come from OpenStreetMap outlines, not hand-checked pixels, so some labels are wrong",
            f"{len(data) - len(listed)} of the {len(data)} scored sites are used only for training and testing, so they are not listed",
            f"A site with fewer than {MIN_PIXELS} bare pixels inside its outline has no score of its own",
            *notes]}


def waste_map(model, img):
    """Chance of open dump surface for every pixel. Green land is 0 and hidden pixels are NaN."""
    p = model.predict(features(img).reshape(-1, len(NAMES))).reshape(img.shape[1:]).astype("float32")
    p[~_bare(img)] = 0  # the model never saw green land, so it may not judge it
    p[~np.isfinite(img).all(0)] = np.nan
    return p


def load(slug):
    """The model that was trained WITHOUT this site."""
    return lgb.Booster(model_str=(MODELS / f"{slug}.txt").read_text(encoding="utf-8"))


def main():
    rng, every = np.random.default_rng(7), {s["properties"]["slug"]: s for s in sites()}
    data = {slug: samples(s, TRAIN, rng) for slug, s in every.items()}
    models = leave_one_out(data)
    scores = {slug: models[slug].predict(X) for slug, (X, _) in data.items()}
    MODELS.mkdir(parents=True, exist_ok=True)
    for slug, model in models.items():
        (MODELS / f"{slug}.txt").write_text(model.model_to_string(), encoding="utf-8")

    # Two extra checks, after the model was chosen: another season, and land right beside the dump
    check, beside = {}, {}
    for slug, s in every.items():
        grid = sentinel.Grid(s["geometry"])
        img = sentinel.s2_season(grid, *CHECK[1:])["img"]
        rows, (dump, other) = features(img).reshape(-1, len(NAMES)), label_masks(grid, img)
        ring = binary_dilation(grid.site, iterations=10) & ~binary_dilation(grid.site, iterations=2) & _bare(img)
        check[slug] = _pick(rows, (dump, 800), (other, 1600), rng=rng)
        beside[slug] = _pick(rows, (dump, 800), (ring, 800), rng=rng)
    a, b = (pooled_auc(d, {k: models[k].predict(X) for k, (X, _) in d.items()}) for d in (check, beside))

    card = model_card(data, scores, [k for k, s in every.items() if s["properties"]["role"] == "audit"], [
        f"On {CHECK[0]}, a season not used to build it, AUC was {a:.2f}",
        f"It is weaker on land 20 to 100 m from the outline, where AUC was {b:.2f}"])
    out = ROOT / "web" / "data" / "model_card.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(card, indent=1))


if __name__ == "__main__":
    main()
