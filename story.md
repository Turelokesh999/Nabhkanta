# Nabhkanta: the story behind the demo

**Team:** No More Hacks · **Event:** Parallax Hackathon 2026 · **Live site:** https://nabhkanta.vercel.app

> Meera is a fictional auditor. Every site, number and screen in this story is real and comes from the project's own data (snapshot of 17 Dec 2026).

## 1. The problem, and who has it

Meera is an environment auditor. Under India's Solid Waste Management Rules 2026 (Rule 15(10)), every dumpsite must be audited every year by the state pollution control board or a registered environment auditor. India has **2,607 dumpsites holding 31.35 crore tonnes** of old waste (The Indian Express, 11 Nov 2026).

On Monday her desk gets a claim: **46.03 lakh tonnes cleared from Ghazipur, Delhi.** The Ghazipur contract pays by "weight of material leaving the site × rate per tonne" (MCD tender, 2022). But those tonnes are reported by the city or its contractor. Meera gets spreadsheets, PDFs and a dashboard. She cannot climb every mound, so most claims are simply trusted.

**Target users:** auditors, State Pollution Control Boards and MoHUA's national legacy-waste programme (DRAP), the people who must check these claims every year.

![The home page: a map of 81 dumpsites and the three verdicts](./demo_assets/screenshots/01-home-map-and-verdicts.png)

## 2. The solution

Nabhkanta is "a weighbridge in the sky". It takes the government's own figures and tests every claim against other official papers, the laws of physics and the view from space. Each site gets one of three answers: **Consistent**, **Inconsistent** or **Cannot tell**. A verdict says whether the figures fit together. It never accuses anyone.

![Ghazipur: the verdict and the claim](./demo_assets/screenshots/09-ghazipur-verdict-and-claim.png)

## 3. Key features

- **Five checks on every claim.** T1 Records (do the official papers agree?), T2 Physics (could that much waste fit on that land?), T3 Land (does it still look like an open dump from space?), T4 Activity (radar) and T5 Height (NASA's ICESat-2 laser, against the ground before work began).
- **Before and after slider.** Yearly Sentinel-2 pictures of the site.
- **Who lives next to it.** People within 2 km (WorldPop 2020 estimate).
- **Where did the waste go?** Proof of disposal: where the cleared soil and stones went, if any public record says so.
- **One-page evidence sheet,** with a source behind every number.
- **All sites list** with filters, sorting, a state chart and a CSV download.

![The five checks](./demo_assets/screenshots/12-five-checks.png)
![Where did the waste go](./demo_assets/screenshots/14-where-did-the-waste-go.png)

## 4. Technology and implementation

```mermaid
flowchart LR
  A["Official dashboard (DRAP)<br/>saved with a date"] --> B["Python pipeline<br/>5 checks · 192 unit tests"]
  P["Court and CPCB papers"] --> B
  S["Sentinel-2 · ICESat-2 · WorldPop · OSM"] --> B
  B --> C["Plain data files (JSON)<br/>207 files, SHA-256 + OpenTimestamps"]
  C --> D["Website: plain HTML, CSS, JS<br/>no server, no login, works offline"]
```

- **AI:** a LightGBM model (250 trees) reads yearly Sentinel-2 pictures. On 20 whole sites it never saw in training (135,761 pixels), it scored **AUC 0.879**, against 0.668 for a simple bare-soil index.
- **Trust:** 192 unit tests guard the rules. Every evidence file is listed in `manifest.json` with a SHA-256 fingerprint and time-stamped with OpenTimestamps, so any later change would show.
- **Honest limits:** the radar check failed our own quality test, so it is switched off at all 81 sites. 49 sites say Cannot tell. We never loosen a threshold to get a nicer answer.

![The AI model card](./demo_assets/screenshots/16-ai-model-card.png)
![All part tests pass](./demo_assets/screenshots/24-all-part-tests-pass.png)

## 5. The working product: Meera's walkthrough

1. She searches for **Ghazipur**. The verdict is **Inconsistent**. A CPCB report to the National Green Tribunal (OA 481/2024) put the original waste at **140.00 lakh t**; the dashboard now says **111.83**.
2. She drags the slider from 2018 to today. The model measures **57.1 acres** of open dump in 2018-19 and **57.4 acres** in 2026-27 (± 7.2), so Land says **Cannot tell**.
3. A NASA laser crossed the mound on **27 May 2025**: 0.1 m lower, within its ± 2.9 m error. Height says **Cannot tell**, and explains why. About **4,02,000 people** live within 2 km.
4. Most of the 46.03 lakh t cleared is soil and stones (35.45 to 43.73 lakh t). We found **no public record of where it went.**
5. At **Bandhwari** there is one: a joint inspection by HSPCB and the Mines Department (20 June 2025, NGT OA 323/2025) found waste buried in pits at Dhauj, Faridabad. From space, that land changed more than 97 to 100% of 300 nearby fields: **Consistent with the record.**
6. Some claims break physics: **Nanded's** figures (7.14 lakh t on 2.5 acres, 3 m high) need **23.5 tonnes per cubic metre**. Rock is about 2.65.

![Before and after slider](./demo_assets/screenshots/10-before-after-slider.png)
![Mound height, then and now](./demo_assets/screenshots/17-mound-height-then-and-now.png)
![Bandhwari disposal pits](./demo_assets/screenshots/20-bandhwari-disposal-pits.png)
![Nanded physics check](./demo_assets/screenshots/21-nanded-physics-check.png)

## 6. Impact and future scope

Today Nabhkanta screens **81 dumpsites** from the national dashboard: **2 Consistent, 30 Inconsistent, 49 Cannot tell.** The 30 that don't add up tell an auditor where to send a drone or a field team first.

**Next:** all 2,607 dumpsites, a scan for new dumps nearby, and a fresh check after every official update.

Meera still visits sites. But now she knows which ones, and she walks in with the evidence.

![All sites list, Inconsistent only](./demo_assets/screenshots/07-list-inconsistent-only.png)
![Phone views](./demo_assets/screenshots/26-phone-360px-views.png)

## Storyboard (demo_video.mp4, 4:48)

| Timestamp | Section | Visual / B-roll / Screenshot | Voiceover script | On-screen text |
|---|---|---|---|---|
| 0:00–0:11 | Cold open | Split screen: red-graded auditor with paperwork and a ticking clock / Ghazipur page; freeze, impact | "Forty-six lakh tonnes of old waste, cleared from Ghazipur in Delhi. That's the official claim. Meera has to check it." | 46.03 lakh tonnes (count-up) · Is the waste really gone? |
| 0:11–0:16 | Title | EOxCloudless India map, slow push | "This is Nabhkanta. A weighbridge in the sky." | Nabhkanta · A weighbridge in the sky |
| 0:16–0:18 | Chapter | Kinetic card | — | 01 THE PROBLEM |
| 0:18–0:55 | Problem | Auditor in office; landfill with trucks; excavator; garbage truck; paperwork; trash; aerial city | s03–s05: rules, 2,607 sites, paid by the tonne, spreadsheets and PDFs, claims trusted | Rule 15(10) card · 2,607 · 31.35 crore t · Paid by the tonne… · Nobody outside the system checks where it went. |
| 0:55–0:56 | Chapter | Kinetic card | — | 02 THE SOLUTION |
| 0:56–1:18 | Solution | Home page in an angled browser over a blurred India map; three verdict banners | s06–s07: tests claims against papers, physics, space; three answers; never accuses | Other official papers · The laws of physics · The view from space |
| 1:18–1:20 | Chapter | Kinetic card | — | 03 KEY FEATURES |
| 1:20–1:48 | Features | Five checks with a spotlight on each row; who lives next to it; where did the waste go; evidence sheet | s08–s09: the five checks; people, disposal, evidence sheet | A source behind every number |
| 1:48–1:50 | Chapter | Kinetic card | — | 04 HOW IT WORKS |
| 1:50–2:27 | Tech | Code close-up; animated architecture diagram; Google Earth B-roll; model card + AUC bars; tests page; scrolling SHA-256 manifest | s10–s12: pipeline, plain HTML, offline; AI 0.88 vs 0.67; 192 tests, fingerprints | No server · No login · Works with the internet off · 192 · 207 files SHA-256 |
| 2:27–2:44 | Judge's objection | Question card; T4 radar not run; list of 49 Cannot tell | s13: missing data, radar switched off, never loosen a threshold | THE JUDGE'S OBJECTION · We never loosen a threshold |
| 2:44–2:46 | Chapter | Kinetic card | — | 05 LIVE DEMO |
| 2:46–4:04 | Demo | Live screen recordings: search, records check, slider, area chart, mound height, people, disposal, Bandhwari pits, Nanded physics; density bars | s14–s19: Meera's walkthrough | 140.00 vs 111.83 lakh t · 57.1 / 57.4 acres · Consistent with the record · 23.5 vs 2.65 t/m³ |
| 4:04–4:05 | Chapter | Kinetic card | — | 06 IMPACT AND WHAT'S NEXT |
| 4:05–4:33 | Impact | All-sites list; drone; city at dusk; drone controller | s20–s21: 81 screened, 30 don't add up; buyers; roadmap | 81 screened · 30 don't add up · NEXT: 1, 2, 3 |
| 4:33–4:42 | Close | Auditor at her laptop; India map | s22: "Meera still visits sites… Nabhkanta. A weighbridge in the sky." | Now she knows which ones. |
| 4:42–4:49 | End card | Logo, name, link, team, credits | — | nabhkanta.vercel.app · No More Hacks · Parallax Hackathon 2026 |

The full narration (663 words) is in [`demo_assets/video/vo_script.json`](./demo_assets/video/vo_script.json). Subtitles are in `demo_video.srt`. Credits for footage, music and sound are in [`demo_assets/CREDITS.md`](./demo_assets/CREDITS.md).
