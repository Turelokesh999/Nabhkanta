# Nabhkanta build plan

**Repo:** https://github.com/Turelokesh999/Nabhkanta · **Written:** 18 Dec 2026 · **Hard deadline:** 20 Dec 2026
**Approval:** this plan is approved once it is on `main`. Until then, nobody writes feature code.

## 0. Start here (people and AI agents)

1. Ask which person you are working for: **P1, P2, P3 or P4**. Never guess.
2. Read [AGENTS.md](AGENTS.md). Its rules are mandatory.
3. Read sections 1 to 5 here, then **only your own section**: P1 = 6, P2 = 7, P3 = 8, P4 = 9.
4. Open [features.csv](features.csv). P4 first sets F00b and F00c to `Done`. Take the first row with your owner name and status `Not Started`, from top to bottom.
5. Pull `main`, make the branch named in your section, do that one task, check it, commit, push, open a PR.
6. Go to the next row. Do not wait for your PR to be merged.

**Kickoff condition:** these three PRs are on `main`: this plan, the contracts and mocks (F00b), the starter files (F00c). After that, nobody waits for anybody.

**If something here is unclear:** pick the simplest reading, write your assumption in the PR, and keep going. Stop only if you would have to edit a file you do not own.

## 1. What we are building

A public website that checks India's dumpsite clean-up claims, site by site. Each site gets one verdict, **Consistent**, **Inconsistent** or **Cannot tell**, with the evidence behind it.

**The demo in one line:** pick a dumpsite, see what officials claim, watch five checks run against it, and open the proof.

**Words we never use about a site:** fraud, fake, scam, lie, false. "Inconsistent" means the figures do not fit together. It does not say why, and it accuses nobody.

| Round 1 deck | Now | Why |
|---|---|---|
| Records for 81 sites | Records **and physics** for 81 sites | The public dashboard also gives area, height and daily logs |
| Land change on 2-3 sites | Satellite checks on 13 sites | Free imagery loads fast enough |
| Volume "later, if data" | Laser height check where a pass crosses the mound | Tested on two Delhi sites; it works but is patchy |
| Google Earth Engine | Microsoft Planetary Computer | No login or API key |
| Next.js, FastAPI, PostGIS | Python scripts that write JSON, and a plain HTML/CSS/JS site | Nothing to install for P1-P3, and the demo runs without a server or internet |

## 2. The five checks and the verdict

| Check | Question | Covers |
|---|---|---|
| T1 Records | Do the official papers agree? | 81 sites |
| T2 Physics | Could that much waste fit there and move that fast? | 81 sites (68 have enough numbers for the fit test) |
| T3 Land | Does it still look like open dump? (AI model) | 13 sites |
| T4 Activity | Is the ground being worked? (radar) | 13 sites |
| T5 Height | Did the mound get lower? (laser against a 2011-15 height map) | Only where a pass crosses |

Each check returns `consistent`, `inconsistent`, `cannot_tell` or `not_run`.

**Verdict rule, applied in this order:**
1. **Inconsistent** if T1, T2 or T5 is inconsistent, or if T3 **and** T4 are both inconsistent.
2. **Consistent** if no check is inconsistent and T3 or T5 is consistent.
3. **Cannot tell** for everything else, always with the reason in words.

So T3 alone can never make a site Inconsistent, because bare ground can look like waste. T4 alone can never make a site Consistent, because digging is not proof of tonnage. A site with only T1 and T2 can never be Consistent.

Every `bad` or `warn` finding lists innocent explanations, such as a re-survey or a wrong unit.

**We may end up with few or no Consistent sites.** That is an honest result. Do not loosen a threshold to get one.

### What we know so far (draft thresholds, recheck before showing)
- 30 of 81 sites are contradicted by their own official numbers in T1 or T2.
- **Nanded:** 7.14 lakh t on 2.5 acres, 3 m high, needs 23.5 t per cubic metre. Rock is about 2.65. The area field is probably wrong.
- **Ghazipur:** a June 2024 report to the Green Tribunal said 57.61 lakh t cleared. The dashboard now says 46.03.
- **Bhalswa:** laser heights were about 30 m above the 2011-15 level in 2020 and 12 m below it in 2024. The 2024 figure rests on 3 points, so it is weak evidence.
- **Deck correction:** the "183 vs 366 lakh tonnes" figures may count different things. Say "these figures need explaining", not "they contradict".

## 3. Scope

**Must ship:** T1 and T2 for 81 sites, verdicts, India map, site page, before/after images, evidence sheet per site, P2's pages, offline copy.

**Ship if its gate passes:** T3, T4, T5.

**Not doing:** logins, database, live data refresh, mobile app, methane, drones, chatbot, all 2,607 sites.

| Gate | When | Pass | If it fails |
|---|---|---|---|
| T3 AI model | 18 Dec, 14:00 | AUC of 0.85 or more on sites the model never saw, **and** at least 0.05 above the plain bare-soil index | Show the images, T3 = `not_run` everywhere |
| T4 radar | 19 Dec, 12:00 | A site logging heavy work scores clearly above one logging almost none | T4 = `not_run` everywhere |
| T5 laser | 19 Dec, 12:00 | Profiles for Bhalswa and Ghazipur come from the saved photon files | T5 = `not_run` everywhere |

The site must look finished with any gate failed: a `not_run` check is shown as "Not run for this site" with the reason.

## 4. Stack, folders and ownership

```
public sources -> pipeline/ (Python, P4) -> web/data/*.json + images -> web/ (static site)
```

- The website reads only files in `web/data/`. The demo never depends on a live government or satellite server.
- No build step. Run it with `python -m http.server 8000 --directory web`, then open http://localhost:8000
- Any static host works. The laptop copy is the backup.

| Owner | May edit | Must not touch |
|---|---|---|
| P1 | `team/p1/`, and own rows in `features.csv` and `bugs_and_risks.csv` | everything else |
| P2 | `web/pages/`, and own rows in the two CSV files | everything else |
| P3 | `team/p3/`, and own rows in the two CSV files | everything else |
| P4 | everything else: `pipeline/`, `data/`, `mocks/`, `docs/`, the rest of `web/`, root files | `team/p1/`, `team/p3/`, `web/pages/`, except in the one-time setup (F00c) or on a `fix/` branch (section 11) |

**The two shared CSV files:** rows are grouped by owner, with a `LOCK` row between groups. Never edit, move or delete a `LOCK` row and never sort the file. Git then merges everyone's edits without conflicts (tested on 18 Dec: four branches that each changed every one of their own rows). Edit them in a text editor, not Excel, which can rewrite the whole file.

## 5. Nobody waits for anybody

| Person | Needs, all on `main` at kickoff | Never needs | If their work is late or bad |
|---|---|---|---|
| P1 | Site table in section 6, starter files in `team/p1/` | P2, P3, P4 | City-level map pins and the 13 outlines we already have are used |
| P2 | Page text in section 7, `pages.css` and `template.html` in `web/pages/` | P1, P3, P4 | P4 links only the finished pages |
| P3 | Link list and starter files in `team/p3/` | P1, P2, P4. Slides use grey boxes marked "screenshot" | `demo_checklist.md` already has a script and Q&A |
| P4 | Saved data on `main`, `mocks/` | P1, P2, P3 | Not applicable |

P4 adds teammates' work in F10. That step is optional for each piece: the site is complete without it. **Inside one person's list:** every P1, P2 and P3 task starts from files already on `main`, so nobody waits for their own earlier PR either. P4's tasks run in order, and P4 merges each one before starting the next.

---

## 6. P1: maps and site facts

**You need:** a browser and a text editor. No coding. **Your folder:** `team/p1/`

Use OpenStreetMap and geojson.io for positions. Do not copy positions from Google Maps, and do not save images from any map site.

### F21: outlines for the first ten sites
**Branch:** `feat/p1-f21-outlines-batch-1`

| drap_id | City | Where to look | Official acres |
|---|---|---|---|
| 22 | Amritsar, Punjab | Bhagtanwala, near Dana Mandi | 25 |
| 15 | Jalandhar, Punjab | Wariana, near Kapurthala Road | 16.25 |
| 77 | Rohtak, Haryana | Bhiwani Road, near Drain No-8 | 18.5 |
| 29 | Nanded, Maharashtra | CIDCO, Waghala | 2.5 |
| 82 | Aligarh, Uttar Pradesh | A2Z Plant, Sasnigate, Mathura Road | 15 |
| 6 | Bhubaneswar, Odisha | Bhuasuni temple, Tulasadeipur | 61.58 |
| 21 | Madurai, Tamil Nadu | Vellakkal, Avaniyapuram | 41 |
| 79 | Raichur, Karnataka | Eklaspur (also written Yakalaspura) | 32 |
| 23 | Gwalior, Madhya Pradesh | Kedarpur, Shivpuri Link Road | 38.18 |
| 33 | Jammu | Kot Bhalwal village | 19.5 |

For each site:
1. Open https://geojson.io and switch to the satellite layer.
2. Search for the place, then look for the dump: a bare grey or brown patch with an uneven surface, trucks or sheds, and dirt tracks leading in.
3. Draw around its edge with the polygon tool. Ten to thirty points is enough. Draw **what you see**. Do not stretch it to match the official acres.
4. Save it as GeoJSON and name it `team/p1/outlines/<drap_id>.geojson`, for example `team/p1/outlines/22.geojson`.
5. Fill that site's row in `team/p1/log_batch_1.csv`: `confidence` is `high`, `medium`, `low` or `not_found`, and `what_i_saw` is one sentence.

**Done when**
- [ ] All ten rows in the log are filled, and each has an outline file or says `not_found`.
- [ ] Each file opens again in geojson.io and shows one shape in the right city.
- [ ] If your shape is less than half or more than double the official acres, the log says so.

### F22: outlines for ten more sites
**Branch:** `feat/p1-f22-outlines-batch-2`. Same steps and checks as F21, but the log is `team/p1/log_batch_2.csv`.

| drap_id | City | Where to look | Official acres |
|---|---|---|---|
| 75 | Ballari (Bellary), Karnataka | Survey 158, near Haraginadoni | 13.5 |
| 72 | Thane, Maharashtra | Khardi village, Diva-Shil Road | 32 |
| 30 | Vasai Virar, Maharashtra | Bhoidapada, Gokhivare, Vasai East | 17 |
| 60 | Mangaluru, Karnataka | Pachanady Main Road, Vamanjoor | 42 |
| 61 | Kakinada, Andhra Pradesh | Port Area dump yard, near the Lorry Transport Office | 15 |
| 47 | Jabalpur, Madhya Pradesh | Kathonda, near the waste-to-energy plant | 16 |
| 46 | Burhanpur, Madhya Pradesh | Mohna Sangam Road, Bohrda village | 11.48 |
| 62 | Srikakulam, Andhra Pradesh | Thandevalasa | 19.35 |
| 5 | Brahmapur, Odisha | Chandania hill, Golaraghunathpur | 20.31 |
| 8 | Bhuj, Gujarat | Nagor Road | 27 |

### F23: a map point for all 81 sites
**Branch:** `feat/p1-f23-coordinates`

`team/p1/coordinates.csv` already lists all 81 sites with their addresses. Fill `lat`, `lon`, `precision` and `note`.
1. Search the address on https://www.openstreetmap.org and centre the map on the place. The web address shows the position, for example `#map=16/28.6246/77.3273` means lat 28.6246, lon 77.3273.
2. `precision` is `site` (you can see the dump), `area` (right village or road) or `city` (only the city found).
3. Use at least four decimals for `site` and `area`.

**Done when**
- [ ] All 81 rows have `lat`, `lon` and `precision`.
- [ ] Every `lat` is between 6 and 38 and every `lon` is between 68 and 98.
- [ ] Belgaum (83), Ozar (52), Thane (72), Udupi (67) and Dharmsala (26) were checked twice. An earlier automatic search got them wrong.

### F24: what a person sees over time, 13 main sites
**Branch:** `feat/p1-f24-visual-check`

This is our human check on the AI. **Do not look at any AI result first.** `team/p1/visual_check.csv` has three rows per site (39 rows).
1. Open https://livingatlas.arcgis.com/wayback/ and go to the site. Its position is in the file.
2. Find one image from about 2018-19, one from about 2021-22, and the newest.
3. Fill `image_date`, `open_waste` (`most`, `some`, `little` or `none` of the site), `mound_visible`, `machines_visible` and `green_cover` (`yes`, `no` or `unsure`), and one sentence in `note`.

Look only. Never save or screenshot these images: their copying terms are not checked.

**Done when**
- [ ] All 39 rows are filled. `unsure` is a good answer.

### F25: who lives next door, 13 main sites
**Branch:** `feat/p1-f25-neighbours`

In `team/p1/neighbours.csv`, use the distance tool on https://www.openstreetmap.org or in geojson.io to fill, in metres from the edge of the dump: `nearest_homes_m`, `nearest_water_m`, `nearest_school_m`, with the names of the water body and the school.

**Done when**
- [ ] All 13 rows are filled. Write `unsure` if the map does not show it.

**Stuck for 45 minutes on any one site:** write `not_found` or `unsure`, say what you tried, and go on.

---

## 7. P2: pages and page designs

**You need:** a browser and a text editor. **Your folder:** `web/pages/`
**Test:** double-click the file. No server and no installs.

**Rules for every page**
- Start each page by copying `web/pages/template.html`. It already has the top bar, the footer and the shared stylesheet `pages.css`.
- Do not edit `pages.css` or `template.html`. Styles for one page go in a `<style>` block inside that page. This keeps your own branches from clashing.
- Plain HTML only. No JavaScript, no frameworks, no web fonts, no images copied from the internet. Simple drawings must be inline SVG that you made.
- The "Map" link goes to `../index.html`, which P4 builds. It will not open yet, and neither will links to pages you have not made. That is fine.
- Short sentences and simple English. Put the main point first.
- Must read well at 360 px wide (a phone) and at 1280 px.
- Never use: fraud, fake, scam, lie, false.

**Colours** are set at the top of `pages.css`. Use the names, for example `color: var(--accent)`: `--ink`, `--muted`, `--paper`, `--card`, `--line`, `--accent`, `--consistent`, `--inconsistent`, `--cannot-tell`.

A verdict is never shown by colour alone. Always write the word, with a symbol: ✓ Consistent, ✕ Inconsistent, ? Cannot tell.

### F31: six text pages
One branch, one PR and one row in `features.csv` per page.

| ID | File | Branch |
|---|---|---|
| F31a | `method.html` | `feat/p2-f31a-method-page` |
| F31b | `limits.html` | `feat/p2-f31b-limits-page` |
| F31c | `verdicts.html` | `feat/p2-f31c-verdicts-page` |
| F31d | `sources.html` | `feat/p2-f31d-sources-page` |
| F31e | `about.html` | `feat/p2-f31e-about-page` |
| F31f | `questions.html` | `feat/p2-f31f-questions-page` |

**Text for `method.html`: "How we check a clean-up claim"**
- Opening: "Officials publish how much old waste has been cleared. We check those numbers against other public records, simple physics and free satellite data."
- One block per check, each with a small drawing, what we compare, and one example:
  - **1. Records.** Do the official papers agree with each other? Example: a running total of waste cleared should never go down.
  - **2. Physics.** Could that much waste fit on that land? Example: waste that would need to be denser than rock means a number is wrong.
  - **3. Land.** Does the ground still look like open dump from space? A trained model compares images from different years.
  - **4. Activity.** Is the ground being worked? Radar sees through cloud and notices when a surface keeps changing.
  - **5. Height.** Did the mound get lower? A NASA laser is compared with a height map from 2011-15.
- Closing: how five checks become one verdict (copy the rule from section 2), and "Checks 3 to 5 run only on some sites."

**Text for `limits.html`: "What we cannot see"**
- We see the surface, not what is buried.
- Bare soil can look like waste. So the land check alone never makes a site Inconsistent.
- Free satellite images show squares of 10 metres. Small changes are missed.
- The laser crosses only some sites, on only some days.
- We cannot weigh waste or say where it went.
- Official numbers may have typing or unit errors. We say so whenever that could explain a result.
- The official figures are a saved copy from 17 December 2026. They may have changed since.

**Text for `verdicts.html`: "How to read a verdict"**
- **✓ Consistent:** the checks we could run fit the claim. It does not prove every tonne.
- **✕ Inconsistent:** at least one check does not fit the claim. It does not say why, and it accuses nobody.
- **? Cannot tell:** there is not enough evidence either way. This is a real answer, not a failure.
- Short glossary: legacy waste, biomining, lakh (100,000), tonne, acre, reclaimed land, outline, dry season.
- "Think we got one wrong?": tell us the site, the number you question and a public document that shows the right one. Write "Contact: to be added".

**Text for `sources.html`: "Where the data comes from"**
- A table with source, what we use it for, and link. Take the rows from `data_sources.md`, and leave out the ones rated "Too Slow or Blocked".
- Credit lines: "Contains modified Copernicus Sentinel data" and "© OpenStreetMap contributors".

**Text for `about.html`: "Why Nabhkanta"**
- "Nabhkanta means a weighbridge in the sky." A weighbridge is the scale that weighs trucks at a dump.
- Why an outside check matters: today the numbers come from the same people whose work is being measured.
- Team No More Hacks: Abhay Hanchate, Lokesh Ture, Parth Patil, Shraddha Pawade. Parallax Hackathon 2026, Open Innovation.

**Text for `questions.html`: "Questions people ask"**
- *Are you accusing anyone?* No. We show where public figures do not fit together, and possible innocent reasons.
- *Why do so many sites say "Cannot tell"?* Satellite checks run on only some sites, and we prefer no answer to a wrong one.
- *How often is this updated?* It is a saved copy, with the date shown on every page.
- *Can a satellite weigh rubbish?* No. It can show whether the surface or the height changed.
- *Is the data secret?* No. Every source is public and linked.
- *My city's number is wrong. What do I do?* Link to `verdicts.html`.

**Done when, for each page**
- [ ] It opens by double-click, with the top bar, footer and shared styles.
- [ ] You can reach every link with the Tab key, and the page still reads well at 200% zoom.
- [ ] No sideways scrolling at 360 px wide.
- [ ] No spelling mistakes and none of the banned words.

### F32: four page designs with sample values
These are still pictures of the product, built in plain HTML. P4 reuses the layout later. Put "Sample values, not real results" at the top of each.

| ID | File | Branch | What it shows |
|---|---|---|---|
| F32a | `design-site-card.html` | `feat/p2-f32a-site-card` | Three cards side by side, one per verdict: site name, state, verdict, one-line reason, waste claimed as cleared (bar and percentage), "Open evidence" button |
| F32b | `design-all-sites.html` | `feat/p2-f32b-all-sites-table` | A table with five rows: site, state, original waste, cleared, verdict, main reason. Turns into stacked cards on a phone |
| F32c | `design-evidence-sheet.html` | `feat/p2-f32c-evidence-sheet` | A one-page A4 sheet: verdict, claim numbers, the five checks with results, innocent explanations, sources, date. Add `@media print` so it prints cleanly on one page |
| F32d | `design-home.html` | `feat/p2-f32d-home` | The top of the home page: one headline, one sentence, three big sample totals (one per verdict), a search box and an empty box marked "map" |

Use made-up names such as "Sample City A". **Never attach a made-up number to a real city.**

**Done when, for each design**
- [ ] The sample label is visible, and the 360 px and 1280 px checks pass. F32c also fits one A4 page in print preview.

**Stuck for 45 minutes:** commit the page as plain text with headings and go on. P4 can style it.

---

## 8. P3: evidence, story and testing

**You need:** a browser, a text editor and PowerPoint or Google Slides. **Your folder:** `team/p3/`

**One rule above all:** never write a number without a link you opened yourself. If you cannot confirm it, write `[NEEDS VERIFICATION]`.

### F41: check every source link
**Branch:** `feat/p3-f41-link-check`

`team/p3/link_check.csv` lists every link in `research_sources.xlsx`. Open each one and fill `opens` (`yes`, `no` or `login`), `matches_title` (`yes` or `no`) and `note`.

**Done when**
- [ ] Every row is filled.

### F42: more official figures for the 13 main sites
**Branch:** `feat/p3-f42-extra-claims`

Main sites, with their `drap_id`: Ghazipur 1, Kodungaiyur 3, Patna (Ramachak Bairiya) 11, Ranchi (Jhiri) 13, Kottayam (Vadavathoor) 14, Bhalswa 16, Jind 25, Mandur 27, Mavallipura 28, Ludhiana (Jamalpur) 32, Bandhwari 34, Mysuru 39, Hubballi 66.

1. Search for each name with words such as "legacy waste", "biomining", "NGT report", "PIB", "lakh tonnes".
2. Use government releases, tribunal reports and city documents. Use a newspaper only when it quotes an official, and say so in `note`.
3. Add one row per figure to `team/p3/extra_claims.csv`:
   - `metric`: `legacy_total_t` (original waste), `remediated_t` (cleared so far) or `reclaimed_acres`
   - `value`: digits only. 1 lakh = 100000, so 57.61 lakh is 5761000
   - `as_of`: the date the figure was true, as `2024-06-30`
   - `quote`: the exact sentence containing the number, with the page number for a PDF

**Done when**
- [ ] Every site has at least one row, or a row with `metric` = `none_found` and what you searched for.

### F43: short stories for the 13 main sites
**Branch:** `feat/p3-f43-site-stories`

In `team/p3/site_stories.csv`, write three or four simple sentences per site: where it is, how old it is, what has happened there (fires, court orders, clean-up start), and who lives nearby. Put your links in `source_1` and `source_2`. Use your own words and do not blame anyone.

**Done when**
- [ ] 13 stories, each under 80 words, each with at least one link you opened.

### F44: slides
**Branch:** `feat/p3-f44-slides`. **File:** `team/p3/slides.pptx`

Ten slides at most: 1 title; 2 the problem; 3 who checks the numbers today; 4 our idea; 5 the five checks; 6 live demo (grey box marked "screenshot"); 7 what we found (grey box marked "final numbers from P4"); 8 what we cannot see; 9 who would use it and what is next; 10 team and sources.

Start from the Round 1 deck in `final_proposal/` so the style matches. Use at most 30 words per slide, and put the source link in the notes of any slide with a number. Follow the deck correction in section 2.

**Done when**
- [ ] The file opens, has ten slides or fewer, and every number has a link in the notes.

### F45: three-minute script and judge questions
**Branch:** `feat/p3-f45-script-and-qa`. **Files:** `team/p3/script.md`, `team/p3/judge_qa.md`

Start from `demo_checklist.md`. The script has a time mark every 30 seconds and one line on what is on screen. Write 20 questions, each with an answer of three sentences or fewer. Include: "Isn't bare ground mistaken for waste?", "How accurate is the AI?" (answer: "P4 fills in the measured number"), "What if the official number is just a typing error?", "Who would use this?", "Has someone built this already?"

**Done when**
- [ ] You read the script aloud and it took 2:40 to 3:00.

### F46: licence wording
**Branch:** `feat/p3-f46-licences`

Fill `team/p3/licences.csv` for the sources listed in it. Find the official terms page of each one, and copy the exact credit line it asks for and the link.

**Done when**
- [ ] Every row has a terms link and a credit line, or `[NEEDS VERIFICATION]`.

### F47: test sheet
**Branch:** `feat/p3-f47-test-sheet`

Write `team/p3/test_sheet.csv` with at least 25 checks that anyone can follow on the finished site: `id,page,what_to_do,what_should_happen,result,note`. Cover the map, search, all three verdicts, a site with no satellite checks, the image slider, the evidence sheet, printing, every link, a phone-sized window, the keyboard, and the internet switched off.

Your task is only to **write** the sheet, so you do not need the finished site. The whole team runs it together at the freeze.

**Done when**
- [ ] 25 or more checks, with `result` left empty.

**Stuck for 45 minutes:** write `[NEEDS VERIFICATION]`, say what you tried, and go on.

---

## 9. P4: the core

Do the rows in order. Each ID is its own branch and PR. Branch names: `feat/p4-<id>-<short-name>`, for example `feat/p4-f01a-drap-ingest`.

**Draft code:** P4's laptop has an uncommitted `pipeline/` folder from the research stage. It is a starting point, not finished work. Review each file against this plan, fix it, and commit it in its own branch. An agent without that folder writes the files from scratch using the descriptions below.

**Set up once:** Python 3.13 with `requests numpy rasterio pyproj scipy scikit-learn lightgbm pillow`. Pin the versions in `pipeline/requirements.txt` in the first branch that needs them.

**For each piece of logic:** put tests in `pipeline/tests/` and run them with `python -m unittest discover pipeline/tests`.

### Data and rules
| ID | Build | Done when |
|---|---|---|
| F01a `drap-ingest` | `pipeline/ingest_drap.py`: read the public dashboard and save a dated snapshot. Never fetch the vehicle-level list | A run saves 81 sites, and the committed snapshot of 17 Dec is unchanged |
| F01b `claims-loader` | `pipeline/claims.py`: snapshot to clean claims. Logs are in kilograms, so divide by 1,000. Give every site a unique slug and a city-level position from `data/reference/city_points.csv` | 81 claims; tests cover missing numbers and kilograms |
| F02 `t1-records` | T1 as in "T1 rules" below | Tests cover each rule, at and just past its limit |
| F03 `t2-physics` | T2 as in "T2 rules" below | Tests cover Nanded (about 23.5 t per cubic metre), a normal site, a missing height, and an opening balance |
| F04a `verdict` | `pipeline/verdict.py`: the rule in section 2 and nothing else | Tests cover every branch, including "T3 alone" and "T4 alone" |
| F04b `export` | `pipeline/export.py` writes `web/data/` exactly as `contracts.md` says. `pipeline/validate.py` checks any data folder against the contract | Validator passes on `mocks/` and `web/data/`, and fails on a broken copy |

**T1 rules**, result `inconsistent` if any is `bad`:
- `bad`: 95% or more of the waste cleared but under half of the acres reclaimed.
- `bad`: 95% or more of the acres reclaimed but under 60% of the waste cleared.
- `bad`: logged output since Oct 2025 is more than 5% above the all-time total, unless the ratio is about 1,000, which is a unit mix-up and only a `warn`.
- `bad`: an earlier official figure for waste cleared or acres reclaimed is more than 2% **above** today's. A running total cannot fall.
- `bad`: two official figures for the original waste differ by more than 10%.
- `warn`: fresh waste logged in while old waste is logged out; no update for over 90 days; mapped outline less than half or more than double the official acres.

**T2 rules:**
- Needed density = waste ÷ (acres × 4,046.86 × height). A full box is the most generous case, so the real need is higher.
- Above 1.7 t per cubic metre: `bad`. From 1.3 to 1.7: `warn`. Height above 70 m: `warn`, probably a wrong unit.
- One day's log above 21,500 t: `bad`, unless it falls within 7 days of the site joining the dashboard. That is an opening balance, so `info`.
- Any missing number: `cannot_tell`.

### Website
| ID | Build | Done when |
|---|---|---|
| F05a `web-shell` | `web/index.html`, `web/css/`, `web/js/`: layout, colours from `web/pages/pages.css`, loading and error states. Reads `data/`, or `mocks/` copied into `web/data/` until F04b is done | Opens with no console errors |
| F05b `map` | India map with 81 pins coloured **and** shaped by verdict. MapLibre is stored in the repo, not loaded from a CDN. With no internet it shows a plain background | All 81 pins show, online and offline |
| F05c `site-page` | Claim numbers, verdict with reason, five check panels that open to show findings, innocent explanations and sources | Works for all three verdicts and for `not_run` |
| F05d `all-sites` | Table with search, verdict filter and sorting, usable on a phone | Filter counts equal the totals in `sites.json` |
| F05e `image-slider` | Two saved images with a drag handle, year buttons, the outline drawn on top, and keyboard support | Works on a phone and by keyboard |
| F05f `evidence-sheet` | One printable A4 page per site, plus a JSON download | Every number on it has a source link |

### Satellite checks
Set every threshold **before** looking at any verdict. If one changes later, write the reason in the PR.

| ID | Build | Done when |
|---|---|---|
| F06a `optical` | `pipeline/sentinel.py`, `pipeline/fetch_all.py`: yearly dry-season images for the 20 outlines. Subtract 1,000 from scenes with processing baseline 04.00 or newer | 9 seasons for 20 sites in `data/cache/` (never committed) |
| F06b `waste-model` | `pipeline/waste_model.py`: LightGBM, scored by leaving out one **whole site** at a time. Saves `web/data/model_card.json` | Gate T3. Report the number whatever it is |
| F06c `t3-land` | Waste-surface acres per year and the T3 result. For each site use the model trained **without that site**, or the score is a cheat | 13 sites have yearly acres with an error range |
| F06d `year-images` | JPGs per site and year, same crop and same colour stretch for every year, about 150 KB each | Images exist for 13 sites, with dates and credit in the JSON |
| F07 `t4-activity` | Sentinel-1 from one repeat orbit, Oct 2025 to Dec 2026 | Gate T4 |
| F08 `t5-height` | Laser against the old height map, from the photon files in `data/raw/laser/` | Gate T5. A pass with fewer than 10 points on site is labelled weak and gives `cannot_tell` |

**T3 result** (draft, fix before F06c): `S0` is the season the work started, or 2018-19 if that is earlier or unknown. `S1` is the latest season. Error = the larger of 10% of the outline and half the gap between the acres at cut-offs 0.4 and 0.6.
- `consistent`: at least 2 acres claimed as reclaimed, and the drop in waste surface is more than the error and at least half the claimed acres.
- `inconsistent`: 95% or more claimed as cleared or reclaimed, but waste surface is still 70% or more of `S0`.
- Otherwise `cannot_tell`. The latest season covers Oct to Dec and the others Nov to Feb, so say this on the page.

**T4 result** (draft): measure how much each pixel's radar signal varies over time. `active_share` is the part of the site above the 95th percentile of the land around it, so about 5% is normal.
- `consistent`: more than 10,000 t logged out since Oct 2025 and `active_share` of 15% or more.
- `inconsistent`: 1 lakh t or more logged out and `active_share` of 5% or less.
- Otherwise `cannot_tell`.

**T5 result:** uses the latest pass with 10 or more points on the site. Compare each pass with the old map, never with another pass.
- `consistent`: 30% or more claimed as cleared, and the surface is lower by more than twice the noise.
- `inconsistent`: 95% or more claimed as cleared, and the surface is **higher** than in 2011-15 by more than twice the noise.
- Otherwise `cannot_tell`. Growth between 2015 and the start of the work is unknown, so "no change" proves nothing.

### Joining and shipping
| ID | Build | Done when |
|---|---|---|
| F10a `add-p1` | Use outlines rated `high` or `medium`, map points and neighbours. Skip anything missing | Validator passes with and without P1's files |
| F10b `add-p2` | Link finished pages in the top bar, and reuse the four designs | Every link works |
| F10c `add-p3` | Use extra claims whose quote P4 has opened and confirmed. Add stories and credit lines | Every new number has a source |
| F11a `deploy` | Put `web/` on a free static host. Ask the repo owner before making anything public | The public address opens on a phone |
| F11b `offline-copy` | Zip of `web/` and a start script. Record a backup video of the demo | Works with Wi-Fi off |
| F12 `final-check` | Run P3's test sheet and `demo_checklist.md`, then fix what fails | No `P0` failures left |

---

## 10. Schedule (IST)

| When | P4 | P1, P2, P3 |
|---|---|---|
| 18 Dec, morning | Merge the three setup PRs: **kickoff**. F01a to F04b | Start your first row |
| 18 Dec, 14:00 | **T3 gate** (the model run needs only saved images) | Keep going |
| 18 Dec, 22:00 | F05a to F05c on real T1 and T2 data | **Checkpoint 1:** push everything you have |
| 19 Dec, 12:00 | **T4 and T5 gates** | Keep going |
| 19 Dec, 18:00 | F10: join all parts | **Checkpoint 2:** every row `Done` or `Blocked` |
| 19 Dec, 22:00 | **Feature freeze:** fixes only | Run the test sheet together |
| 20 Dec, morning | F11 deploy and offline copy, F12 | Rehearse three times |
| 3 hours before submission | **Demo lock:** no more merges | Submit |

If time runs short, cut in this order: T4, P1's outlines on the map, T5, deployment (show the laptop copy). Never cut: verdicts, site page, evidence sheet, offline copy.

## 11. Merging and rescue

- Only P4 merges PRs into `main`. P4 does it at least at every checkpoint. Nobody waits for it.
- Before merging, P4 checks: only the owner's files changed, the checks in the PR were really run, and no secrets or large files.
- **Two open PRs from the same person** may clash in the tracker. P4 keeps both status changes when merging.
- **A bug in a teammate's part:** P4 logs it in `bugs_and_risks.csv`, spends 20 minutes at most on a `fix/p4-<bug-id>-...` branch, then leaves that part out.
- **Stuck with Git:** on GitHub open your folder, choose "Add file", then "Upload files", then "Create a new branch and start a pull request". If that also fails, send P4 a zip of your folder.

## 12. Suggested repos

Checked on 18 Dec. Nothing is installed.

| Repo | Decision | Reason |
|---|---|---|
| openfreemap | **Add** in F05b | Free map background with no key. A plain offline background is the backup |
| maplibre-gl-swipe | **Idea only**, F05e | Two saved images and a slider need no package and work offline |
| DEM_differencing_with_uncertainty | **Method only**, F08 | "Only call a change real if it beats the error". The code is GPL-3.0, so cite the paper and copy no code |
| pygmtsar | Later | Too heavy for two days |
| turf, mapillary-js | Later | Not needed, and mapillary-js needs an access token |
| planetary-computer SDK, pystac-client, titiler | Skip | Our short script already does this without a server |
| maplibre-gl-temporal-control, the-geographies, navara | Skip | Year buttons do the job; no licence; no use for a verdict |

## 13. Main risks

| Risk | Answer |
|---|---|
| A wrong accusation | Neutral words, innocent explanations, a source on every finding |
| The AI looks better than it is | Whole-site testing, and the model card is shown on the site |
| The dashboard changes or goes down | Saved copy of 17 Dec 2026 |
| No internet at the venue | Offline copy and a backup video |
| `main` is not protected on GitHub | Rules in `AGENTS.md`. Only the repo admin can turn on branch protection |

## 14. Still unknown

- Exact submission time, format and judging criteria.
- Who is P1, P2 and P3.
- Whether the public site may be shown before judging.
