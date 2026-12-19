# Demo checklist

A first version, so we always have one. Improve it together after the feature freeze. Replace every `[...]` with a real, checked value before rehearsing.

## Three-minute script

| Time | On screen | Say |
|---|---|---|
| 0:00 | Home page, map | "Cities publish how much old waste they have cleared from dumpsites. Nobody outside can easily check. Nabhkanta does, using only public data." |
| 0:25 | Map, verdict colours | "Each of these 81 sites gets one of three answers: Consistent, Inconsistent or Cannot tell. Right now 30 do not fit together." |
| 0:45 | An Inconsistent site (Ghazipur) | "Here is what officials recorded, and here is why it does not add up: a CPCB report to the Green Tribunal gave 140 lakh tonnes as the original waste, and the dashboard now says 111.83 lakh tonnes. We also list innocent reasons, such as a wrong unit. We accuse nobody." |
| 1:20 | Image slider on a Delhi site (Ghazipur) | "This is the same ground from space, 2018-19 and 2026-27. Our model marks what still looks like open dump." |
| 1:50 | Height panel (T5 gate passed) | "A NASA laser crossed this mound in May 2025. Compared with 2011-15, the surface is 0.1 metres lower, which is within the error of 2.9 metres, so this check cannot tell." |
| 2:10 | A Cannot tell site | "Here we say we cannot tell, and why. A tool that always has an answer is not an honest auditor." |
| 2:30 | Evidence sheet | "Every site has a one-page sheet with a source behind every number. Anyone can check our work." |
| 2:50 | Home page | "Nabhkanta: a weighbridge in the sky." |

If a gate failed, skip that row and spend the time on the evidence sheet.

## Likely questions

| Question | Answer |
|---|---|
| Isn't bare ground mistaken for waste? | Yes, it can be. So the land check alone never makes a site Inconsistent. |
| How accurate is the AI? | On sites it had never seen, AUC was 0.88. A simple bare-soil index scored 0.67. |
| What if the number is just a typing error? | Very possible, and we say so on the page. The public record still needs fixing. |
| Are you accusing cities of fraud? | No. We show where public figures do not fit together, and possible innocent reasons. |
| Can a satellite weigh waste? | No. It shows surface and height. We test whether the claimed tonnage is possible. |
| Why so many "Cannot tell"? | Satellite checks run on only some sites, and we prefer no answer to a wrong one. |
| Is the data live? | It is a saved copy with its date shown. The pipeline can run again at any time. |
| Who would use it? | Tribunals, auditors, city officials checking their contractors, journalists and residents. |
| What is next? | More outlines, then all listed dumpsites, then a check after each official update. |

## Offline check (with Wi-Fi off)
- [ ] The start script opens the site on the demo laptop.
- [ ] The map shows 81 pins on the plain background.
- [ ] Three site pages open, one per verdict.
- [ ] The image slider works.
- [ ] The evidence sheet opens and prints to PDF.
- [ ] The backup video plays.
- [ ] A copy of everything is on a USB stick and on a second laptop.

## Before submission
- [ ] No "Sample data" banner anywhere.
- [ ] The verdict totals add up to 81.
- [ ] Every number in the slides matches the website.
- [ ] Ten findings picked at random were traced by hand to their source.
- [ ] None of these words appear about a site: fraud, fake, scam, lie, false.
- [ ] Credit lines are shown for the satellite and map data.
- [ ] Every link works on the public site.
- [ ] It works on a real phone.
- [ ] The laptop is charged, notifications are off, and browser zoom is 100%.
- [ ] Submission time, format and link access are confirmed.
