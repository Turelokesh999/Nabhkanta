# Nabhkanta build plan

**Repo:** https://github.com/Turelokesh999/Nabhkanta · **Written:** 18 Dec 2026 · **Hard deadline:** 20 Dec 2026
**Approval:** this plan is approved once it is on `main`. Until then, nobody writes feature code.

## 0. Start here (people and AI agents)

1. Ask which person you are working for: **P1, P2, P3 or P4**. Never guess.
2. Read [AGENTS.md](AGENTS.md). Its rules are mandatory.
3. Read sections 1 to 5 here, then **only your own section**: P1 = 6, P2 = 7, P3 = 8, P4 = 9.
4. Open [features.csv](features.csv). Take the first row with your owner name and status `Not Started`, from top to bottom.
5. Pull `main`, make the branch named in your section, do that one task, check it, commit, push, open a PR.
6. Go to the next row. Do not wait for your PR to be merged.

**Kickoff condition:** this plan, the contracts and the starter code in `web/shared/`, `web/list/`, `web/pages/` and `web/tools/` are on `main`. After that, nobody waits for anybody.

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

**Must ship:** T1 and T2 for 81 sites, verdicts, India map, site page, before/after images, evidence sheet per site, list with search, info pages, offline copy.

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
| P1 | `web/list/`, and own rows in `features.csv` and `bugs_and_risks.csv` | everything else |
| P2 | `web/pages/`, and own rows in the two CSV files | everything else |
| P3 | `web/tools/`, and own rows in the two CSV files | everything else |
| P4 | everything else: `pipeline/`, `data/`, `mocks/`, `docs/`, `web/shared/`, the rest of `web/`, root files | `web/list/`, `web/pages/`, `web/tools/`, except on a `fix/` branch (section 11) |

**The two shared CSV files:** rows are grouped by owner, with a `LOCK` row between groups. Never edit, move or delete a `LOCK` row and never sort the file. Git then merges everyone's edits without conflicts (tested on 18 Dec: four branches that each changed every one of their own rows). Edit them in a text editor, not Excel, which can rewrite the whole file.

## 5. Coding jobs for everyone, and nobody waits

The website is made of small **parts**. P1, P2 and P3 each build their own parts, and P4 builds the data, the checks, the map and the AI, then puts the parts on the pages.

| Person | Builds | Folder | Jobs | Section |
|---|---|---|---|---|
| **P1** | The site list: table, filter, totals, state chart, download, search | `web/list/` | 6 | 6 |
| **P2** | Info pages, the site card, the five checks and the evidence sheet | `web/pages/` | 9 | 7 |
| **P3** | Interactive tools: two calculators, the image slider and three charts | `web/tools/` | 6 | 8 |
| **P4** | Data, checks, AI, radar, laser, map, joining and shipping | the rest | 21 | 9 |

**Why nobody waits**
- Every part has its own three files. No two jobs share a file.
- Every part runs on invented sample data in `web/shared/sample-data.js`.
- Every job starts from files already on `main`, so you do not wait for your own earlier PR either. P4's jobs do run in order, and P4 merges each one before the next.
- If a part is late or broken, P4 uses a plain backup version. The site is never blocked.

### How to build a part (P1, P2 and P3)

A part called `totals-bar` has these files:

| File | What you do |
|---|---|
| `totals-bar.js` | **Write your code here.** The function names are already there |
| `totals-bar.css` | Write your styles here. Start every rule with `.totals-bar` |
| `totals-bar.test.html` | Double-click to open it. **Never change the checks** |

1. Double-click the `.test.html` file. It shows red `FAIL` lines, because the part is empty.
2. Read the first `FAIL` line. Write just enough code in the `.js` file to fix it.
3. Save, reload the page, and go to the next line.
4. When it says **"All N checks pass"**, make it look good in the `.css` file.
5. Look at it in a narrow window (360 px) and a wide one (1280 px), and use it with only the keyboard.

**Nothing to install:** you need a browser and a text editor such as VS Code.

**Rules for every part**
- Plain JavaScript and CSS. No frameworks, no libraries, no `import`, no `fetch`.
- A function gets an empty `box`, the data, and draws inside that `box`. Drawing again replaces what was there: use `box.replaceChildren(...)`.
- Never change the data you are given. Copy a list before sorting it: `[...sites]`.
- Never use `innerHTML`. Use `NK.el`, so text from the data can never run as code.
- Names such as `data-sort` in the tables below must be exactly as written. The checks look for them.
- A verdict is always a word with its symbol, never only a colour. `NK.verdict(key)` does this for you.
- Missing numbers are `null`. Show "Not recorded". Never show `null`, `NaN` or a made-up 0.
- Use the shared colours: `var(--ink)`, `--muted`, `--paper`, `--card`, `--line`, `--accent`, `--consistent`, `--inconsistent`, `--cannot-tell`.

**Ready-made helpers** (in `web/shared/helpers.js`, use them but do not edit them)

| Helper | Example |
|---|---|
| `NK.el(tag, properties, ...content)` | `NK.el("button", {type: "button", onclick: run}, "Go")` |
| `NK.svg(tag, properties, ...content)` | `NK.svg("circle", {cx: 5, cy: 5, r: 3})` |
| `NK.tonnes(number)` | `880000` gives `8.80 lakh t`, `null` gives `Not recorded` |
| `NK.percent(part, whole)` | `NK.percent(450000, 500000)` gives `90` |
| `NK.verdict(key)` | `✓ Consistent` in the right colour |
| `NK.VERDICTS` | Label, symbol and CSS name of every verdict |
| `NK.siteUrl(slug)` | `site.html?site=sample-a` |

A small example of the style we use:
```js
NK.hello = function (box, sites) {
  box.replaceChildren(
    NK.el("h2", {}, sites.length + " sites"),
    NK.el("ul", {}, sites.map((s) => NK.el("li", {}, s.label + " ", NK.verdict(s.verdict))))
  );
};
```

**A part is done when**
- [ ] Its test page says "All N checks pass", and that line is pasted into the PR.
- [ ] The checks themselves were not changed (`git diff` shows no `.test.html` file).
- [ ] It works at 360 px without sideways scrolling, at 1280 px, and with the Tab key only.
- [ ] There are no red errors in the browser console (press F12).

**Stuck for 45 minutes:** commit what you have, write the failing check in one of your `Empty` rows in `bugs_and_risks.csv`, set the row in `features.csv` to `Needs Fix`, open the PR, and start the next part. P4 finishes it. A part with some red checks is still useful.

---

## 6. P1: the site list

**Your folder:** `web/list/`. Each row is one branch and one PR.

| ID | Part and branch | What it does | Names the checks look for |
|---|---|---|---|
| F21 | `sites-table`<br>`feat/p1-f21-sites-table` | `NK.sitesTable(box, sites)`. A table: Site, State, Original waste, Cleared, Verdict, Reason. The site name is a link. Clicking a heading sorts small to large, and clicking again reverses it. Missing numbers always stay last | Heading buttons `data-sort="label"`, `"legacy_t"`, `"remediated_t"`, `"verdict"`. Rows in `<tbody>` |
| F22 | `site-filter`<br>`feat/p1-f22-site-filter` | `NK.filterSites(sites, filter)` returns the sites that match. `NK.siteFilter(box, sites, onChange)` draws a search box, a verdict list, a state list, a "Clear" button, and text such as "2 of 4 sites" | `name="text"`, `name="verdict"`, `name="state"`. The first choice in each list has an empty value |
| F23 | `totals-bar`<br>`feat/p1-f23-totals-bar` | `NK.totalsBar(box, totals)`. Three big numbers with their verdicts, "4 sites checked", and one bar split into three | Numbers in `data-verdict="consistent"` and so on. Bar pieces `data-part="consistent"` with `style="width:25%"` |
| F24 | `state-chart`<br>`feat/p1-f24-state-chart` | `NK.countByState(sites)` counts verdicts per state. `NK.stateChart(box, sites)` draws a bar for each state. The state with most sites fills the full width | Rows `data-state="Punjab"`, bar pieces `data-part="..."` with a width in % |
| F25 | `download-csv`<br>`feat/p1-f25-download-csv` | `NK.sitesToCsv(sites)` returns spreadsheet text. `NK.downloadButton(box, sites, fileName)` draws a "Download CSV" button | Save by making a link with `download` set and calling its `click()` |
| F26 | `site-search`<br>`feat/p1-f26-site-search` | `NK.findSites(sites, text, max)` finds names, best matches first. `NK.siteSearch(box, sites, onPick)` draws a search box with up to 5 suggestions | Suggestions are `<button>`. With no match it says "No site found" |

**Tips**
- F21: keep which column is sorted in a variable, and draw the whole table again after each click.
- F22: write `filterSites` first. Six checks need only that one.
- F23 and F24: width = part ÷ whole × 100. Check for a whole of 0 first.
- F25: search for "JavaScript Blob download" for the saving step.

---

## 7. P2: pages, card, checks and evidence sheet

**Your folder:** `web/pages/`. Each row is one branch and one PR.

### Parts with test pages

| ID | Part and branch | What it does | Names the checks look for |
|---|---|---|---|
| F32 | `site-card`<br>`feat/p2-f32-site-card` | `NK.siteCard(box, site)`. Name, state, verdict, reason, claimed share with a bar, and an "Open evidence" link | The filled bar is `data-bar` with a width in %, never above 100% |
| F33 | `checks-panel`<br>`feat/p2-f33-checks-panel` | `NK.checksPanel(box, checks)`. One `<details>` per check. Closed: code, name, result and headline in the `<summary>`. Open: question, findings, "Possible innocent reasons", and source | `<details data-check="records">`. Show the reasons heading only when there are reasons |
| F34 | `evidence-sheet`<br>`feat/p2-f34-evidence-sheet` | `NK.evidenceSheet(box, site)`. One A4 page: name, verdict, reason, official numbers, five checks, innocent reasons, sources, date, and a "Print" button | Each check `data-check="..."`. If `site.is_sample` is true, show "Sample values, not real results". End with: "It does not say why, and accuses nobody." |

**Extra for F34:** open print preview. It must fit on one A4 page, without the Print button. Use `@media print` in your CSS file.

### F31: six info pages
Start each page by copying `web/pages/template.html`. Do not edit the template itself. Styles for one page go in its own `<style>` block. No JavaScript on these pages. Drawings must be inline SVG that you made.

| ID | File | Branch |
|---|---|---|
| F31a | `method.html` | `feat/p2-f31a-method-page` |
| F31b | `limits.html` | `feat/p2-f31b-limits-page` |
| F31c | `verdicts.html` | `feat/p2-f31c-verdicts-page` |
| F31d | `sources.html` | `feat/p2-f31d-sources-page` |
| F31e | `about.html` | `feat/p2-f31e-about-page` |
| F31f | `questions.html` | `feat/p2-f31f-questions-page` |

The "Map" link and links to pages you have not made yet will not open. That is fine.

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

**A page is done when**
- [ ] It opens by double-click, with the top bar, footer and shared styles.
- [ ] You can reach every link with the Tab key, and it reads well at 200% zoom and at 360 px wide.
- [ ] No spelling mistakes, and none of these words about a site: fraud, fake, scam, lie, false.

---

## 8. P3: interactive tools and charts

**Your folder:** `web/tools/`. Each row is one branch and one PR.

| ID | Part and branch | What it does | Names the checks look for |
|---|---|---|---|
| F41 | `fit-calculator`<br>`feat/p3-f41-fit-calculator` | `NK.neededDensity(tonnes, acres, height)` and `NK.fitCalculator(box, start)`. Three number boxes. The answer changes while typing: above 2.65 "Denser than solid rock", above 1.7 "Denser than landfill waste", above 1.3 "Only if the waste is unusually dense", otherwise "It could fit" | `name="tonnes"`, `"acres"`, `"height"`. Bad input says "Enter all three numbers". Show two decimals |
| F42 | `truck-calculator`<br>`feat/p3-f42-truck-calculator` | `NK.secondsPerTruck(tonnesPerDay, truckTonnes)` and `NK.truckCalculator(box, start)`. "26,300 trucks a day: one every 3.3 seconds" | `name="tonnes"`, `"truck"`. Under 120 seconds show seconds, otherwise minutes, with one decimal. Bad input says "Enter both numbers" |
| F43 | `image-slider`<br>`feat/p3-f43-image-slider` | `NK.imageSlider(box, years, base)`. Two satellite images on top of each other, with a handle to compare them, and two year lists | First `<img>` is the left year, on top, marked `data-top`. Cut it with `clip-path: inset(0 50% 0 0)`. Handle: `<input type="range">` from 0 to 100 |
| F44 | `waste-chart`<br>`feat/p3-f44-waste-chart` | `NK.wasteChart(box, years)`. An SVG line of waste acres by season, with the low-high range shaded, and one sentence: "18 acres in 2018-19, 4 acres in 2026-27" | `<circle>` for each number, line `data-line`, range `data-range`. `role="img"` and `aria-label` on the `<svg>` |
| F45 | `height-chart`<br>`feat/p3-f45-height-chart` | `NK.heightChart(box, pass)`. Two SVG lines, the old height (2011-15) and the laser height, with the on-site part shaded, and one sentence on how much lower or higher. If the change is under twice the error: "No clear change" | `<polyline data-line="old">`, `<polyline data-line="new">`, shading `data-site`. Points are written `x,y` with spaces between them. "Weak evidence" when `pass.weak` is true |
| F46 | `model-card`<br>`feat/p3-f46-model-card` | `NK.modelCard(box, card)`. Two bars, our AI and a simple index, what the score means, and the known limits | Bars `data-bar` with a width in %. `null` scores say "Not measured yet". A failed gate says "did not pass our own test" |

**Tips**
- F41 and F42: write the maths function first, then the boxes. Use the `input` event.
- F43: start with one image, then add the second on top, then the handle.
- F44 and F45: in SVG, y grows **downwards**, so a bigger number needs a smaller y. Draw on a 600 × 240 canvas with `viewBox`, so it fits any screen.
- F45: the old and new lines share one scale. Find the smallest and biggest height of both first.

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
P1, P2 and P3 build the parts. P4 builds the frame and plugs them in.

| ID | Build | Done when |
|---|---|---|
| F05a `web-shell` | `index.html` (map, totals, search), `list.html` (table, filter, chart, download), `site.html?site=<slug>`, all in `web/`. (`try.html` with the calculators was dropped on 18 Dec). `web/js/app.js` loads `data/` and calls the parts through one function, `NK.use(name, box, ...data)`, which catches errors and hides a missing part. Until F04b is done, copy `mocks/` into `web/data/` | Every page opens with no console errors, with all parts empty and with all parts finished |
| F05b `map` | India map with 81 pins coloured **and** shaped by verdict. MapLibre is stored in the repo, not loaded from a CDN. With no internet it shows a plain background | All 81 pins show, online and offline |
| F05c `site-page` | One site: claim numbers, verdict, reason, then the parts for checks, images, charts and evidence sheet. Outline drawn on the images. JSON download | Works for all three verdicts, for `not_run`, and for an unknown slug |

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
**Backups:** P4's laptop has a plain working version of all 15 parts in `data/cache/backup_parts/` (not in git). At checkpoint 2, any part that is still missing or broken is replaced with its backup. Do not spend time repairing first.

| ID | Build | Done when |
|---|---|---|
| F10a `add-list` | Merge and plug in P1's parts | `web/shared/all-tests.html` is green for P1, and it works with all 81 real sites |
| F10b `add-pages` | Plug in P2's parts and link the finished pages. Check the licence credit lines of the satellite and map data | Every link works, and the evidence sheet prints on one page for three real sites |
| F10c `add-tools` | Plug in P3's parts | Green for P3, and the charts work with real Bhalswa and Ghazipur data |
| F11a `deploy` | Put `web/` on a free static host. Ask the repo owner before making anything public | The public address opens on a phone |
| F11b `offline-copy` | Zip of `web/` and a start script. Record a backup video of the demo | Works with Wi-Fi off |
| F12 `final-check` | Run `demo_checklist.md` and `web/shared/all-tests.html`, then fix what fails | No `P0` failures left |

---

## 10. Schedule (IST)

| When | P4 | P1, P2, P3 |
|---|---|---|
| 18 Dec, morning | Merge the setup PRs: **kickoff**. F01a to F04b | Set up, then start your first row |
| 18 Dec, 14:00 | **T3 gate** (the model run needs only saved images) | Keep going |
| 18 Dec, 22:00 | F05a to F05c on real T1 and T2 data | **Checkpoint 1:** at least two parts each in PRs |
| 19 Dec, 12:00 | **T4 and T5 gates** | Keep going |
| 19 Dec, 18:00 | F10: join all parts, use backups for missing ones | **Checkpoint 2:** every row `Done` or `Needs Fix` |
| 19 Dec, 22:00 | **Feature freeze:** fixes only | Test the whole site together, using `demo_checklist.md` |
| 20 Dec, morning | F11 deploy and offline copy, F12 | Rehearse three times |
| 3 hours before submission | **Demo lock:** no more merges | Submit |

If time runs short, cut in this order: T4, state chart and calculators, T5, deployment (show the laptop copy). Never cut: verdicts, site page, evidence sheet, offline copy.

## 11. Merging and rescue

- Only P4 merges PRs into `main`. P4 does it at least at every checkpoint. Nobody waits for it.
- Before merging, P4 checks three things: only the owner's files changed, no `.test.html` file changed, and `web/shared/all-tests.html` shows that part as green. This needs no AI and takes a minute.
- **Two open PRs from the same person** may clash in the tracker. P4 keeps both status changes when merging.
- **A bug in a teammate's part:** send the owner the red check first. If it is still broken at checkpoint 2, use the backup part. P4 spends 20 minutes at most on a `fix/p4-<bug-id>-...` branch.
- **Stuck with Git:** on GitHub open your folder, choose "Add file", then "Upload files", then "Create a new branch and start a pull request". If that also fails, send P4 a zip of your folder.

## 12. Suggested repos

Checked on 18 Dec. Nothing is installed.

| Repo | Decision | Reason |
|---|---|---|
| openfreemap | **Add** in F05b | Free map background with no key. A plain offline background is the backup |
| maplibre-gl-swipe | **Idea only**, F43 | Two saved images and a slider need no package and work offline |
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
- Slides and the spoken script are left out of this plan. `demo_checklist.md` has a first script, and the team prepares the talk after the feature freeze.
- Whether the public site may be shown before judging.
