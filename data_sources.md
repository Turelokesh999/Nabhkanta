# Data sources

Checked 17-18 Dec 2026. Full link list: `research_sources.xlsx`. Test results: `docs/research/feasibility_results.md`.

| Source | Used for | Login | Rating | Fallback |
|---|---|---|---|---|
| [DRAP dashboard](https://sbmurban.org/drap/) | Claims for 81 sites (T1, T2) | None | **Ready Now** | Saved copy, 17 Dec 2026 |
| [Sentinel-2](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a) | Images, AI model (T3) | None | **Ready Now** | Final images saved in `web/data/` |
| [Sentinel-1 RTC](https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc) | Activity (T4) | None | **Needs Light Cleaning** | Cut T4 |
| [Copernicus DEM](https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30) | Starting height, 2011-15 (T5) | None | **Ready Now** | Cached by P4 |
| [ICESat-2, OpenAltimetry](https://openaltimetry.earthdatacloud.nasa.gov/) | Laser heights (T5) | None | **Needs Light Cleaning**, server unreliable | Two Delhi sites saved |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Site outlines | None | **Ready Now** | Saved copy, 17 Dec 2026 |
| Tribunal reports, press releases | Second official figures (T1) | None | **Needs Light Cleaning** (PDFs) | `data/reference/crosscheck_claims.csv` |
| [OpenFreeMap](https://openfreemap.org/) | India map background | None | **Ready Now** | Plain background |
| [Esri Wayback](https://livingatlas.arcgis.com/wayback/) | Sharp dated images, human viewing | None | **Ready Now** to view | Copying terms not checked: never save its tiles |
| SlideRule Earth | Laser heights | GitHub login | **Too Slow or Blocked** | OpenAltimetry |
| Sentinel-2 on AWS | Images | None | **Too Slow or Blocked** (27 KB/s here) | Planetary Computer |

## DRAP fields we use

| Raw field | Meaning | Unit |
|---|---|---|
| `wasteQuantity` | Original legacy waste | tonnes |
| `quantityLegacy` | Waste cleared so far (the name is misleading) | tonnes |
| `area` | Site area | acres |
| `approxExtentLand` | Land reclaimed so far | acres |
| `height` | Dump height | metres, sometimes clearly wrong |
| `remediationWaste`, `freshWaste` | Logged out / logged in since Oct 2025 | **kilograms** |
| `Createdat` | Day the site joined the dashboard | date |

## Rules
- The app reads saved files only. It never calls these sources during the demo.
- Credit "Contains modified Copernicus Sentinel data" and "© OpenStreetMap contributors" on the site. Exact licence wording: `[NEEDS VERIFICATION]` by P4 in F10b.
- We skipped the dashboard's vehicle-level list on purpose: we audit sites, not drivers.
