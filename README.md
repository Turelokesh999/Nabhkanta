# Nabhkanta

[🔗 Live Link](https://nabhkanta.vercel.app/)

**An independent check of India's dumpsite clean-up claims, using public records, physics and satellite images.**

Cities report how much old waste they have cleared from their dumpsites. Nabhkanta tests each of those claims against the government's own figures, the laws of physics and the view from space. Each site gets one of three answers:

| Verdict | What it means |
|---|---|
| ✕ **Inconsistent** | The official figures do not fit together. There may be an innocent reason, and we list it. |
| ? **Cannot tell** | We do not have enough proof to say yes or no. |
| ✓ **Consistent** | Nothing disagrees, and a satellite or laser check supports the claim. |

A verdict shows whether figures fit together. It does not say why, and it accuses nobody.

*Nabhkanta* means "a weighbridge in the sky". A weighbridge is the scale that weighs trucks at a dump.

![The map page: 81 dumpsites on a satellite picture of India](docs/images/home.jpg)

<sub>Local preview, 18 Dec 2026. Some parts of the website are still being built.</sub>

## Results so far

From the official figures saved on **17 December 2026**:

| Sites checked | Consistent | Inconsistent | Cannot tell |
|---|---|---|---|
| 81 | 2 | 30 | 49 |

- Only 2 sites are Consistent: Kodungaiyur (Chennai) and Jhiri (Ranchi). For both, no check disagrees and the satellite land check (T3) supports the claim. A site can only be Consistent once a satellite or laser check supports it. We never loosen a threshold to get a nicer answer.
- The numbers come from `web/data/sites.json`, which `pipeline/export.py` builds and `pipeline/validate.py` checks.

## The five checks

| Check | Question | Status |
|---|---|---|
| T1 Records | Do the official papers agree with each other? | Runs on all 81 sites |
| T2 Physics | Could that much waste fit on that land, and be moved that fast? | Runs on all 81 sites |
| T3 Land | Does the site still look like open dump from space? (AI model) | Runs on 13 sites with an outline: 2 Consistent, 11 Cannot tell |
| T4 Activity | Is the ground being worked? (radar) | Built, but failed its own test on 19 Dec, so it is off for every site |
| T5 Height | Did the mound get lower? (laser heights against a 2011-15 height map) | Runs on Bhalswa and Ghazipur: both Cannot tell |

The verdict rule is in [`plan.md`](plan.md), section 2, and in [`pipeline/verdict.py`](pipeline/verdict.py). T3 alone can never make a site Inconsistent, because bare ground can look like waste.

**About the AI model (T3):** it is a LightGBM model trained on yearly Sentinel-2 pictures of 20 sites. It was tested on whole sites it had never seen. Its AUC was **0.879**, against **0.668** for a simple bare-soil index (`web/data/model_card.json`). AUC measures how well it ranks waste pixels above other pixels. It is not an accuracy figure.

## Where the data comes from

Every number on the website lists its source. The website reads **saved copies only**: it never calls an outside server during a demo.

### Official figures

| Source | What we use it for | Saved copy |
|---|---|---|
| [DRAP dashboard](https://sbmurban.org/drap/), Ministry of Housing and Urban Affairs (Swachh Bharat Mission-Urban) | The official claim for every one of the 81 sites: original waste, waste cleared, area, land reclaimed, height, status and daily logs | `data/raw/drap/drap_2026-12-17.json`, saved 17 Dec 2026 |
| [CPCB report to the National Green Tribunal, OA 481/2024](https://www.greentribunal.gov.in/sites/default/files/news_updates/REPORT%20BY%20CPCB%20IN%20OA%20NO.%20481%20of%202024%20NEWS%20ITEM%20TITLED%20MAJOR%20FIRE%20ERUPTS%20AT%20DELHI%2CS%20GHAZIPUR%20LANDFILL%20SITE%20SMOKE%20ENGULFS%20REGION.pdf) | A second official figure for Ghazipur, Delhi (T1) | `data/reference/crosscheck_claims.csv` |
| [PIB press release, 21 Sep 2026 (PRID 2313052)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2313052) | Second official figures for some sites (T1) | `data/reference/crosscheck_claims.csv` |
| [PIB press release, 31 Jan 2026 (PRID 2221171)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2221171) | A second official figure for one site (T1) | `data/reference/crosscheck_claims.csv` |

We do not use the dashboard's list of vehicles and drivers. We check sites, not people.

### Satellites, maps and heights

| Source | What we use it for | Licence or credit | Saved copy |
|---|---|---|---|
| [Sentinel-2 L2A](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a), through Microsoft Planetary Computer | Yearly pictures of 13 sites, 2018-19 to 2026-27, and training the AI model (T3) | Contains modified Copernicus Sentinel data 2018-2026 | `web/data/images/` |
| [EOxCloudless 2024](https://cloudless.eox.at) by EOX IT Services GmbH | The satellite picture of India under the map | Contains modified Copernicus Sentinel data 2024. CC BY-NC-SA 4.0 | `web/vendor/india-sat.jpg` |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | The outlines of 20 dumpsites (13 checked, 7 used only to train the AI) | © OpenStreetMap contributors, ODbL | `data/sites/boundaries.geojson`, `data/raw/osm/` |
| [OpenStreetMap Nominatim](https://nominatim.openstreetmap.org/) | Map positions of 68 sites that have no outline (the city, not the exact dump) | © OpenStreetMap contributors, ODbL | `data/reference/city_points.csv` |
| [DataMeet India maps](https://github.com/datameet/maps) | The India outline and state lines on the map | CC BY 4.0 | `web/vendor/india-map.js` |
| [ICESat-2 laser heights](https://openaltimetry.earthdatacloud.nasa.gov/), NASA, through OpenAltimetry | Height of the mound at Bhalswa and Ghazipur (T5, not in the verdicts yet) | NASA open data | `data/raw/laser/` |
| [Copernicus DEM GLO-30](https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30), through Microsoft Planetary Computer | The 2011-15 ground height, to compare with the laser heights (T5) | Copernicus DEM licence | Kept on the team laptop |

### Research behind the thresholds

The physics check uses published measurements. For example, old dump waste weighs about 0.9 to 1.1 tonnes per cubic metre, as measured on four samples in Pune (news reports listed as [S49] in the dossier), and 1 t/m³ is the CPHEEO rule of thumb (see also the [CSE Legacy Waste Toolkit, 2022](https://sbmurban.org/storage/app/media/pdf/sbm_knowledge_center/sbm-20-toolkit-legacy-waste-management-and-dumpsite.pdf)). A density above 1.7 t/m³ (denser than landfill waste) counts against a claim. The full list of sources, with links, is in [`docs/research/round1_dossier.md`](docs/research/round1_dossier.md) and [`data_sources.md`](data_sources.md).

### Font

[Anek Latin](https://github.com/EkType/Anek) by Ek Type, Mumbai, under the SIL Open Font License (`web/shared/fonts/OFL.txt`).

## Run it

You need Python 3. Nothing else is required to view the website.

```
python -m http.server 8000 --directory web
```

Then open http://localhost:8000. It works with no internet.

### Rebuild the data (team only)

```
pip install -r pipeline/requirements.txt
python pipeline/export.py                  # official figures -> web/data/
python pipeline/validate.py web/data       # checks every file and every verdict
python -m unittest discover pipeline/tests # 192 tests
```

`pipeline/fetch_all.py`, `pipeline/images.py` and `pipeline/make_india_base.py` download satellite data once into `data/cache/`. That folder is not in git.

## How it is built

```
public sources -> pipeline/ (Python) -> web/data/*.json + pictures -> web/ (plain HTML, CSS and JavaScript)
```

| Folder | What is in it |
|---|---|
| `pipeline/` | Python: saves the official data, runs the checks, trains the AI, makes the pictures and writes `web/data/` |
| `web/` | The website. No build step and no server code |
| `data/` | Saved raw data, reference tables and site outlines |
| `mocks/` | Four invented sample sites, clearly marked as samples, for building the website parts |
| `docs/` | Research and pictures |

The data formats are in [`contracts.md`](contracts.md), and the build plan is in [`plan.md`](plan.md).

## Limits

- Most map pins show the city, not the exact dump. Only the 13 sites with an outline are placed on the dump itself.
- Satellite pictures are 10 m per pixel. They show whether open waste is still there, not how many tonnes it holds.
- The official figures are a saved copy from 17 Dec 2026. The dashboard may have changed since then.
- "Inconsistent" can have innocent causes, such as a new survey, two papers counting different things, or a wrong unit. Each finding lists the likely ones.

## Team

**No More Hacks**, Parallax Hackathon 2026, Open Innovation: Abhay Hanchate, Lokesh Ture, Parth Patil and Shraddha Pawade.

Team members: start with [`TEAM_START_HERE.md`](TEAM_START_HERE.md) and the rules in [`AGENTS.md`](AGENTS.md).
