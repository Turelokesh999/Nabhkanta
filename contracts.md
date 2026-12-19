# Data contracts

The exact shape of every file that passes from one part to another. The pipeline writes these files, the website reads them, and `mocks/` holds samples in the same shape. If code and this file disagree, this file is right.

**To change it:** stop, open a small PR that changes only this file and `mocks/`, and say why.

## 1. Rules for all files
- JSON is UTF-8. Field names are `snake_case`. Every field below is always present: use `null` for unknown, never leave it out, and never use `0` for "unknown".
- Units are in the field name: `_t` tonnes, `_acres`, `_m` metres. Dates are `YYYY-MM-DD`.
- Positions are WGS84. JSON fields are `lat` and `lon`. GeoJSON uses `[lon, lat]`.
- `is_sample` is `true` in mocks. The website then shows a "Sample data" banner. `web/data/` must never be committed with `is_sample: true`.
- A season is named `2018-19` (Nov to Feb). The latest one, `2026-27`, covers mid-October to December only.

**Fixed values**

| Field | Allowed values |
|---|---|
| `verdict` | `consistent`, `inconsistent`, `cannot_tell` |
| `result` of a check | `consistent`, `inconsistent`, `cannot_tell`, `not_run` |
| Check `id`, always in this order | `records`, `physics`, `land`, `activity`, `height` (T1 to T5) |
| Finding `level` | `bad` disagrees with the claim, `warn` worth asking about, `ok` supports it, `info` |
| `precision` | `site`, `area`, `city` |
| `gates` | `pending`, `passed`, `failed` |

**From findings to a result (T1 and T2):** any `bad` gives `inconsistent`. Otherwise any `warn`, or no `ok` at all, gives `cannot_tell`. Otherwise `consistent`. T3, T4 and T5 use their own rules in `plan.md`, section 9.

## 2. Files the website reads

```
web/data/
  sites.json                        all 81 sites, small
  sites/<slug>.json                 one site, everything
  images/<slug>/<season>.jpg        same size and crop for every season of a site
  model_card.json                   how good the AI model is
```

### `sites.json`
```json
{
  "schema_version": 1, "is_sample": false,
  "snapshot_date": "2026-12-17", "generated_at": "2026-12-18T09:00:00Z",
  "totals": {"sites": 81, "consistent": 0, "inconsistent": 0, "cannot_tell": 81},
  "gates": {"land": "pending", "activity": "pending", "height": "pending"},
  "sites": []
}
```
The three verdict totals add up to `sites`. Each entry in `sites`:

| Field | Type | Notes |
|---|---|---|
| `drap_id` | number | Official ID. Unique |
| `slug` | text | `a-z`, `0-9` and `-`. Unique. Used in the page address |
| `label`, `city`, `state` | text | `label` is the name shown to people |
| `lat`, `lon`, `precision` | number, number, text | Show "approximate location" unless `precision` is `site` |
| `status` | text or null | As written by the dashboard |
| `legacy_t`, `remediated_t` | number or null | Original waste, and waste cleared so far |
| `area_acres`, `reclaimed_acres`, `height_m` | number or null | Official values |
| `verdict`, `reason` | text | `reason` is one plain sentence |
| `decided_by` | list of check ids | Checks that decided the verdict. Empty for `cannot_tell` |
| `has_satellite` | true or false | True if there are images |
| `checks` | object | Check id to result, all five |

### `sites/<slug>.json`
Every field of a `sites.json` entry except `has_satellite`, where `checks` becomes the full list below, plus:

| Field | Type | Notes |
|---|---|---|
| `schema_version`, `is_sample`, `snapshot_date` | | As above |
| `site_name`, `address` | text or null | |
| `last_update` | date or null | Last dashboard update |
| `start_year` | number or null | |
| `logged_out_t`, `fresh_in_t` | number or null | Since Oct 2025, already in tonnes |
| `checks` | list of 5 | See below |
| `outline` | GeoJSON geometry or null | `Polygon` or `MultiPolygon` |
| `outline_source` | text or null | |
| `image_bounds` | `[west, south, east, north]` or null | Corners of the images, to draw the outline on top |
| `years` | list | See below. Empty if there are no images |
| `height_passes` | list | See below. Can be empty |
| `story` | null | Kept for later. Always `null` for now |
| `neighbours` | object or null | People living near the dump. `null` when there is no outline. See below |
| `disposal` | object or null | Where the cleared waste went. `null` when no tonnes are recorded as cleared. See below |
| `sources` | list of `{title, url, accessed}` | Everything used on the page |

#### `neighbours`
```json
{"source": "WorldPop 2020, constrained, 100 m", "year": 2020,
 "bands": [{"within_m": 500, "people": 51100}, {"within_m": 1000, "people": 133400}, {"within_m": 2000, "people": 402000}]}
```
- `bands` is in order of `within_m`: 500, 1000 and 2000. Each counts people **outside** the outline and within that distance of its edge, so each band includes the smaller ones.
- `people` is a modelled estimate, rounded to the nearest 100. Show it as "about 4,02,000 people (estimated)", never as a count, and never as people harmed.
- When `neighbours` is not null, `sources` includes the WorldPop dataset (CC BY 4.0, doi:10.5258/SOTON/WP00684).

#### `disposal`
```json
{"cleared_t": 972635, "soil_stones_pct_low": 77, "soil_stones_pct_high": 95,
 "soil_stones_t_low": 748900, "soil_stones_t_high": 924000,
 "share_source": {"title": "CSE, Legacy waste management toolkit (2022), Graph 1", "url": "https://cseindia.org/content/downloadreports/11417"},
 "places": [{
   "id": "dhauj-a", "name": "Dhauj, Faridabad: pits 1 to 4", "kind": "inspection",
   "record": "One plain sentence of what the official record says, as an allegation where it is one.",
   "record_source": {"title": "...", "url": "https://..."},
   "points": [{"lat": 28.342857, "lon": 77.203263, "acres": 2.5}],
   "image_bounds": [77.19, 28.33, 77.21, 28.35],
   "before": {"season": "2023-24", "dates": ["2023-11-15"], "image": "disposal/bandhwari/dhauj-a/before.jpg"},
   "after": {"season": "2025-26", "dates": ["2025-11-24"], "image": "disposal/bandhwari/dhauj-a/after.jpg"},
   "result": "consistent", "text": "One plain sentence with the numbers in it.",
   "numbers": {"ndvi_change": -0.12, "bare_change": 0.08, "fields_beaten_pct": 100, "fields_compared": 300},
   "could_be": ["An innocent explanation"]
 }]}
```
- `cleared_t` is `remediated_t`. The `soil_stones_*` fields say how much of it is soil and stones that needed somewhere to go, using the measured share at four big-city dumps. `_t` values are rounded to the nearest 100 and shown as an estimate.
- `places` lists only places that a public record ties to this site's waste. It is empty for most sites, and the page then says no public record names where the soil and stones went.
- `kind` is `declared` (a destination named by a city or contractor) or `inspection` (a place where an official inspection found waste).
- `result` answers "Did the land change the way the record says?" It is `consistent` only if the place changed more than 95% of nearby fields of the same shape, in the same season, a year or more apart. Otherwise `cannot_tell`. It is never `inconsistent`, and it never changes the site's verdict: an image cannot show what is under the ground or where it came from.
- `points` are from the record. No names of people or land owners, ever.
- When `disposal` is not null, `sources` includes `share_source` and every `record_source`.

**A check**
```json
{
  "id": "records", "code": "T1", "name": "Records", "question": "Do the official papers agree?",
  "result": "inconsistent", "headline": "Text of the most serious finding",
  "findings": [{
    "level": "bad", "text": "One plain sentence with the numbers in it.",
    "could_be": ["An innocent explanation"], "numbers": {"cleared_pct": 97.8},
    "source": "Name of the source", "source_url": "https://... or null"
  }]
}
```
Every check has at least one finding. Every `bad` or `warn` has at least one `could_be`. A `not_run` check has one `info` finding that says why.

**A year:** `{"season": "2018-19", "image": "images/<slug>/2018-19.jpg", "dates": ["2018-12-05"], "waste_acres": 18, "waste_acres_low": 16, "waste_acres_high": 20}`. `image` is relative to `web/data/`. The three acre fields are `null` if T3 did not run. The list is in time order.

**A height pass:** `{"date": "2022-08-19", "points_on_site": 26, "change_m": 14.6, "noise_m": 1.7, "weak": false, "profile": [{"distance_m": 0, "old_m": 210.1, "new_m": 224.0, "on_site": true}]}`. `change_m` is against the 2011-15 map. `weak` is true below 10 points.

### `model_card.json`
`schema_version`, `is_sample`, `model`, `validation`, `sites`, `pixels`, `auc_unseen_sites`, `auc_bare_soil_index`, `precision`, `recall`, `gate`, `per_site` (list of `{slug, auc, recall, false_alarm}`), `known_limits` (list of text). Numbers are `null` until measured.

## 3. Website parts (P1, P2 and P3)
Each part is a plain script that adds functions to the global `NK` object. P4 calls them with data from section 2. A part never fetches data, never changes the data it gets, and replaces everything inside `box` each time it is called. Each part has `<name>.js`, `<name>.css` and `<name>.test.html`. P4 gives `box` the class `<name>`.

| Owner, file | Functions | Data |
|---|---|---|
| P1 `web/list/sites-table` | `NK.sitesTable(box, sites)` | `sites` list of `sites.json` |
| P1 `web/list/site-filter` | `NK.filterSites(sites, {text, verdict, state})` returns sites. `NK.siteFilter(box, sites, onChange)` calls `onChange(sites)` | same |
| P1 `web/list/totals-bar` | `NK.totalsBar(box, totals)` | `totals` of `sites.json` |
| P1 `web/list/state-chart` | `NK.countByState(sites)` returns `[{state, total, consistent, inconsistent, cannot_tell}]`. `NK.stateChart(box, sites)` | `sites` list |
| P1 `web/list/download-csv` | `NK.sitesToCsv(sites)` returns text. `NK.downloadButton(box, sites, fileName)` | `sites` list |
| P1 `web/list/site-search` | `NK.findSites(sites, text, max)` returns sites. `NK.siteSearch(box, sites, onPick)` calls `onPick(site)` | `sites` list |
| P2 `web/pages/site-card` | `NK.siteCard(box, site)` | one entry of `sites` |
| P2 `web/pages/checks-panel` | `NK.checksPanel(box, checks)` | `checks` of a site file |
| P2 `web/pages/evidence-sheet` | `NK.evidenceSheet(box, site)` | a whole site file |
| P3 `web/tools/fit-calculator` | `NK.neededDensity(tonnes, acres, height)` returns a number or null. `NK.fitCalculator(box, {tonnes, acres, height})` | start values |
| P3 `web/tools/truck-calculator` | `NK.secondsPerTruck(tonnesPerDay, truckTonnes)` returns a number or null. `NK.truckCalculator(box, {tonnes, truck})` | start values |
| P3 `web/tools/image-slider` | `NK.imageSlider(box, years, base)`, image address = `base + year.image` | `years` of a site file |
| P3 `web/tools/waste-chart` | `NK.wasteChart(box, years)` | `years` of a site file |
| P3 `web/tools/height-chart` | `NK.heightChart(box, pass)` | one entry of `height_passes`, or `null` |
| P3 `web/tools/model-card` | `NK.modelCard(box, card)` | `model_card.json` |

`web/shared/` belongs to P4: `base.css`, `helpers.js`, `check.js`, `sample-data.js` (made from `mocks/`) and `all-tests.html`.

## 4. Files P4 keeps
- `data/raw/`: saved official and public data. Never edited by hand.
- `data/reference/crosscheck_claims.csv`: `drap_id,metric,value,unit,as_of,source_name,source_url,note`. `metric` is `legacy_total_t`, `remediated_t` or `reclaimed_acres`.
- `data/reference/city_points.csv`: `drap_id,city,state,lat,lon,precision,source`. All 81 sites.
- `data/sites/boundaries.geojson`: 20 outlines with `drap_id`, `slug`, `label`, `role` (`audit` or `reference`), `boundary_source`, `drawn_by`. Reference sites train the AI and never appear on the website.

## 5. Who owns what
See `plan.md`, section 4.

## 6. Samples in `mocks/`
Four invented sites: `sample-a` Consistent, `sample-b` Inconsistent, `sample-c` Cannot tell without satellite checks, `sample-d` Cannot tell with missing numbers. To build the website before real data is ready, copy them in and do not commit the copy:
```
mkdir -p web/data && cp -r mocks/* web/data/
```
