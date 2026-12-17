# What we measured (17-18 Dec 2026)

Feasibility tests, not final results. Thresholds and code are drafts. Anything marked **weak** must be shown as weak in the product.

## Official data
- The public DRAP dashboard lists 81 sites with area, reclaimed area, height, start year, address and dated logs. Saved in `data/raw/drap/`.
- 68 of 81 sites have enough numbers for the physics check.
- With draft rules, 30 of 81 sites are contradicted by their own official numbers: 15 by records, 17 by physics, 2 by both.
- The dashboard stores logged output in kilograms but labels the national cards "Tones". Divide by 1,000.
- The 81-site cards show 4,545.19 acres in total. The 210-site cards on the same page show 3,921.37. See `evidence/drap_dashboard_2026-12-17.png`.
- A huge one-day entry near the day a site joined is an **opening balance**, not impossible work. Only mid-programme lumps may be flagged (Patna, 2.63 lakh t on 12 Apr 2026).

## Examples
| Site | Official numbers | What they imply |
|---|---|---|
| Nanded | 7.14 lakh t, 2.5 acres, 3 m | 23.5 t per cubic metre. Solid rock is about 2.65. Likely a wrong area |
| Bandhwari | 29.71 lakh t, 3 acres, 40 m | 6.1 t per cubic metre. The mapped outline is 29.3 acres, so the area field is likely wrong |
| Rohtak | 9.66 lakh t, 18.5 acres, 4 m | 3.2 t per cubic metre |
| Ghazipur | 46.03 lakh t cleared on the dashboard | A report to the Green Tribunal gave 57.61 lakh t by June 2024 |
| Ghazipur | 15.53 lakh t logged out, 8.92 lakh t fresh waste in | About 57 t arrived per 100 t cleared |

## Outlines compared with official area
Ghazipur 72.0 mapped / 70 official acres, Bhalswa 69.0 / 70, Jind 5.07 / 4.91. Large gaps: Bandhwari 29.3 / 3, Patna 87.5 / 49, Ranchi 65.4 / 31.3, Mysuru 47.3 / 22, Kodungaiyur 315.3 / 252.

## Satellite images
- Six clear dates per dry season, 2018 to 2026, load in about 20-60 seconds per site. See `evidence/sentinel2_8_sites_2018_2026.jpg`.
- Bhalswa still looks fully bare in late 2026, although 45 of 70 acres are recorded as reclaimed. **Bare ground is not proof of waste.**
- Patna's dump surface grew between 2018 and 2022. At Kodungaiyur, new grey ground appears outside the outline by 2025. By eye only, not measured.

## Laser heights against the 2011-15 height map
| Site | Date | Change (m) | Noise (m) | Points on site |
|---|---|---|---|---|
| Ghazipur | 27 May 2025 | -0.1 | 2.9 | 21 |
| Bhalswa | 21 Nov 2020 | +30.3 | 2.6 | 16 |
| Bhalswa | 22 May 2021 | +9.8 | 1.3 | 29 |
| Bhalswa | 19 Aug 2022 | +14.6 | 1.7 | 26 |
| Bhalswa | 14 Aug 2024 | -12.4 | 3.4 | 3 (**weak**) |

Each pass crosses a different line, so compare each with the old map, never with each other. Photons are saved in `data/raw/laser/`. The NASA server returned 502 and 504 errors on 18 Dec, so do not plan on more.

## Not tested
- The AI model: code drafted, never finished a run. **No accuracy number exists.**
- Radar: one test crop only.

## Correction to the Round 1 deck
The January 2026 release (183 lakh t) may count only fully completed sites, while the September release (366 lakh t) covers all work in 2025. Say "these figures need explaining", not "they contradict".

## Timely fact
The minister said in November 2026 that Bhalswa would be "completed by December 31" (Indian Express, 11 Nov 2026).
