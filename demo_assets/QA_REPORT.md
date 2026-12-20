# QA report (20 Dec 2026)

The site was run locally (`python -m http.server --directory web`) and tested in Chromium (Playwright) at 1920 px and 360 px widths.

## Results

| Check | Result |
|---|---|
| `python -m unittest discover pipeline/tests` | Ran 192 tests, OK |
| `python pipeline/validate.py web/data` | `web\data: 0 problems` |
| `web/shared/all-tests.html` | All 15 parts say "All N checks pass" |
| Browser QA script (home, list, every site page, info pages, both widths) | 110 pass, 1 fail (below) |
| Sideways scroll at 1920 and 360 px | None |
| Outside network requests during use | None |

Checked: map pins and tooltips, totals (81 / 2 / 30 / 49), 6 "biggest gaps" cards, search (suggests Ghazipur, "No site found", picking a suggestion opens the site), list page (81 rows, sort on 4 columns, verdict/state/text filters, Clear, quick buttons, CSV download of 31 lines for Inconsistent, state chart of 10 rows), every site page renders, before/after slider, JSON download, unknown-site message ("We have no site called …"), 6 info pages.

## Problems found

| # | Problem | Status |
|---|---|---|
| B-P4-21 | Home page site cards squeezed into two columns at wide screens | Fixed in PR #79 (not merged yet) |
| — | README totals out of date (said 0/30/51 and 113 tests) | Fixed in PR #80 (not merged yet) |
| — | `tools/image-slider.test.html` asks for `tools/data/a.jpg` and `b.jpg`, which do not exist (404). The test still passes; only the test page is affected. Test files are locked, so this is left for P4. | Open, not fixed |
| — | Live site https://nabhkanta.vercel.app is older than PR #78: Bandhwari has no "Where did the waste go?" there. Needs a redeploy. | Open |

## Screenshots

26 screenshots at 1920x1080 are in `demo_assets/screenshots/`.
