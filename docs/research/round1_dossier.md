# Nabhkanta, Explained Simply

*An independent check on India's garbage-mountain clean-up*

All research was accessed on **11 December 2026**. Every number has a source tag like `[S3]`; the list is at the end. Each statement is also labelled:

| Label | Meaning |
|---|---|
| **Observed** | We saw it in an official document, dataset or article this session |
| **Derived** | We calculated it from observed numbers (formula shown) |
| **Assumed** | A working assumption, stated so anyone can challenge it |
| **Opinion** | Our judgement |

---

## 1. The problem in one minute

For decades, Indian cities dumped garbage on open land. Over time these dumps became **garbage mountains**. Delhi's Ghazipur dump was about **65 metres tall**, roughly a 20-storey building (Observed [S19]).

The government is now paying cities to clean these mountains up. Machines dig the old waste, sieve it, and send the pieces away. Soil-like material fills low land, plastic goes to cement kilns as fuel, and rubble goes to road-building. This is called **biomining** or **legacy waste remediation**.

**The catch:** cities are paid per tonne, and progress is reported by the city or its contractor. Nobody outside the system checks whether the reported tonnes really left the site.

> Think of a student who marks their own exam and gets paid per correct answer. Even if most students are honest, you would want someone to check a sample.

**Nabhkanta** is that checker. It uses free satellite images and the government's own published numbers to ask, site by site: *"Does what was reported match what we can see?"*

**Why the name?**

- *Nabh* means **sky** and *kanta* is the everyday Hindi word for a **weighbridge**, as in *dharam kanta*, the public weighbridge that buyer and seller both trust.
- Dumping grounds already use weighbridges to fight fraud. In 2016, Ghaziabad installed two at its dumping ground so trucks could not be weighed twice to claim extra diesel (Observed [S60]).
- Nabhkanta is a public weighbridge in the sky: nobody on the site controls it, and anyone can read it.

> **How this document is organised:** Part 1 (Sections 1–10) explains the idea simply. **Part 2 (Sections 11–18) is the full reference**: every term, every rule, how clean-ups are measured and paid, what is inside a dump, every documented failure, how our own method could fail, and what this research changed.

---

## 2. What exactly is happening, and who is affected?

### What is happening

- In 2021, India identified **2,476 dumpsites** holding old ("legacy") waste (Observed [S2]).
- The national programme, Swachh Bharat Mission-Urban 2.0, pays cities based on a cost estimate of **₹550 per tonne** (Observed [S1]).
- In November 2025 the government launched an accelerator, **DRAP**, for the **214 biggest sites**, which hold about 80% of the remaining waste (Observed [S2][S3]).
- The target was **"Zero Dumpsites" by September/October 2026.** It was missed and moved to **December 2027** (Observed [S1][S3][S10]).

### How progress is measured today

- Cities upload daily tonnage to a government portal through a **mobile app** or a computer link (API) (Observed [S1]).
- Of the 81 sites whose daily data feeds the public DRAP dashboard, **79 use the manual app and only 2 use an API** (Observed, from the dashboard's own export [S7]).
- The city Commissioner certifies how much waste is left (Observed [S1]).

### Who is affected

| Who | How |
|---|---|
| **People living next to dumps** | Smoke from fires, methane, bad air, polluted groundwater, mosquitoes and dogs (Observed: named by the government itself [S3]) |
| **Taxpayers** | ₹4,206 crore of central money committed to this work (Observed [S5]) |
| **Honest cities** | Their real progress looks the same as exaggerated progress |
| **Courts (NGT) and auditors (CAG)** | They have to rebuild the arithmetic by hand, case by case |
| **The climate** | Dumps release methane, a strong greenhouse gas |

**What we could not find:** an official count of how many people live next to dumpsites. We don't make one up.

---

## 3. How serious is it? (verified numbers)

### The size of the job

| Number | Meaning | Label |
|---|---|---|
| **2,607** dumpsites | National count on the official dashboard, Nov 2026 | Observed [S10] |
| **3,135 lakh tonnes** (~31 crore t) | Total legacy waste on the dashboard | Observed [S10] |
| **1,139 lakh tonnes** on **4,632 acres** | Still not cleaned | Observed [S10] |
| **≈ ₹6,265 crore** | Value of the remaining work at ₹550/tonne (1,139 lakh × ₹550) | Derived |
| **6.57 crore tonnes** | Reported remediated at the 210 DRAP sites | Observed [S7] |
| **≈ ₹3,612 crore** | Value of those DRAP claims at ₹550/tonne | Derived |

### Signs that the numbers need checking

**1. The same year, two different answers.**

- A government press release in January 2026 said **183 lakh tonnes** were remediated in 2025 (Observed [S3]).
- Another release in September 2026 said **366 lakh tonnes** for the same year (Observed [S4]).
- That is exactly **double** (Derived).

**2. The garbage pile "grew" on paper.**

- The national total was about **25 crore tonnes** in January 2026 (Observed [S3]).
- By November 2026 it was **31.35 crore tonnes** (Observed [S10]).
- That is **+25%** in ten months (Derived).
- New sites were added (2,479 → 2,607), but site count rose only about 5% (Derived).

**3. In Delhi, the waste left to clean went *up* after nine months of cleaning.**

| Date | Waste still to clean at Delhi's 2 DRAP sites | Source |
|---|---|---|
| 17 March 2026 | **37.97 lakh tonnes** | Parliament answer, data.gov.in (Observed [S8]) |
| 11 December 2026 | **82.07 lakh tonnes** (234.17 total − 152.10 remediated) | DRAP dashboard (Observed [S7]; Derived) |

Possible honest explanations include new surveys, fresh waste being counted as old, or changed site definitions. **From public data, no one can tell which.** (Opinion)

**4. One dumpsite, two official records.** For Ghazipur in Delhi:

- A pollution board report to the Green Tribunal said **140 lakh tonnes** originally, with **57.61 lakh tonnes** cleaned by June 2024 (Observed [S19]).
- The DRAP dashboard today says **111.83 lakh tonnes** originally and **46.03 lakh tonnes** cleaned (Observed [S7]).
- The newer record shows *less* cleaned than the 2024 one.

**5. Money paid for work not finished.**

- In **Puducherry**, government auditors (CAG) found a contractor was paid **₹12.27 crore** for "processing" 2.24 lakh tonnes, but only **77,916 tonnes** had actually left the site. The auditors called **₹6.27 crore** an undue benefit (Observed, as reported by The Hindu [S16]).
- In **Uttar Pradesh**, CAG reportedly found a Lucknow contractor paid **₹5.28 crore** during a **409-day plant shutdown**. It also found **~90%** of audited towns had no weighbridge to weigh waste (Observed, as reported [S17]).

**6. The government's own pollution board warns about weighing.** CPCB guidelines say:

> "Weighment of heaps is difficult and problematic as payment would be collected for heavy fractions, leaving behind the more pollution-prone lighter fractions."

They recommend drone surveys at stages instead (Observed [S18]).

**7. Courts are already doing this maths by hand.**

- In December 2026, the Green Tribunal's adviser called Karnataka's deadline **"arithmetically unattainable"**: the state would need to work 4.5× faster than its best pace (Observed [S13]).
- In Coimbatore, the tribunal noted the city's figures were disputed as **inconsistent with CPCB's** (Observed [S12]).

**8. Waste may be moved, not removed.**

- A community worker near Bhalswa told ThePrint: *"waste is being picked up from one place and dumped somewhere else."*
- The same report says a reclaimed 5-acre patch planted with bamboo is now under a fresh garbage mound **about 30 feet high** (Observed, as reported [S11]).

### Harm beyond money

- A satellite group measured about **4,100 kg of methane per hour** (Feb 2025) and **5,000 kg/hour** (Apr 2026) from waste sites around Mumbai (Observed [S21]).
- Ghazipur caught fire in April 2024, which led to a tribunal case (Observed [S19]).

---

## 4. Why existing solutions are not enough

| What exists | Good at | Missing |
|---|---|---|
| **Government portal and app** (trucks tracked by GPS, RFID, cameras; weighbridges "wherever possible") [S1][S5] | Recording activity | The data comes from the people being paid, so it is **not independent** |
| **Drone surveys** (recommended by CPCB) [S18] | Very accurate volume | Paid by the city, done site by site, **not published**, no national picture |
| **CAG audits** [S16][S17] | Finding overpayment | Come **years later** and look at samples only |
| **Green Tribunal cases** [S12][S13] | Pressure and orders | Manual and slow; start only after complaints |
| **University satellite studies** [S22][S23] | Measuring dump height and volume | One-off snapshots; **never compared against official per-site claims**; no public tool |
| **Methane satellites** [S21] | Measuring gas | Don't tell you whether the clean-up happened |

**In short:** plenty of tools *measure dumps*. None of them *audits the claims*. (Opinion, supported by the searches in Section 8.)

---

## 5. What exactly are we building?

**Nabhkanta** is a public website plus a back-end engine. For every dumpsite it shows a **site card**:

```text
┌──────────────────────────────────────────────────────────────┐
│ SITE: Ghazipur, Delhi                         Updated: weekly │
├──────────────────────────────────────────────────────────────┤
│ CLAIMED   Legacy 111.83 lakh t · Remediated 46.03 lakh t      │
│ OTHER OFFICIAL RECORDS  CPCB (Jun 2024): 140 / 57.61 lakh t   │
├──────────────────────────────────────────────────────────────┤
│ T1 Records agree?        ✗ Conflict (2 sources differ)        │
│ T2 Machines could do it? ✓ Within reported capacity           │
│ T3 Land actually cleared? [Sentinel-2 area curve]  ± error    │
│ T4 Digging seen? Re-dumping? [radar activity days]            │
│ T5 Volume possible?      "Only if density ≥1.29 t/m³ or …"    │
├──────────────────────────────────────────────────────────────┤
│ VERDICT: INCONSISTENT on records · ask for drone survey       │
│ [Download evidence pack]  [Method]  [City's reply]            │
└──────────────────────────────────────────────────────────────┘
```

*The card above is an illustrative mock-up built from real numbers [S7][S19]. T3 and T4 results don't exist yet; they are what the prototype will produce.*

### Three kinds of verdict, never an accusation

| Verdict | Meaning |
|---|---|
| **Consistent** | What's claimed fits what we can see |
| **Inconsistent** | What's claimed falls outside what we can see, even after allowing for error |
| **Cannot tell** | Site too small, too cloudy, or the data is missing. **We say why.** |

---

## 6. How it works, step by step

### The big picture

```mermaid
flowchart LR
  A["1. Collect official claims<br/>(dashboard, Parliament, press releases, court filings)"] --> B["2. Build a claim history<br/>for each site"]
  B --> C["3. Check claims vs claims<br/>(T1 records, T2 machine capacity)"]
  D["4. Get free satellite images<br/>(optical every 5 days, radar every 6 days)"] --> E["5. Measure what changed<br/>(area, digging, new dumping)"]
  C --> F["6. Compare claim with evidence,<br/>allowing for error"]
  E --> F
  F --> G["7. Verdict + evidence pack<br/>+ 'send a drone here' list"]
```

### Step by step, with a practical example

**Step 1: Collect the claims.**

- We download the official DRAP site list every week. This already works: we downloaded it on 11 Dec 2026 and got 81 sites with columns for legacy waste, fresh waste, remediated and pending (Observed [S7]).
- We add state tables from Parliament answers on data.gov.in (Observed [S8][S9]).
- We add numbers from press releases, Green Tribunal filings and CAG reports. An AI tool helps pull numbers out of these PDFs, and a person checks each one against the page it came from.

**Step 2: Keep a history.** Every number is stored with its date and source. If a city's "total waste" quietly changes from 158 to 234 lakh tonnes, Nabhkanta notices.

**Step 3: Test 1, do the records agree?**

- *Example:* Delhi's pending waste was 37.97 lakh t in March 2026 and 82.07 lakh t in December 2026.
- Nabhkanta flags **"records conflict"** and lists the possible reasons: re-survey, fresh waste added, or site change. It asks the city which one applies.

**Step 4: Test 2, could the machines do it?** If a site reports clearing more tonnes per day than its machines can handle, the claim is impossible.

- *Example (Ghazipur):* 27 sieving machines rated 500 tonnes/day give a maximum of 13,500 t/day. Inspectors saw 2,000–3,000 t/day in 2024 (Observed [S19]).
- Reported 2026 clearance works out to ≈5,437 t/day (16.53 lakh t over 304 days; Derived from a press-reported figure [S15]).
- **Result:** possible, but double the 2024 pace. Worth checking whether more machines arrived.

**Step 5: Test 3, did the land really change?**

- The European **Sentinel-2** satellite photographs every place every 5 days at 10-metre detail, for free (Observed [S28]).
- Nabhkanta sorts each 10 m square into *exposed waste*, *processed pile*, *bare soil*, *green* or *built*, and tracks the area of each over time.
- *Why this matters:* in Puducherry, waste was "processed" but **not removed** [S16]. Processed piles still sitting on site would show up here.

**Step 6: Test 4, was anyone digging, and is waste coming back?**

- Radar satellites (**Sentinel-1C/1D**, every 6 days; **NISAR**, every 12 days) see through clouds and work at night (Observed [S31][S32]).
- When the ground is being dug, the radar "fingerprint" of a spot changes between passes. This lets us count **digging days**.
- Nabhkanta also watches the land **within 5 km** of each site for *new* waste piles, which catches waste that was **moved, not removed** (the Bhalswa allegation [S11]).

**Step 7: Test 5, is the volume even possible?** (big sites only)

*Example (Ghazipur):* 140 lakh tonnes on ~70 acres with a 65 m peak [S19].

- At 1 tonne per cubic metre (the standard rule of thumb [S20]), the pile would need an *average* depth of **49 m**, which is 76% of its peak (Derived).
- Real mounds have sloping sides. With a 1-up-2-across slope (Assumed), the pile holds only ~109 lakh tonnes at that density (Derived).
- So the official figure is possible **only if** the waste is denser (≥1.29 t/m³), extends below ground, or covers more land.
- Nabhkanta prints exactly these conditions instead of a yes/no.

**Step 8: Verdict and evidence pack.**

- Each site gets **Consistent / Inconsistent / Cannot tell**.
- Each site also gets a downloadable pack: satellite image IDs, dates, the maths, and the code version.
- Inconsistent and "cannot tell" sites go on a **drone triage list**, so the city or auditor knows where an expensive ground survey is worth it.

### Who does what, in one cycle

```mermaid
sequenceDiagram
  participant Gov as Official sources
  participant T as Nabhkanta
  participant Sat as Free satellites
  participant A as Auditor / Court / Public
  Gov->>T: New claims (weekly)
  Sat->>T: New images (every 5–12 days)
  T->>T: Run tests T1–T5
  T->>A: Site cards + evidence packs
  A->>Gov: Ask questions / order drone survey
  Gov-->>T: Drone results improve the model
```

---

## 7. What technologies are used, and why

| Technology | Plain meaning | Why we need it |
|---|---|---|
| **Sentinel-2** (EU) [S28] | Free colour + infrared photos, 10 m detail, every 5 days | See whether land changed from waste to bare, green or built |
| **Dynamic World** (Google/WRI) [S27] | A ready-made AI map of land cover from Sentinel-2 | Saves work, but it has **no "waste" class** (Observed [S27]), so… |
| **Our small AI classifier** | A lightweight model (gradient boosting) trained on hand-labelled pixels from 20 sites | …it adds the missing *waste* and *processed pile* classes. This is the main place AI is truly needed. |
| **Sentinel-1C/1D radar** [S32] | Radar that sees through cloud; back to a 6-day repeat since June 2026 | Detect digging and dumping during the monsoon |
| **NISAR radar** (NASA-ISRO) [S31] | A new long-wave radar satellite; checked, validated data free since 6 Nov 2026 | A second, independent radar view. Its usefulness here is **still to be tested** (Assumed). |
| **ASF HyP3** [S34] | Free cloud service that does heavy radar processing | 8,000 free credits a month; 210 sites need about 1,050 (Derived) |
| **ICESat-2 laser** [S33] | A NASA satellite that measures exact ground height along thin lines | Gives true height where a line happens to cross a big dump |
| **Paid high-resolution stereo images** [S26] | Very sharp 3-D photos (≈25 cm height error in a 2026 test) | **Only** for sites already flagged, to keep costs low |
| **AI document reader** | Pulls numbers from government PDFs | Claims are scattered across PDFs and press releases; a human checks every number |
| **Google Earth Engine → Copernicus Data Space** [S29][S30] | Free cloud platforms for satellite data | Earth Engine is free for research (prototype). Paid government work needs a licence, so production moves to the free EU platform. |

### Technologies we deliberately do **not** use

- **IoT sensors and Edge AI.** Cities already have GPS, RFID, cameras and weighbridges. Nabhkanta's value is being **independent** of anything installed on site, so adding our own sensors would bring back the problem we are fixing. (Opinion)
- **Blockchain.** Signed evidence packs with file fingerprints (hashes) give tamper-evidence without it. (Opinion)

---

## 8. What makes Nabhkanta different

### What we checked to see whether this already exists

| Where we looked | What we found |
|---|---|
| Scientific papers (DOIs verified) | Studies measure dump height and volume: 80 Indian sites in 2025 [S22]; 15 sites over 20 years [S23]. **None checks official per-site claims over time.** |
| GitHub (7 searches) | Dump-detection projects exist; *Aravalli Watch* creates dated satellite evidence of illegal dumping [S35]. **None reconciles government claims.** |
| Patents (USPTO search; Google Patents by number) | A Chinese patent measures construction-debris volume with satellite + drone (CN108288059A). A Caltech US patent maps damage from radar changes (US9207318B2, US-only). **No claim-audit patent found.** [S36] |
| Government | Official monitoring is described as an IT module, weighbridges, GPS/RFID and field visits [S1][S5]. **No satellite check mentioned.** |

### The five differences

1. **We audit the claims, not just the dump.** Nabhkanta's core is a history of what officials *said*, tested against itself and against physics. (Opinion)
2. **We admit what we can't see.** "Cannot tell", with a reason, is a normal result.
3. **We catch "processed but not removed"**, the exact problem CAG found [S16].
4. **We watch the neighbourhood** for waste that was moved, not removed [S11].
5. **We help auditors, we don't replace them.** Nabhkanta points to where a drone survey is worth paying for, which is CPCB's own recommended method [S18].

**Honest note:** the satellite methods themselves are not new. The novelty is in combining them into a claim audit that runs across the whole programme and states its error. (Opinion)

---

## 9. Benefits, limitations, and future scope

### Expected benefits

| For | Benefit |
|---|---|
| Ministry and states | Check claims before releasing ₹550/tonne payments; spot stalled sites early |
| Green Tribunal and amicus | Ready-made arithmetic and dated satellite evidence |
| CAG | Choose which sites to audit first |
| Residents and journalists | See whether "their" dump is really going; get alerts if waste reappears |
| Honest cities | Independent proof of real progress |

### Targets for the pilot (Opinion, to be measured)

- A records-and-capacity verdict (T1 + T2) for **every** DRAP site within 4 weeks.
- A land-change verdict (T3) for **at least 60%** of the 210 DRAP sites, each with its error stated.
- At least **one** court, auditor or state department uses a Nabhkanta evidence pack.

### Limitations, stated plainly

1. **Satellites see only the surface.** Waste buried below ground level is invisible (Observed: the official toolkit warns about this [S20]).
2. **Small sites are hard.** A 2-hectare site is only 200 Sentinel-2 squares (Derived). Many small sites will be "cannot tell".
3. **Monsoon clouds** block optical images for months. Radar helps but gives less detail.
4. **Volume is the weakest test.** There is no good free height map after 2022 besides thin ICESat-2 lines. Older research found radar-made height maps unreliable in some terrain [S24].
5. **Official records may have innocent explanations.** Nabhkanta must ask before it concludes.
6. **We have not yet spoken to any buyer.** Demand is assumed, not proven.
7. **Some evidence is second-hand.** We read the CAG findings through newspaper reports, not the CAG reports themselves. The SBM GIS dashboard blocked our crawler.

### When we would stop

We stop if any of these hold:

- Land-change results agree with careful manual checks on **less than 80%** of 20 test sites.
- **More than 70%** of DRAP sites come out "cannot tell".
- The government already publishes an equivalent satellite audit.

### Future scope

- **All 2,607 dumpsites.** Radar processing beyond the free tier costs roughly **$250 a month** at national scale (Derived [S34]).
- **The same engine for other "paid on paper" programmes:** sand and mineral mining, tree-plantation claims, pond and canal works.
- **Methane layer:** add public methane-plume data [S21] to show the climate benefit of real clean-up.
- **City self-certification:** honest cities could opt in for Nabhkanta verification as a badge.
- **Research output:** a public benchmark of "how much of India's clean-up can open satellite data actually verify, and at what accuracy". This is publishable even if the answer is "less than we hoped".

---

## 10. What changed from the original idea, and why

The original idea doc (Nov 2026) proposed three tests: mass balance, reclaimed area, and activity. After independent research we made these changes:

| Change | Why (evidence) |
|---|---|
| **Added T1, a claims-vs-claims check, as the first test** | Public records already contradict each other (183 vs 366 lakh t; Delhi pending doubling) [S3][S4][S7][S8]. It needs no satellites and works on all 2,607 sites. |
| **Added T2, a machine-capacity check** | The Green Tribunal's adviser already uses this reasoning ("arithmetically unattainable") [S13]. CPCB publishes machine counts [S19]. |
| **Added the "processed ≠ removed" stockpile check** | CAG Puducherry finding [S16] |
| **Added the displacement watch (5 km)** | Bhalswa allegation of waste being shifted [S11] |
| **Updated satellites** | Sentinel-1's 6-day repeat restored 24 Jun 2026 [S32]; NISAR validated data public 6 Nov 2026 [S31] |
| **Moved production off Google Earth Engine** | Earth Engine is free only for non-paid use [S29] |
| **Confirmed the claims data is downloadable** | The original doc's Week-1 risk is cleared: export pulled, 81 sites [S7] |
| **Reframed the timing** | The deadline was missed and moved to Dec 2027 [S10], so the biggest wave of "completed" claims is still ahead |
| **Dropped the unverified market-size figure** | Low-confidence source; replaced with money-at-stake from official numbers |

### Open questions for the team

- **Which hackathon, and what is its judging rubric?** The deck is written for a general innovation and impact rubric. Share the rubric and we'll re-weight the slides.
- Does MoHUA run any internal satellite check? Ask by RTI or email before the final round.
- Can two cities share one drone survey each, to use as ground truth?

---

# Part 2: The complete reference

Part 2 is the result of a second, deeper research pass, also on 11 Dec 2026. Its aim is that the team knows **every term, every rule, every measurement practice and every documented failure** that a judge, auditor or city official could raise. New sources run from [S37] onward.

---

## 11. Every term you need (glossary)

### 11.1 Waste and site terms

| Term | Plain meaning | Source |
|---|---|---|
| **Legacy waste** | Old garbage that has sat on a dump for years. The SWM Rules 2026 use it without a numeric age; Chennai's commissioner said only waste **at least a year old** can be biomined. | [S37]; [S46] |
| **Dumpsite** | "Land utilised by local body for disposal of solid waste without following the principles of sanitary land filling" (official definition) | Rule 3(1)(t) [S37] |
| **Sanitary landfill (SLF)** | An *engineered* pit with a liner, leachate collection, gas control and daily cover. Only processing leftovers and inert waste are allowed in. | Rule 3(1)(zo) [S37] |
| **Garbage vulnerable point** | A spot where garbage is routinely dumped illegally. Councils must map these along with dumpsites. | Rule 15(1) [S37] |
| **Fresh waste** | Today's garbage. It must **not** be dumped on a site where biomining is under way. | Rule 15(7) [S37] |
| **Leachate** | "The liquid that seeps through solid waste" and carries dissolved pollutants. It contaminates groundwater. | Rule 3(1)(zc) [S37] |
| **Landfill gas / methane (CH₄)** | Gas made when buried organic waste rots without air. It is flammable and a strong greenhouse gas. At landfills it must stay below **25% of the lower explosive limit (LEL)**. | Schedule II(F) [S37] |
| **Lower explosive limit (LEL)** | The lowest concentration of a gas in air that can explode | General term |
| **Buffer zone** | A no-build ring around waste facilities larger than 5 t/day | Rule 3(1)(h) [S37] |
| **TPD / LMT / crore t** | Tonnes per day; lakh metric tonnes (1 LMT = 100,000 t); 1 crore t = 100 LMT = 10 million t | Unit convention |

### 11.2 Process and material terms

| Term | Plain meaning | Source |
|---|---|---|
| **Bioremediation** | Spraying microbes on dug-out waste in long rows so it dries and stops smelling (stabilises) before sieving | [S18] |
| **Biomining (landfill mining)** | Digging up the old waste, stabilising it, sieving it into fractions and sending each fraction away | [S18] |
| **Windrow** | A long, low heap of waste turned every few days to stabilise it. Bandhwari turns windrows every 4–5 days; stabilisation takes 12–15 days. | [S50] |
| **Trommel** | A rotating drum sieve, typically rated **500 TPD** in Indian reports. Ghazipur had 27, Bandhwari 43. | [S19][S50] |
| **Screen sizes** | CPCB lists 150 mm, 80–100 mm, 24–50 mm, 12–16 mm and 4–6 mm. Ghazipur uses a 30 mm screen. | [S18][S19] |
| **Bio-earth / good earth / FSLM / SSF** | The finest fraction (typically < 4–6 mm): soil mixed with old organics. CPCB says it "cannot meet FCO standards for compost". FSLM is fine soil-like material; SSF is soil-sized fraction. | [S18][S65] |
| **RDF (refuse-derived fuel)** | Combustible fraction (plastic, cloth, wood) shredded or baled as fuel. Must be non-chlorinated; co-processing needs a calorific value **> 1,500 kcal/kg**. | Rule 3(1)(l),(o),(zl) [S37] |
| **Co-processing** | Burning RDF in cement kilns in place of coal | Rule 3(1)(o) [S37] |
| **Inerts** | Material that is non-biodegradable, non-recyclable and non-combustible: stones, grit, silt | Rule 3(1)(z) [S37] |
| **C&D waste** | Construction and demolition debris: bricks, concrete | [S18] |
| **Rejects / residual waste** | What no one can use; it must go to a sanitary landfill. CPCB expects **under 10%** of the original waste. | [S18][S41] |
| **Processed vs removed** | *Processed* = sieved on site. *Removed* = actually transported off site. Puducherry and Brahmapuram show the gap between the two. | [S16][S41] |
| **Capping** | Covering a dump with soil and membranes instead of removing it. It is an alternative to biomining. | [S41] |
| **Total Station Survey (TSS) / contour survey** | A ground survey of height points used to calculate volume | [S18][S43] |
| **Drone / LiDAR survey** | Aerial 3-D mapping of a heap. CPCB calls drone mapping "most cost-effective and fast". | [S18] |
| **Bulk density** | Tonnes per cubic metre, used to convert volume to weight. **0.9–1.1 t/m³** was measured on 4 Pune samples; 1 t/m³ is the CPHEEO rule of thumb. | [S49][S20] |
| **UDS (undisturbed sample)** | A core sample taken from a borehole to measure true density at depth. Digha's tender requires samples at 5, 10 and 15 m from at least 12 boreholes. | [S52] |

### 11.3 Money, programmes and institutions

| Term | Plain meaning | Source |
|---|---|---|
| **SBM-U 2.0** | Swachh Bharat Mission (Urban) 2.0, Oct 2021 to 2025-26. Outlay ₹1,41,600 cr, of which ₹36,465 cr is central share. Goal: "Garbage Free" cities. | [S38] |
| **DRAP** | Dumpsite Remediation Accelerator Programme (Nov 2025) for the 214 biggest sites | [S1][S2] |
| **CFA (central financial assistance)** | The Centre's share of project cost. For legacy waste: 25% (million-plus cities), 33% (1–10 lakh), 50% (< 1 lakh), 90% (NE/Himalayan), 100% (UTs without legislature), 80% (UTs with legislature). | [S38] |
| **₹550/t costing norm** | The cost per tonne MoHUA used to *budget* remediation. Actual tender rates are higher (Section 13). | [S38][S1] |
| **Tranches 40/40/20** | Central funds are released in instalments. The 2nd needs **≥ 25%** physical progress; the 3rd needs **≥ 60%** progress plus a 1-star Garbage Free rating. | [S38] |
| **Tipping fee** | The rate paid to an operator per tonne handled | Rule 3(1)(zzb) [S37] |
| **GFC star rating** | Garbage Free City certification (1, 3, 5 or 7 stars). 3-star was mandatory for all ULBs before 31 Mar 2026. | [S38] |
| **ULB** | Urban local body (municipal corporation or council) | [S37] |
| **MoHUA / MoEFCC** | The housing and urban affairs ministry (runs SBM-U) / the environment ministry (writes the SWM Rules) | [S37][S38] |
| **CPCB / SPCB / PCC** | Central and State Pollution Control Boards; Pollution Control Committees in Union Territories | [S37] |
| **CPHEEO** | Central Public Health & Environmental Engineering Organisation (MoHUA). Writes the SWM manual. | [S37] |
| **NGT** | National Green Tribunal, the environmental court | [S39] |
| **CAG** | Comptroller and Auditor General, the government's auditor | [S16][S17] |
| **EC (environmental compensation)** | A penalty under the polluter-pays principle. NGT's scale: **₹300 per tonne** of unprocessed legacy waste and ₹2 crore per MLD of untreated sewage. | [S39] |
| **Registered Environment Auditor (REA)** | A certified auditor under the Environment Audit Rules 2025, who can be assigned audits by CPCB/SPCBs | [S56][S37] |
| **Centralised online portal** | CPCB's national SWM portal (swmp.cpcb.gov.in) where councils must report dumpsite mapping and quarterly progress | [S37] |

### 11.4 Satellite and data terms

| Term | Plain meaning |
|---|---|
| **Optical / multispectral** | Photos in visible and infrared light (Sentinel-2: 10 m pixels, every ~5 days). Clouds block them. [S28] |
| **Pixel / GSD** | The smallest square a sensor sees. One 10 m pixel = 100 m². |
| **SAR (radar)** | The satellite sends microwaves and records the echo. It works through cloud and at night (Sentinel-1, NISAR). [S31][S32] |
| **Backscatter** | How strongly the ground echoes radar. Rough, freshly dug ground echoes differently from smooth ground. |
| **InSAR coherence** | How similar two radar passes look (0 to 1). Digging or dumping between passes lowers coherence, so low coherence on many dates indicates activity. |
| **Repeat cycle** | How often a satellite revisits: Sentinel-1C/1D 6 days, NISAR 12 days, ICESat-2 91 days. [S31][S32][S33] |
| **DEM / DSM** | Digital elevation / surface model, a height map. Volume = height change × area. |
| **Stereo imagery** | Two photos from different angles that give 3-D height (paid, very high resolution). [S26] |
| **ICESat-2 (ATL08)** | NASA laser that measures exact ground height along thin tracks (~11 m footprint). [S33] |
| **Dynamic World** | A free AI land-cover map built from Sentinel-2. It has no "waste" class. [S27] |
| **Gradient boosting** | A fast, explainable machine-learning method. We use it to add "waste" and "processed pile" classes. |
| **TROPOMI / GHGSat / EMIT** | Methane-detecting satellites: city scale (TROPOMI), single facility (GHGSat, EMIT). [S57][S58] |
| **IME (integrated mass enhancement)** | The method that turns a methane plume image into kg/hour. [S57][S59] |
| **STAC / COG** | Open standards for cataloguing and streaming satellite files |
| **Hash (SHA-256)** | A digital fingerprint of a file. Any change to the file changes the hash. [S54] |

### 11.5 Legal and evidence terms

| Term | Plain meaning | Source |
|---|---|---|
| **Section 63, Bharatiya Sakshya Adhiniyam 2023** | The rule for admitting electronic records (it replaced Section 65B of the Evidence Act from 1 Jul 2024). Needs a certificate with Part A signed by the person in charge and Part B by an expert, including the **hash value**. | [S54] |
| **Chain of custody** | A documented record of who held the data, and when, from download to court | [S54] |
| **Geospatial threshold** | Data finer than **1 m horizontal / 3 m vertical** accuracy may be created only by Indian entities and stored and processed in India | [S53] |
| **Polluter pays** | Whoever pollutes pays for the damage. This is the basis of EC under Rule 17 and NGT orders. | [S37][S39] |
| **Almitra H. Patel v. Union of India (WP 888/1996)** | The Supreme Court case behind decades of waste orders. NGT took over monitoring after a 2.9.2014 Supreme Court order. | Observed, as cited in [S40][S67] |
| **OA 606/2018** | NGT's national case on compliance with the SWM Rules. All the state EC orders came from it. | [S39] |

---

## 12. Every rule that governs this work

### 12.1 Timeline of the rules and deadlines

```mermaid
timeline
  title Rules and deadlines for legacy waste (Observed)
  1996 : Supreme Court WP 888/1996 (Almitra Patel) begins
  2014 : SC order 2 Sep 2014 hands monitoring to NGT
  2016 : SWM Rules 2016
  2019 : CPCB Guidelines for Disposal of Legacy Waste
  2021 : CPCB directions to SPCBs (27 Jan)
       : SBM-U 2.0 launched (Oct) - remediation deadline 31 Mar 2023 or 2024
  2022 : NGT EC orders, Rs 300 per tonne legacy waste
  2025 : Environment Audit Rules (29 Aug)
       : DRAP launched (Nov) - target Sep or Oct 2026
  2026 : SWM Rules 2026 in force 1 Apr
       : Dumpsites to be geo-mapped by 31 Oct
       : Deadline moved to Dec 2027 (Nov)
```

**What the timeline shows** (Derived): the "all dumpsites remediated" date has moved from **31 Mar 2024** [S38] to **Sep/Oct 2026** [S1][S3] to **Dec 2027** [S10]. That is three deadlines in five years.

### 12.2 The rulebook

| Rule or document | What it says that matters to us | Source |
|---|---|---|
| **SWM Rules 2026**, S.O. 388(E), 27 Jan 2026, in force 1 Apr 2026 | Replaces the SWM Rules 2016 and applies to every urban *and rural* local body. Rule 15 governs dumpsites, Rule 17 covers environmental compensation, and Schedule IV covers fire. | [S37] |
| Rule 15(1) | All dumpsites and garbage vulnerable points to be **geographically mapped and assessed by 31 Oct 2026**, and published on the central portal and the council's website | [S37] |
| Rule 15(2) | All legacy dumpsites to be biomined "as practicable", with progress updated **every quarter** (by the 30th of the next quarter's first month) | [S37] |
| Rule 15(3)–(5) | A time-bound action plan following CPCB guidelines. Every fraction (RDF, fine earth) must be analysed, a utilisation plan made, **disposal records kept**, and the destination of each fraction **disclosed**. | [S37] |
| Rule 15(6) | Fine soil going to farms must be tested. RDF goes to energy recovery; C&D waste to processing. | [S37] |
| **Rule 15(7)** | **No fresh waste or C&D waste may be dumped on a dumpsite where biomining is under way** | [S37] |
| Rule 15(8) | A **third party authorised by the SPCB** must verify that biomining is environmentally sound, with quarterly returns | [S37] |
| **Rule 15(10)** | The SPCB/PCC **or a Registered Environment Auditor** must audit biomining progress **every year**. The report is uploaded by 31 Dec of the next financial year. | [S37] |
| Rule 15(11) | Cleared land may be reused for waste infrastructure | [S37] |
| **Rule 17(1)(b)–(c)** | Environmental compensation for "**false information or wilful concealment of material facts**" and for "forged or manipulated documents" | [S37] |
| Rule 8(h)(ix) | Waste vehicles in cities with more than 50,000 people must carry **tracking devices** | [S37] |
| Schedule II(J) | Old dumps that are full are to be closed by biomining plus placing the residue in new landfills | [S37] |
| **Schedule IV** (fire) | Site risk assessment and on-site emergency plan; **no fresh waste where bioremediation is under way**; landfill-gas detectors; windrow temperature 35–59 °C; CCTV and fencing; **avoid water** for firefighting and use soil smothering instead | [S37] |
| **CPCB Guidelines 2019** | Contour or drone survey at the start and end; drone mapping at stages; "**Weighment of heaps is difficult and problematic**"; NABL lab tests of fines; rejects < 10% | [S18] |
| CPCB directions, 27 Jan 2021 | SPCBs must list all dumpsites and enforce analysis of fractions, utilisation plans, leachate treatment and disposal records | Observed, as quoted in [S19] |
| **SBM-U 2.0 Operational Guidelines, Oct 2021** | Funding shares, the 40/40/20 tranches with 25% and 60% physical-progress gates, and the ₹550/t budget norm. The original target was **15 crore t and 14,000 acres**, done by 31 Mar 2023 (ULBs under 10 lakh people) or 31 Mar 2024 (others). | [S38] |
| **NGT, OA 606/2018** | EC of **₹300/t** for legacy waste. Total EC ≈ **₹79,234 cr** across states/UTs (table as of May 2023); Maharashtra ₹12,000 cr, Tamil Nadu ₹15,419.71 cr. Rajasthan's ₹3,000 cr was stayed by the Supreme Court. | [S39] |
| **Environment Audit Rules 2025** (29 Aug 2025) | Creates Certified and Registered Environment Auditors. Their duties include "verifying self-compliance reports" and "computing environment compensation". | [S56] |
| **Geospatial Guidelines 2021** (+ DST clarifications, Oct 2025) | No prior approval is needed to collect or publish geospatial data. Data finer than 1 m / 3 m may be created only by **Indian entities** and must be **stored and processed in India**. | [S53] |
| **Bharatiya Sakshya Adhiniyam 2023, s.63** | Electronic evidence needs a certificate (party plus expert) with a hash value | [S54] |

### 12.3 What the 2026 Rules mean for Nabhkanta

These are the strongest new findings in Part 2 (Opinion, based on the rule text above):

1. **There is now a legal buyer.**
   - Rule 15(10) makes every SPCB, or a Registered Environment Auditor it appoints, audit every dumpsite **every year**.
   - India has ~2,607 dumpsites [S10] and no published method for this audit.
   - Nabhkanta becomes the **desk-review tool for that annual audit**. That is a stronger pitch than "a watchdog for journalists".
2. **The data gap may close by law.**
   - Rule 15(1) requires every dumpsite to be geo-mapped and published by 31 Oct 2026.
   - If those maps are public, our biggest Week-1 task (building site boundaries) shrinks.
   - **Not verified:** the CPCB portal we opened is a registration and reporting portal; we found no public dumpsite map on it [S37]. Ask by RTI if needed.
3. **Our activity test now checks a legal rule, not just a suspicion.**
   - Rule 15(7) bans fresh dumping on sites under biomining.
   - After the rule took effect (1 Apr 2026), fresh waste was still reported going to **Ghazipur (~3,000 MT/day, Nov 2026)** and **Bhalswa (Nov 2026)** (Observed, press [S15][S10]).
   - Satellite detection of new tipping on an active biomining site is now evidence of a possible **rule breach**.
4. **False numbers now carry a named penalty.**
   - Rule 17(1)(b) covers "false information". This raises the stakes of Test 1 (records disagree).
   - It is also why Nabhkanta must say "inconsistent", never "false" (Section 16).
5. **The money at stake under NGT's own scale (Derived).**
   - 1,139 lakh t still to clean [S10] × ₹300/t [S39] ≈ **₹3,417 crore** of potential environmental compensation.
   - This is an exposure indicator, not a prediction.

---

## 13. How a clean-up is actually measured and paid today

| City / document | How quantity is measured | How the contractor is paid | Source |
|---|---|---|---|
| **Delhi, MCD Ghazipur RFP (Aug 2022, 30 lakh MT)** | Online weighbridges integrated with MCD IT and under CCTV; GPS on every disposal vehicle; TSS/GPS/drone survey at handover and **every 3 months** | **Payment = weight of material leaving the site × rate per tonne.** 50% paid on bill, 40% on disposal proof, **10% held back until the quarterly survey and lab tests** | [S43] |
| **Mumbai, Deonar (BMC, 2025; 185 lakh t, 110 ha)** | Weighbridge, GPS, CCTV | Output weight × rate. A bidder asked for payment on input waste; the BMC refused. | [S44] |
| **Chennai, Kodungaiyur (2024; 66.52 lakh t, 252 acres)** | Drone survey (Mar 2022) for the baseline | Experts chose **per tonne, not per cubic metre**. Rate **₹963.29/t**, ₹640.83 cr total. | [S47] |
| **Pune, Uruli Devachi (2024)** | Contour survey + density samples (0.9–1.1 t/m³) | Tipping fee **₹844/t** for 10 lakh t | [S49] |
| **Digha, West Bengal (2024)** | Drone survey; **monthly contour survey** attached to every bill; density from ≥ 12 boreholes | Per tonne of input, certified by the authority | [S52] |
| **Thiruneermalai, Tamil Nadu (2019–21)** | A university acts as monitor (Anna University CES): heap measurements, volume in m³ | Payment released per m³ verified | [S51] |
| **Brahmapuram, Kochi (subcontract)** | Volume (m³) | ₹450/m³ (₹320 biomining + ₹125 baling) | [S41] |

**What this tells us** (Opinion, from the table):

- **Rates are well above the budget norm.** Chennai pays 1.75× and Pune 1.53× the ₹550/t norm (Derived).
- **The best contracts already combine weight with periodic surveys.** The surveys are paid for by the contractor or the city and are **not published**. Nabhkanta supplies the *independent, public* version of the "quarterly survey" that MCD's own contract treats as the payment check.
- **Payment on output weight is better than on input,** but it rewards heavy fractions. That is CPCB's exact warning [S18]. It also says nothing about *where* the output went: dumped on low land nearby, or stored on site.

---

## 14. What is inside a garbage mountain (facts that shape the tests)

**Composition** (Observed):

- **Ghazipur:** RDF 10–15%, C&D 15–20%, inerts 65–70% (30 mm screen). CPCB notes "details of supply and sale receipt not provided" [S19].
- **An IIT Delhi team's study of a > 60 m Delhi dump:** fines (< 13.2 mm) 68–80%, C&D 17–29%, combustibles only 1.8–2.0%. Waste pickers had already removed recyclables [S64].

**What this means for satellites** (Opinion): most of the mass leaves as **soil-like material**, and soil looks like soil from space. So we cannot see *what* left; we can only see that the **heap shrank** and whether a **new heap appeared nearby**. That is why the 5 km displacement watch matters.

**Fine fraction contamination** (Observed):

- The same study found chromium at 202–420 mg/kg (background 12–25) and organic content of 8–16%, against a road-embankment limit of 1–3% [S64].
- Soil-like material from five old Indian dumps had chromium, nickel, copper, lead, arsenic and zinc at 3–15× local soils, and cadmium above 50× (Observed, abstract only [S68]).
- **CPCB guidelines give no metal thresholds for using this fill in low-lying areas** [S65].
- Dumping fines on low land is therefore an environmental risk, not only an accounting one.

**Density** (Observed): 0.9–1.1 t/m³ (Pune, 4 samples) [S49]. Mulund's new survey implies ~1.05 t/m³ (10 lakh t ÷ 9.5 lakh m³, Derived) [S45]. This supports the 1 t/m³ rule of thumb; Ghazipur's ≥ 1.29 t/m³ requirement (Section 6) stays a red flag.

**Waste below ground level** (Observed):

- Thiruneermalai: after "completion", **2,792 m³ was found below ground level** [S51].
- Mulund: a drone and LiDAR survey found **~10 lakh t more** than the original 70 lakh t estimate (+~14%, Derived) [S45].
- Satellites see only the surface, so Nabhkanta must flag "**possible buried waste**" whenever the claimed tonnage is below what the original depth implies.

**Methane** (Observed):

| Site | Rate | Instrument and date | Source |
|---|---|---|---|
| Ghazipur | **2.6 t/h** mean (1.6–3.8) | GHGSat, 2020–21 | [S57] |
| Kanjurmarg, Mumbai | **9.8 t/h** mean | GHGSat, 2020–21 | [S57] |
| Pirana, Ahmedabad | 4,728 kg/h | EMIT, 24 Jan 2023 | [S58] |
| Khajod, Surat | 4,706 kg/h | EMIT, 31 Mar 2023 | [S58] |
| Ghazipur | 1,949 kg/h | EMIT, 10 Oct 2023 | [S59] |

- India's official inventory: **717 Gg CH₄** from solid waste disposal in 2014 [S61].
- Methane falls as waste is removed, so a **falling plume over time is independent evidence of real removal**. This is a future layer (Assumed; plumes are noisy and wind-dependent [S57]).

**Fire and collapse:**

- Fire needs methane pockets plus dry waste; Schedule IV forbids water as the main extinguisher [S37].
- Slope collapse at Ghazipur (2017) followed rain and gas build-up [S42].
- Height and slope changes are visible in elevation data (Opinion).

**Health** (Observed):

- People within 1 km of Deonar reported respiratory illness at **22.5% vs 10%** in a matched distant community (odds ratio 3.06) [S62].
- Groundwater within 2 km of Ghazipur showed high EC, TDS, chloride, nitrate, BOD and COD from leachate [S63].

---

## 15. The failure casebook

Each row is a documented failure, the lesson, and **which Nabhkanta test would have raised a flag**. Tests: T1 records, T2 capacity, T3 footprint and stockpiles, T4 activity, re-dumping and displacement, T5 volume.

| # | Site, year | What went wrong (Observed) | Lesson (Opinion) | Test |
|---|---|---|---|---|
| 1 | **Ghazipur, Delhi, 1 Sep 2017** | A section of the ~50 m garbage mountain collapsed into the canal after rain; **2 people died**. Dumping should have stopped at 20 m; the landfill was "15 years" overdue for closure. [S42] | Height is a safety signal, not just a volume number | T5 (height trend) |
| 2 | **Brahmapuram, Kochi, Mar 2023** | Fire burned **12 days**; NGT imposed **₹100 cr** EC. Only **33%** of work done. No CCTV. [S40][S41] RDF had no takers: **1,05,400 m³** claimed as RDF but only **1,500 m³** baled, and ~80% of that burned. [S41] A 2024 state audit found the same ₹1,690/t rate paid for waste *buried on site* as for waste transported away: **₹9.48 cr extra**. [S41] | **Processed ≠ removed.** Stockpiles of RDF on site are fuel for the next fire. | T3 stockpile class; T1 |
| 3 | **Brahmapuram, internal numbers** | The police report gives RDF as "60%" and rejects "30%", but its own volumes give **70.7%** and **18.8%** (Derived from [S41]) | Official reports can contradict themselves internally | T1 |
| 4 | **Kurumbapet, Puducherry (CAG, 2025)** | Paid ₹12.27 cr for 2.24 lakh t "processed"; only 77,916 t disposed [S16] | Paying on "processed" invites this | T3 |
| 5 | **Lucknow (CAG, 2025)** | ₹5.28 cr paid during a **409-day shutdown**; ~90% of audited towns had no weighbridge [S17] | Payment without proof of activity | T4 (no activity days) |
| 6 | **Mulund, Mumbai, 2018–26** | ₹558 cr contract; Oct 2024 deadline missed; ~₹10 cr penalties; a new drone/LiDAR survey found ~10 lakh t **more** than estimated. Extension to Jan 2027 proposed. [S45] | Baselines are wrong; buried layers appear late | T5 + "possible buried waste" flag |
| 7 | **Perungudi, Chennai, 2021–25** | One contractor processed **20%** of 15 lakh m³ and went to arbitration; **60,000 t** processed waste was never transported; 2,500–3,000 TPD fresh dumping; **2.5 acres of marsh (a Ramsar site) taken by new waste in 6 months**. [S46] | Footprint can *grow* during "remediation" | T3 (area up); T4 (fresh dumping) |
| 8 | **Moshi, Pimpri-Chinchwad, Oct 2023** | The operator dumped trommel rejects and inerts at **4 low-lying spots** beside a 90 m road. A joint inspection confirmed it after a resident complained. ₹91.9 lakh deduction threatened. [S48] | **Displacement is real and close by** | T4 (5 km watch) |
| 9 | **Uruli Devachi, Pune, 2021–24** | NGT fined ₹2 cr (2021); a committee assessed **₹42.23 cr** EC (2022); the plant was idle for 6 months in 2024 amid tender disputes. [S49] | Stalls are invisible in cumulative totals | T4 (activity gaps) |
| 10 | **Bandhwari, Gurugram, 2020–26** | 43 trommels (21,500 TPD nameplate) vs ~8,000 TPD claimed; 30 lakh t biomined, yet **only 20% of land reclaimed** (2024). [S50] Legacy waste "barely changed" from 33 to 30.43 lakh t (Jan 2023). [S50] In Jan 2026, 16.60 lakh t was still lying there, with **2,200 TPD fresh waste**, no risk assessment, and water used for firefighting against CPCB guidance. [S50] About **1.7 lakh t shifted *within* the site to free 5 acres**. [S50] Leachate reached the Aravallis (2026). [S50] | Tonnes, area and land reuse can disagree; **in-site shifting can fake "reclaimed area"** | T1, T2, T3 |
| 11 | **Ghazipur, 2024 fire** | Only 40% biomined by Jun 2024; CPCB says supply and sale receipts were not provided [S19] | No proof of destination | T3, T4 |
| 12 | **National, 2021–26** | Deadline moved from Mar 2024 to Sep/Oct 2026 to Dec 2027 [S38][S1][S10] | Targets are political; evidence must be independent | All |
| 13 | **National baseline, 2021 vs 2026** | 2021: **15 crore t on 14,000 acres** [S38]. Nov 2026: **31.35 crore t on 15,545 acres** [S10]. | Tonnage ×2.09 while area grew only +11%, so **tonnes per acre went from ~10,700 to ~20,200 (×1.88)** (Derived). Either the dumps are far deeper than first thought, or the baselines changed method. Nobody has published which. | T1 (national) |

```mermaid
flowchart TD
  F1[Baseline wrong or changed] --> X[Paid tonnes do not match reality]
  F2[Processed but not removed] --> X
  F3[Moved to low land nearby] --> X
  F4[Fresh waste keeps arriving] --> X
  F5[Shifted within site to show cleared land] --> X
  F6[Plant idle but bills continue] --> X
  X --> T[Nabhkanta flags: T1 records / T3 stockpiles / T4 activity and 5 km watch / T5 volume]
```

**The pattern** (Opinion):

- Almost every failure was found **late**: by a fire, a death, an auditor years later, or one resident's complaint (Moshi).
- None was found by routine monitoring.
- Six of the seven failure types above leave a **surface footprint** that free satellites can see.

---

## 16. How our own approach could fail (pre-mortem)

| Risk | Evidence it is real | What we do |
|---|---|---|
| **Courts distrust satellite images on their own** | Courts have rejected satellite imagery as sole proof (e.g. *Satyevir Yadav v. UoI*, and Goa forest classification), and held Google Earth unreliable [S55, secondary] | Position packs as **triage and corroboration**, never sole proof. Recommend a drone or ground survey for every "Inconsistent". |
| **Evidence rejected on a technicality** | Section 63 needs a certificate (party plus expert) with a hash [S54] | Every pack: SHA-256 hashes, scene IDs, processing log, code version, and a ready certificate template. Signed by a named expert. |
| **Breaking geospatial law with very-high-resolution (VHR) data** | Data finer than 1 m / 3 m may be created only by Indian entities and stored in India [S53] | Sentinel and NISAR products (10–80 m) are far coarser than the threshold, so no issue. **VHR stereo heights (≈ 25 cm) must be processed on Indian servers by an Indian entity** (our reading; confirm with counsel). |
| **In-site shifting looks like "cleared area"** | Bandhwari moved 1.7 lakh t within the site to free 5 acres [S50] | T3 tracks *total waste area across the whole site*, not just "cleared patches". Area cleared in one place while another heap grows means "Inconsistent". |
| **Waste covered with soil or "greened"** | ThePrint report of a bamboo patch later covered by a fresh mound [S11] | T5 height, plus a radar activity history. Vegetation on top of a heap that is not getting lower is flagged. |
| **Buried waste is invisible** | Thiruneermalai, Mulund [S51][S45] | Report "surface cleared; sub-surface unknown". Never certify "fully remediated". |
| **The official data itself is broken** | The dashboard shows inert output 155× the legacy total, the unit spelled "Tones", and sites not updated for 100+ days [S7] | T1 starts with a data-quality score per site. Unit errors are reported as errors, not as fraud. |
| **Monsoon clouds; small sites** | Sentinel-2 cloud cover; 2 ha = 200 pixels | Radar fallback; "Cannot tell" with a reason |
| **Defamation or political pushback** | Rule 17 now penalises false information, so a "false" label carries legal weight [S37] | Wording: "Consistent / Inconsistent / Cannot tell". Cities get a right of reply before publication; the method is published. |
| **Becoming the thing we audit** | If a city pays us, we are no longer independent | The public tier stays open and free; paid work only for auditors (SPCB/REA/CAG), never for the contractor being audited (Opinion) |

---

## 17. What this deep research changed in the design

| Change | Reason |
|---|---|
| **Primary customer:** SPCBs and Registered Environment Auditors doing the **Rule 15(10) annual audit**; CAG and NGT second; public third | A legal duty creates demand [S37][S56] |
| **T4 split:** T4a activity days, **T4b fresh dumping on a biomining site (Rule 15(7) check)**, T4c displacement within 5 km | Fresh dumping is now a named breach [S37]; Moshi showed displacement [S48] |
| **T3 measures whole-site waste area**, not "cleared patches" | Bandhwari in-site shifting [S50] |
| **New flag: "possible buried waste"** | Thiruneermalai, Mulund [S51][S45] |
| **New national T1 check: tonnes per acre over time** | 2021 to 2026 jump from ~10,700 to ~20,200 t/acre (Derived) [S38][S10] |
| **Evidence pack follows BSA s.63** (hash + certificate) | [S54] |
| **VHR processing kept in India** | Geospatial Guidelines [S53] |
| **"EC exposure" shown per site** at ₹300/t × pending tonnes | NGT scale [S39] |
| **A future methane layer** | Plumes are measurable at Ghazipur and Pirana [S57][S58]; a falling plume is independent removal evidence |

---

## 18. Still unknown or not verified (honest list)

- **Whether the Rule 15(1) dumpsite maps (due 31 Oct 2026) are public.** We found no public map on the CPCB portal [S37]; we did not check every state's website.
- **Drone Rules 2021 and DigitalSky details:** not checked this session. Relevant only if the team flies drones for ground truth.
- **CPCB's environmental compensation guidelines under Rule 17(2):** we did not find them published yet.
- **The Supreme Court Almitra Patel orders:** we cite them as quoted inside NGT orders and news, not from the judgments themselves.
- **CAG findings (Puducherry, UP)** are still read via newspapers, not the CAG reports.
- **The court cases on satellite evidence** come from a law-firm article [S55], not the judgments.
- **The cadmium figure in Section 14** comes from a paper abstract shown in search results; we did not open the paper.
- **Exa search** worked in this pass. **GitHub search** hit its unauthenticated rate limit during the name check, so name-collision checks were partly done through web search instead.

---

## Sources (accessed 11 Dec 2026)

### Official and primary

- **[S1]** MoHUA, DRAP Concept Note, Nov 2025. https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc2025118687601.pdf
- **[S2]** MoHUA, Launch of DRAP (FAQ), 8–9 Nov 2025. https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc2025118687701.pdf
- **[S3]** PIB, 31 Jan 2026. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2221171
- **[S4]** PIB, 21 Sep 2026. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2313052
- **[S5]** PIB (Lok Sabha reply), 29 Jan 2026. https://www.pib.gov.in/PressReleasePage.aspx?PRID=2220347
- **[S7]** SBM-U DRAP dashboard and Export, read 11 Dec 2026. https://sbmurban.org/drap/
- **[S8]** data.gov.in, resource `b8284664-be6e-4cb1-9580-4d9ae917ba4c` (Rajya Sabha Q.3431, 23 Mar 2026; updated 23 Sep 2026)
- **[S9]** data.gov.in, resource `2a1ad16c-9687-45ed-a98a-8cb321b1bce1`
- **[S18]** CPCB, Guidelines for Disposal of Legacy Waste, 2019. https://cpcb.nic.in/uploads/LegacyWasteBiomining_guidelines_29.04.2019.pdf
- **[S19]** CPCB report to NGT, OA 481/2024 (Ghazipur). https://www.greentribunal.gov.in/sites/default/files/news_updates/REPORT%20BY%20CPCB%20IN%20OA%20NO.%20481%20of%202024%20NEWS%20ITEM%20TITLED%20MAJOR%20FIRE%20ERUPTS%20AT%20DELHI%2CS%20GHAZIPUR%20LANDFILL%20SITE%20SMOKE%20ENGULFS%20REGION.pdf
- **[S20]** CSE, Legacy Waste Toolkit, 2022. https://sbmurban.org/storage/app/media/pdf/sbm_knowledge_center/sbm-20-toolkit-legacy-waste-management-and-dumpsite.pdf

### News (reported; not independently verified)

- **[S10]** Indian Express, 11 Nov 2026. https://indianexpress.com/article/india/deadline-to-remediate-countrys-all-legacy-landfills-pushed-to-dec-2027-10959465/
- **[S11]** ThePrint, 2 Oct 2026. https://theprint.in/ground-reports/delhi-garbage-mountains-coming-down/3059743/
- **[S12]** The Hindu, 18 Oct 2026. https://www.thehindu.com/news/cities/Coimbatore/coimbatore-corporation-says-phase-ii-biomining-at-vellalore-will-take-until-may-2027-ngt-seeks-comprehensive-report/article71599565.ece
- **[S13]** Bangalore Mirror, 11 Dec 2026. https://bangaloremirror.indiatimes.com/bangalore/civic/states-legacy-waste-math-doesnt-add-up/amp_articleshow/136640057.cms
- **[S15]** Moneycontrol, 24 Nov 2026 (citing Indian Express and a CAQM report). https://www.moneycontrol.com/city/ghazipur-landfill-cleanup-by-2027-can-mcd-overcome-tender-dispute-and-clear-remaining-69-lakh-mt-waste-article-14087565.html
- **[S16]** The Hindu, 13 Feb 2025 (CAG, Puducherry). https://www.thehindu.com/news/cities/puducherry/cag-finds-violations-in-implementation-of-bio-mining-project-at-kurumbapet-dump-yard/article69214698.ece
- **[S17]** National Herald, 13 Aug 2025 (CAG, Uttar Pradesh). https://www.nationalheraldindia.com/national/cag-blows-lid-off-up-waste-management-scam-crores-lost-rules-flouted-projects-stalled
- **[S21]** Carbon Mapper, 22 Jul 2026. https://carbonmapper.org/articles/mumbai-waste-sites

### Research papers (DOIs checked in Crossref)

- **[S22]** Agrawal et al., *Scientific Reports* 2025. doi:10.1038/s41598-025-32908-9
- **[S23]** Muto & Tonooka, *Sensors* 2025. doi:10.3390/s25103173
- **[S24]** Mohammadi et al., *Sensors* 2020. doi:10.3390/s20247214
- **[S26]** González Pérez et al., *Archives of Mining Sciences* 2026. doi:10.24425/ams.2026.157754
- **[S27]** Brown et al., Dynamic World, *Scientific Data* 2022. doi:10.1038/s41597-022-01307-4

### Satellites and platforms

- **[S28]** Sentinel-2 catalogue. https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED
- **[S29]** Earth Engine noncommercial terms. https://earthengine.google.com/noncommercial/
- **[S30]** Copernicus Data Space Ecosystem. https://dataspace.copernicus.eu/about
- **[S31]** NISAR. https://science.nasa.gov/mission/nisar/ and https://hyp3-docs.asf.alaska.edu/nisar-docs/availability-overview/
- **[S32]** Sentinel-1. https://sentinels.copernicus.eu/-/sentinel-1c/1d-final-orbital-configuration-achieved
- **[S33]** ICESat-2. https://icesat-2.gsfc.nasa.gov/science/specs
- **[S34]** ASF HyP3 credits. https://hyp3-docs.asf.alaska.edu/using/credits/

### Novelty checks

- **[S35]** GitHub API searches, 11 Dec 2026 (e.g. MONSTER13LIAR/aravalli-watch, IntelligentNetworkSolutions/IllegalDumpSiteDetectionAndLandfillMonitoring, Jinghua66/reliable-AI-for-dumpsite-detection)
- **[S36]** Patents CN108288059A and US9207318B2 (legal status from Google Patents)

### Added in the deep-research pass (Part 2)

**Laws, rules and official documents**

- **[S37]** MoEFCC, Solid Waste Management Rules 2026, S.O. 388(E), 27 Jan 2026 (in force 1 Apr 2026): Rules 3, 8, 15, 17; Schedules II and IV.
  - Gazette PDF: https://swm.cpcb.gov.in/images/solid-waste-management-rules-2026.pdf
  - English text: https://indiacode.ecourtsindia.com/rules/solid-waste-management-rules-2026-4714d326/
  - PIB, 28 Jan 2026, PRID 2219676: https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2219676
  - CPCB portal: https://swmp.cpcb.gov.in/en
- **[S38]** MoHUA, SBM-U 2.0 Operational Guidelines, Oct 2021 (Chapter 6, Annex 10, Module 2).
  - Guidelines: https://stagingwebsite.sbmurban.org/storage/app/media/pdf/swachh-bharat-2.pdf
  - PIB Cabinet release, 12 Oct 2021, PRID 1763354: https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1763354
- **[S39]** NGT environmental compensation (OA 606/2018):
  - Down To Earth, 6 Jul 2023 (state-wise table, total ₹79,234.36 cr): https://www.downtoearth.org.in/waste/ngt-has-imposed-a-fine-of-about-80-000-crore-so-far-on-states-for-not-disposing-of-sewage-and-garbage-90449
  - Down To Earth, 28 Oct 2022: https://www.downtoearth.org.in/environment/states-fined-thousands-of-crores-over-waste-but-how-did-ngt-calculate-the-penalty-amount--85660
  - The ₹300/MT basis is quoted from the 01.09.2022 West Bengal order in the GPCB affidavit: https://www.greentribunal.gov.in/sites/default/files/news_updates/Affidavit%20by%20GPCB%20in%20OA%20No.107-2023%20(page%20nos.815-889).pdf
- **[S40]** NGT Principal Bench, OA 178/2023 (Brahmapuram), order of 17.03.2023: https://www.greentribunal.gov.in/gen_pdf_test.php?filepath=L25ndF9kb2N1bWVudHMvbmd0L2Nhc2Vkb2MvanVkZ2VtZW50cy9ERUxISS8yMDIzLTAzLTE3LzE2NzkwNzM4MTAxNTc1NTQ2ODM2NjQxNGEyMTJkMGY3MC5wZGY%3D
- **[S43]** MCD, RFP "Disposal of 30 Lakh MT of legacy waste… Ghazipur", issued 03.08.2022: https://mcdonline.nic.in/portal/downloadFile/rfp_merged_220804023247847.pdf
- **[S44]** BMC, Deonar bioremediation (185 lakh t), pre-bid minutes, 23.05.2025: https://mcgm.gov.in/irj/go/km/docs/documents/Tenders/ETH/ETH_8000090611_Minutes%20of%20Pre-Bid%20Meeting.pdf
- **[S48]** MPCB/PCMC status report to NGT (WZ), Letter Petition 47/2023 (Moshi): https://www.greentribunal.gov.in/sites/default/files/news_updates/Status%20Report%20in%20OA%20No.47-2023%20(page%20nos.737-784).pdf
- **[S50]** Bandhwari (Gurugram):
  - CPCB status report, OA 492/2024: https://www.greentribunal.gov.in/sites/default/files/news_updates/Status%20Report%20by%20CPCB%20in%20O.%20A%20No.%20492%20of%202024%20(News%20item%20titled%20NCR%20sees%20second%20landfill%20fire%20in%203%20days,%20this%20time%20in%20Bandhwari%20appearing%20in%20The%20Times%20of%20India%20dates%2024.04.2024).pdf
  - CPCB report, OA 172/2021 with OA 109/2022 and OA 221/2025 (inspection of 17.02.2026): https://www.greentribunal.gov.in/sites/default/files/news_updates/Report%20by%20CPCB%20in%20OA%20No%20172%20of%202021%20Poonam%20yadav%20Vs%20Ms%20Ecogreen%20Energy%20Pvt%20Ltd%20and%20Ors%20WITH%20OA%20No%20109%20of%202022%20WITH%20OA%20No%20221%20of%202025.pdf
  - Applicant's response, OA 109/2022: https://www.greentribunal.gov.in/sites/default/files/news_updates/RESPONSE%20BY%20APPLICANT%20IN%20OA%20NO.%20109%20of%202022%20VIVEK%20KAMBOJ%20&%20ANR%20VS%20U.O.I.%20&%20ORS.pdf
  - Times of India, 8 Jul 2026: https://timesofindia.indiatimes.com/city/gurgaon/mcg-admits-bandhwari-leachate-flows-into-aravalis/articleshow/132247941.cms
- **[S51]** Anna University CES, Thiruneermalai biomining report (in NGT OA 133/2016): https://www.greentribunal.gov.in/sites/default/files/news_updates/OA%20133%20of%202016.pdf
- **[S52]** DSDA (West Bengal), RFP 016/2024-25, Digha biomining: https://dsda.org.in/uploads/51ba570fe68fc088e0a942bdf8700cdce7eb8b1d/1725537854RFP.pdf
- **[S53]** Geospatial rules:
  - DST, Geospatial Guidelines, 15 Feb 2021: https://geospatial.dst.gov.in/Guidelines.aspx
  - DST clarifications, Oct 2025: https://www.dst.gov.in/static/uploads/2025/10/2a1131b914d01d894ff991a51149ffd7.pdf
- **[S54]** Evidence law:
  - Bharatiya Sakshya Adhiniyam 2023, s.63: https://research.lawsathi.in/acts/bharatiya-sakshya-adhiniyam-2023/section-63/
  - MediaNama, 7 Dec 2026 (certificate practice): https://www.medianama.com/2026/12/223-views-hash-value-certificate-expert-approval-digital-evidence-fail-court/
- **[S56]** Environment Audit Rules 2025, notified 29 Aug 2025:
  - Gazette copy: https://tnpcb.gov.in/PDF/ES&L/MOEF_GL/MoefNotifiEnvAuditRules1925.pdf
  - PIB, PRID 2162981: https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2162981
- **[S61]** India, Third Biennial Update Report to UNFCCC, 2019 (waste sector, 2014 data): https://moef.gov.in/uploads/2019/10/BUR-Report-Final-2019-1.pdf

**News and secondary sources (reported; not independently verified)**

- **[S41]** Brahmapuram:
  - The Hindu, 11 Mar 2023: https://www.thehindu.com/news/cities/Kochi/warnings-about-shortcomings-in-biomining-at-brahmapuram-went-unheeded/article66607539.ece
  - New Indian Express, 3 Apr 2023 (police report on RDF): https://www.newindianexpress.com/cities/kochi/2023/Apr/03/brahmapuram-fire-poor-quality-of-rdf-leading-to-pile-up-at-yard-report-2562118.html
  - Indian Express, 13 Mar 2023: https://indianexpress.com/article/india/kochi-fire-doused-but-hc-takes-note-seeks-details-on-money-spent-on-waste-plant-8495068/
  - Mathrubhumi, 18 Dec 2024 (state audit): https://english.mathrubhumi.com/news/kerala/biomining-brahmapuram-plant-huge-loss-audit-report-f444dd5b
- **[S42]** Ghazipur collapse, 1 Sep 2017:
  - Indian Express: https://indianexpress.com/article/cities/delhi/ghazipur-landfill-garbage-mound-collapse-kills-2-4824659/
  - Hindustan Times: https://www.hindustantimes.com/delhi-news/ghazipur-landfill-site-collapses-in-east-delhi-one-dead-many-fear-trapped/story-oSqDJtp4zqrB0yHOWCER9J.html
  - The Hindu: https://www.thehindu.com/news/cities/Delhi/two-killed-in-ghazipur-landfill-collapse-five-hurt/article19605552.ece
- **[S45]** Times of India, 7 Jun 2026 (Mulund): https://timesofindia.indiatimes.com/city/mumbai/mountain-beneath-the-mountain-why-mumbais-mulund-dump-cleanup-is-still-in-the-works/articleshow/131558153.cms
- **[S46]** Times of India (Perungudi):
  - 30 Nov 2024: https://timesofindia.indiatimes.com/city/chennai/perungudi-dumpyard-biomining-project-stalled-accountability-issues-and-environmental-concerns/articleshow/115819270.cms
  - 13 Apr 2025: https://timesofindia.indiatimes.com/city/chennai/perungudi-dumpyard-cleanup-back-on-track-after-deal-with-contractor/articleshow/120260784.cms
- **[S47]** The Hindu, 22 Feb 2024 (Kodungaiyur): https://www.thehindu.com/news/cities/chennai/greater-chennai-corporation-council-gives-approval-to-reclaim-252-acres-of-kodungaiyur-dump-through-biomining/article67875256.ece
- **[S49]** Pune:
  - Indian Express, 22 Apr 2022: https://indianexpress.com/article/cities/pune/pune-garbage-crisis-pmc-waste-processing-7881719/
  - Indian Express, 28 Jul 2022: https://indianexpress.com/article/cities/pune/pmc-must-pay-rs-42-crore-for-not-disposing-of-legacy-waste-properly-panel-set-up-by-ngt-8055875/
  - Pune Mirror, 24 Apr 2024: https://punemirror.com/pune-mirror-explore/contractors-ruin-biomining-plan-as-they-eye-rs-80-crore-project/
  - Hindustan Times, 9 Sep 2024: https://www.hindustantimes.com/cities/pune-news/hc-clears-way-for-resumption-of-uruli-devachi-bio-mining-project-101725819959454.html
  - PMC status report to NGT (density 0.9–1.1 t/m³): https://www.greentribunal.gov.in/sites/default/files/news_updates/Status%20Report%20on%20behalf%20of%20Dy.%20Municipal%20Commissioner%20(SWM%20Dept)%20Pune%20in%20E.A.No_.%2002-2021%20(page%20nos.%2053-68).pdf
- **[S55]** Legal500, 9 Dec 2022, "Admissibility of satellite images… as evidence" (case summaries; the judgments themselves were not opened): https://www.legal500.com/intelligence/india/litigation-mediation-arbitration/admissibility-of-satellite-images-earth-observations-as-evidence-in-court-a-global-perspective
- **[S60]** Amar Ujala, 26 Nov 2016 (dharam kanta at the Ghaziabad dumping ground): https://www.amarujala.com/delhi-ncr/ghaziabad/dharamkanta-forks-stop-oil-play
- **[S65]** Down To Earth, 10 Jan 2024 (no national standard for fine soil-like material): https://www.downtoearth.org.in/waste/why-we-need-national-standards-for-using-fine-soil-like-material-recovered-from-legacy-waste-dumpsites-in-india-93816
- **[S67]** Indian Express, 17 Oct 2022 (Karnataka ₹2,900 cr; cites Almitra Patel WP 888/1996 and the 2.9.2014 order): https://indianexpress.com/article/cities/bangalore/poor-waste-management-ngt-karnataka-2900-crore-compensation-8213439/

**Research papers** (DOIs checked in Crossref on 11 Dec 2026 where given)

- **[S57]** Maasakkers et al., "Using satellites to uncover large methane emissions from landfills", *Science Advances* 8(32), 2022. doi:10.1126/sciadv.abn9683
- **[S58]** Siddiqui et al., "Detecting Methane Emissions from Space Over India…", *J. Indian Soc. Remote Sensing* 52(9), 2024. doi:10.1007/s12524-024-01925-y
- **[S59]** IIRS (ISRO), "Geospatial technology for greenhouse gas monitoring", 18 Aug 2025 (EMIT, Ghazipur): https://science.iirs.gov.in/?iirs_pdf=1&post_id=1775
- **[S62]** Singh et al., "Open dumping site and health risks to proximate communities in Mumbai", *Clinical Epidemiology and Global Health* 9, 2021. doi:10.1016/j.cegh.2020.06.008
- **[S63]** Kumari, Kaur & Gupta, "Extent of Groundwater Contamination… Unlined Landfill Site of Delhi", *Environmental Claims Journal* 31(2), 2018. doi:10.1080/10406026.2018.1543825
- **[S64]** Parida, Bansal, Datta & Ramana, "Geoenvironmental characterization of minus 6mm fraction…", 9th ICEG, 2023 (conference paper, no DOI checked): https://www.issmge.org/uploads/publications/116/117/ICEG2023-270.pdf
- **[S68]** "Contaminants in soil-like material recovered by landfill mining from five old dumps in India", *Process Safety and Environmental Protection* (abstract page only; DOI not checked): https://www.sciencedirect.com/science/article/abs/pii/S0957582019318464

### Tools that were unavailable or limited (reported, not filled with guesses)

- **OpenAlex:** anonymous search paused, so the literature trend count was not measured.
- **Google Patents keyword search:** needs a Google Cloud key; we searched by patent number only.
- **Exa search:** hit its free rate limit late in the session.
- **IP India:** not searched.
- **idea-reality duplicate check:** returned unrelated DevOps tools, so its score was ignored.
