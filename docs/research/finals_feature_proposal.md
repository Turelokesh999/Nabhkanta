# Finals feature proposal

20 Dec 2026, by P4. This is a proposal, not a merged plan. Nothing here changes the website, `contracts.md` or any verdict until the team agrees and each part goes through its own PR.

## 0. In one minute

**The biggest weakness is not the website. It is that 68 of our 81 sites never get a satellite check.**

- 49 of 81 sites are "Cannot tell". For 44 of those 49, the reason is "no satellite check could confirm the claim".
- The cause is simple. The satellite checks need an outline of the dump, and only 13 sites have one. The other 68 have a **city-level** point only, so the satellites look at nothing.
- OpenStreetMap has already been used up: `make_boundaries.py` found outlines for 13 of the 81 sites, and no more.

**Proposal, in order of value:**

| # | Feature | What it fixes | New technology | Effort |
|---|---|---|---|---|
| 1 | **Site finder** | 68 sites have no outline, so no satellite check | AlphaEarth Foundations satellite embeddings (Google DeepMind, 2025) | 1.5–2 days |
| 2 | **Tamper-proof evidence** | Nobody can prove what the dashboard said on 17 Dec, or that our files were not edited later | OpenTimestamps (a Bitcoin time stamp) and in-browser SHA-256 | 1 day |
| 3 | **Ask for the records** | A visitor sees "Inconsistent" and has nothing to do next | None, on purpose: plain templates | 0.5–1 day |

Feature 1 is the one that changes results. We **tested it today on our own data** (section 2.3): it found the real dump in 13 of 19 tests, against about a 1% chance for a random guess. It is honest about its limit: it works on large sites and is only a helper on small ones.

## 1. The problem, in numbers

Measured from `web/data/sites/*.json` on 20 Dec 2026:

| | Sites |
|---|---|
| All sites | 81 |
| Verdict Consistent / Inconsistent / Cannot tell | 2 / 30 / 49 |
| Location known to the site (`precision: site`) | 13 |
| Location known only to the city (`precision: city`) | 68 |
| T3 Land check `not_run` | 68 |
| T4 Activity `not_run` (its gate failed) | 81 |
| T5 Height `not_run` | 79 |
| "Cannot tell" because no satellite check could confirm | 44 of 49 |

The 68 city-level sites by their official area: 13 are 25 acres or more, 27 are 10–25 acres, and 28 are under 10 acres.

This matters beyond the demo. Urban local bodies are expected to finish dumpsite clean-up by 2026 ([CSTEP](https://cstep.in/?p=341898)), and the national list has about 2,607 sites (`plan.md`, section 3). Today the slow step in checking a site is **knowing where it is**. A check that cannot find the site cannot run at all.

## 2. Feature 1: Site finder

### 2.1 What it does
For each city-level site, it proposes where the dump is inside the city and draws a first outline. **A person then confirms it**, using the address and the official area in the DRAP record. Only a confirmed outline is used. After that, the existing pipeline runs unchanged: year images (`images.py`), T3 Land (`land.py`), the verdict and the export.

### 2.2 The new technology: AlphaEarth Foundations
- Google DeepMind released it in July 2025. For every 10 m square of land, for each year from 2017 to 2025, it gives 64 numbers that sum up what the ground looked like through that year. It learned these from many satellites together (optical, radar and more), so clouds and single bad days matter much less than in one Sentinel-2 picture.
- **Free, with no login.** A public copy is on Source Cooperative as Cloud-Optimized GeoTIFFs, readable over plain HTTPS. This keeps our "no accounts, no API keys" rule.
- Licence CC BY 4.0. Required credit: "The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind."
- It fits what we already do. Our T3 model learns "dump or not" from 20 known outlines. Here we teach a very small model (logistic regression on the 64 numbers) the same thing, and then **search** a whole area instead of scoring a known outline.

### 2.3 We tested it on our own data today
**Method.** We used the same rule as our T3 model: leave out one whole site at a time.
- For each known outline, train on the other outlines and then search a 6 km × 6 km box for the one left out.
- Each box was moved up to about 2 km off-centre (fixed random seed), so "pick the middle" does not work.
- Year 2018, before most clean-up work.
- Scripts and steps to run it again: `docs/research/aef_site_finder_test/`.

19 of the 20 outlines were tested. Pirana sits on the edge of a data tile and the reader skipped it.

**Strict score: is the single best spot within 100 m of the real outline?**

| Group | Found | Note |
|---|---|---|
| All 19 tested sites | **13 / 19** | A random spot falls on the dump about 1.2% of the time |
| Sites of 50 acres or more | 10 / 13 | |
| Sites of 25 acres or more | 11 / 15 | |
| Sites of 10–25 acres (Hubballi, Brahmapuram) | 1 / 2 | Too few to judge |
| Sites under 10 acres (Jind, Kottayam) | 1 / 2 | Too few to judge |

Per site, the best spot was within 100 m at: Ghazipur, Bhalswa, Okhla, Deonar, Mulund, Perungudi, Kodungaiyur, Dhapa, Ludhiana, Patna, Bandhwari, Hubballi and Jind. It missed at Brahmapuram (3.8 km away), Mavallipura (3.6 km), Kottayam (2.7 km), Mandur (2.4 km), Ranchi (1.5 km) and Mysuru (290 m).

**How good is the outline itself?** Overlap with the real outline (IoU) was 0.40–0.81 at 10 sites, for example Perungudi 0.81, Deonar 0.76, Ghazipur 0.71 and Okhla 0.65. At Bandhwari and Hubballi it was near 0: the best spot was on the dump, but the drawn shape spread over the bare land around it. So the drawn outline is a good **first draft**, but not final. That is why a person confirms it.

**What this test does not show yet:**
- It used outlines that OpenStreetMap already had, which may be the easier, better-known sites.
- A real city is larger than 6 km, so there are more places to get wrong.
- We have not yet run it on the 68 target sites.

### 2.4 What it can and cannot do
- **Can:** give a strong first guess for the 13 city-level sites of 25 acres or more, and a list of candidates for the 27 sites of 10–25 acres.
- **Cannot:** reliably find sites under 10 acres (28 of the 68). A 10 m square is too coarse for a dump about the size of three football fields. These stay "Cannot tell", and the site page says why.
- **Does not promise new verdicts.** By our own rule, T3 alone can never make a site Inconsistent. A site moves from "Cannot tell" only if T3 is clearly Consistent. What it surely adds is **satellite evidence and year images** on many more site pages.

### 2.5 The main risk: looking at the wrong place
A wrong outline could make a site look "cleared" when we are really looking at an empty field. Safeguards, all required:
1. **A person confirms every outline.** The DRAP record has an address (for example "Nagor Road" for Bhuj, "A2Z Plant, Sasnigate Mathura Road" for Aligarh). The reviewer checks that the candidate fits it. Each confirmation is recorded with the reviewer and a reason, in `data/sites/manual_boundaries.geojson`, which `make_boundaries.py` already merges.
2. **It must have been a dump before.** The candidate must score as dump in 2018 or 2019. A field that was never a dump cannot be picked.
3. **Area sanity check.** If the candidate's area and the official area differ by more than 3 times, it is flagged and not used. (Bandhwari already shows this kind of gap: 29.3 mapped against 3 official acres.)
4. **Labelled on the site.** The site page says "Outline found by satellite search and checked by a person on <date>", not "official boundary".
5. **No accusation path.** As now, T3 cannot make a site Inconsistent on its own.

### 2.6 How to build it
1. `pipeline/aef.py`: read an AlphaEarth box for a point and year, and save it to `data/cache/aef/`. This is the tested reader, `readaef.py`. Note that the files are stored bottom-up, and the reader flips them.
2. `pipeline/site_finder.py`:
   - Train the probe on all 20 known outlines.
   - For each city-level site, search about 15 km around the city point for 2018.
   - Return the top 3 candidates, each with its area, distance and score.
   - Write them to `data/processed/site_candidates.json`.
3. Review step, using pictures we already make: one page per site showing the three candidates on the 2018 and 2026 images, the DRAP address and the official area. The reviewer accepts one or rejects all.
4. Accepted outlines go into `manual_boundaries.geojson`. Then run `make_boundaries.py` → `fetch_all.py` → `images.py` → `land.py` → `export.py` → `validate.py`.
5. Tests: the leave-one-site-out score above becomes a unit test with a gate, set **before** looking at the target sites: at least 10 of 19 within 100 m. If the gate fails, nothing new is used.
6. Site page: the outline-source line above. No contract change is needed, because `outline_source` already exists.

**Run time:** about 1–5 minutes to download each box. About 68 boxes, run once and cached. The website itself does not change how it loads, and still makes no outside calls.

## 3. Feature 2: Tamper-proof evidence

### 3.1 Why it is needed
Several of our findings say **the official figures changed**. For example, a June 2024 report to the Green Tribunal said 57.61 lakh t had been cleared at Ghazipur; the dashboard now says 46.03. Our whole case rests on our saved copy of the dashboard from 17 Dec 2026 (`data/raw/drap/drap_2026-12-17.json`). Today nobody can prove that the copy really existed on that date, or that our site files were not edited afterwards. Someone challenging a finding would start exactly there.

### 3.2 What it does
1. `pipeline/manifest.py` writes `web/data/manifest.json`. It lists the SHA-256 fingerprint of every file in `web/data/`, of the saved DRAP copy and of the laser files, plus the git commit of the code.
2. That manifest is time-stamped with **OpenTimestamps**. This free, open tool, with no account, anchors a fingerprint into the Bitcoin blockchain. Afterwards anyone can prove the file existed **no later than** that time, and that not one byte has changed since. Only the fingerprint is sent, never the data.
3. A "Check this data" button on the evidence sheet. The browser recomputes the fingerprint of the files it has loaded (Web Crypto, built into every browser) and compares it with the manifest. This works offline and makes no outside call, so it is safe for the demo.

### 3.3 Notes
- A new stamp takes a few hours to be confirmed in a Bitcoin block. **Stamp early**, at least a day before judging.
- Checking the Bitcoin part needs the OpenTimestamps client and either a Bitcoin node or a public block explorer. The in-browser fingerprint check needs neither. [UNVERIFIED: the exact client command for checking without a node. Test it before relying on it.]
- This proves **when** we saved the data and that it was **not changed**. It does not prove the dashboard was right, and we must not claim that.

## 4. Feature 3: Ask for the records

### 4.1 Why it is needed
Today a visitor reads "Inconsistent" or "Cannot tell" and stops. The people who can settle a case need the official records: weighbridge slips, contractor bills, completion certificates and survey reports. Those are held by the city body that runs the site. Citizens and journalists can ask for them under the RTI Act 2005, but each request has to be drafted by hand.

### 4.2 What it does
On every site page, a "What would settle this" box:
- For each check that is `inconsistent` or `cannot_tell`, it lists **which record would settle it**. For example, a T2 density problem → "the latest survey of the site area and height".
- An "Ask for these records" button that fills a plain-text RTI request from that site's own data: site name, DRAP figures with the snapshot date, and the specific records asked for. The visitor can copy or print it.
- The wording follows our rules: neutral, no accusation, and each figure cited to its source.

### 4.3 Notes
- Plain templates in JavaScript, with no AI, no server and no outside call.
- RTI fees and the right authority differ by state. The box says so and does not claim to be legal advice. [UNVERIFIED: the per-state details; link to the state's own RTI page rather than state a fee.]

## 5. Considered and not chosen

| Idea | Why not now |
|---|---|
| Rebuild T4 radar with terrain-corrected radar (NASA OPERA RTC-S1 or Planetary Computer `sentinel-1-rtc`) | A real gap, but no-login access is not confirmed and the gate may fail again. A good next step after the finals |
| A range (Monte Carlo) for the T2 Physics check | Useful, but needs a cited density range first, and can look like moving a threshold. Later |
| Text-prompted outlines with SAM 3 (`segment-geospatial`) | Could sharpen outlines after the site finder picks the place, but needs gated model weights and is hard to install on Windows. Only if outlines turn out too rough |
| Citable evidence sheet and data download | Already built (P2 evidence sheet, P1 CSV download) |
| Live data refresh or a backend server | Our results are fixed to one dated copy on purpose, so anyone can repeat them (`claims.py`). A refresh would change verdicts without review |
| Chatbot | Out of scope in `plan.md`. It adds a way to say something wrong about a real place |

## 6. Order of work

| Step | Who | When |
|---|---|---|
| Team agrees on this proposal | All | First |
| Stamp the current `web/data` and DRAP copy (feature 2, steps 1–2) | P4 | At once, so the stamp is confirmed in time |
| Site finder pipeline and the review of candidates (feature 1) | P4, with one reviewer from P1–P3 | 1.5–2 days |
| "What would settle this" box and RTI text (feature 3) | P2 (site page) | 0.5–1 day |
| "Check this data" button (feature 2, step 3) | P2 | 0.5 day |
| Re-run all checks, validator and tests, then redeploy | P4 | Last |

Each step is its own branch and PR (`AGENTS.md`, sections 2–4). Feature 1 needs new rows in `features.csv` first.

## 7. Sources
- AlphaEarth Foundations paper: https://arxiv.org/abs/2507.22291
- DeepMind announcement: https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/
- Public copy used in the test: https://source.coop/tge-labs/aef and https://registry.opendata.aws/aef-source/
- Google's description of the files (format, decoding, credit): https://developers.google.com/earth-engine/guides/aef_on_gcs_readme
- OpenTimestamps: https://opentimestamps.org and https://github.com/opentimestamps/opentimestamps-client
- Web Crypto `digest` (SHA-256 in the browser): https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest
- RTI online portal (central bodies only): https://rtionline.gov.in/
- Clean-up deadline and scale: https://cstep.in/?p=341898
- Similar work, for comparison: Global Plastic Watch (waste sites from Sentinel-2), https://globalplasticwatch.org/methodology , and the Berkeley "Landfill detection in the wild" project, https://www.ischool.berkeley.edu/projects/2021/landfill-detection-wild
- SAM 3 for remote sensing (considered, not chosen): https://pypi.org/project/segment-geospatial/
- Terrain-corrected radar (considered, not chosen): https://registry.opendata.aws/nasa-operal2rtc-s1v1/
