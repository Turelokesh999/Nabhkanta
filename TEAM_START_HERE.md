# Start here: P1, P2 and P3

Everyone has a coding job, split into small parts. You never wait for anyone, and if something breaks, P4 fixes it.

## What we are making
A website that checks whether India's dumpsite clean-up numbers add up. Each site gets one answer: **Consistent**, **Inconsistent** or **Cannot tell**.

## Your job

| You are | You build | Your folder | Your instructions |
|---|---|---|---|
| **P1** | The site list: table, filter, totals, chart, download, search | `web/list/` | `plan.md`, sections 5 and 6 |
| **P2** | Info pages, site card, five checks, evidence sheet | `web/pages/` | `plan.md`, sections 5 and 7 |
| **P3** | Two calculators, image slider, three charts | `web/tools/` | `plan.md`, sections 5 and 8 |

Only change files in your own folder, plus your own rows in `features.csv` and `bugs_and_risks.csv`.

## How a part works
Each part has an empty code file and a test page. Try it now: double-click `web/list/totals-bar.test.html`. You will see red `FAIL` lines. Your job is to write code until it says **"All checks pass"**, and then make it look good. You need only a browser and a text editor.

## Set up once
1. Install Git: https://git-scm.com/downloads
2. Open a terminal and run these, with your own name and GitHub email:
   ```
   git clone https://github.com/Turelokesh999/Nabhkanta.git
   cd Nabhkanta
   git config user.name "Your Name"
   git config user.email "your-github-email"
   ```
3. The repo is private, so Git asks you to sign in to GitHub in the browser.

No Git? Go to "Without Git" below.

## Every task, the same seven steps
1. Get the latest files:
   ```
   git checkout main
   git pull origin main
   ```
2. Open `features.csv` in Notepad. Find your first row marked `Not Started`.
3. Make the branch named in your task in `plan.md`:
   ```
   git checkout -b feat/p1-f21-sites-table
   ```
4. Write the code in your `.js` and `.css` files until the test page is green. Never change the `.test.html` file.
5. In `features.csv`, change your row from `Not Started` to `Done`. Use Notepad, not Excel. Leave the `LOCK` rows alone.
6. Save it to your branch. Name each file you changed:
   ```
   git status
   git add web/list/sites-table.js web/list/sites-table.css features.csv
   git commit -m "feat(F21): add table of all sites"
   git push -u origin feat/p1-f21-sites-table
   ```
7. Git prints a link. Open it, fill in the form, and press **Create pull request**. Do not merge it. P4 does that.

Then start your next row. You do not need to wait for P4. In a long task, repeat step 6 whenever a part works.

**Never push to `main`.**

## Using an AI helper (ChatGPT, Gemini, Copilot, Cursor, Claude)
Give it `AGENTS.md` and `plan.md`, then paste this with your own letter and task:

> I am P1. Follow AGENTS.md and plan.md sections 5 and 6. Do only task F21. Edit only web/list/sites-table.js and web/list/sites-table.css. The checks in web/list/sites-table.test.html must all pass, and you must not change them.

If the AI cannot see your files, also paste in `web/shared/helpers.js`, your `.js` file and your `.test.html` file. When a check fails, paste the red line back to the AI.

Check its work yourself: open the test page and look at the part.

## Without Git
1. Open the repo on github.com and go to your folder.
2. Choose **Add file**, then **Upload files**, and drop your files in.
3. Choose **Create a new branch for this commit and start a pull request**, type the branch name, and submit.

If that fails too, send P4 a zip of your folder.

## Stuck?
- **45 minutes on one thing is the limit.** Set your row to `Needs Fix`, push what you have, open the PR, and start the next part. P4 finishes it.
- **Found a problem?** Fill one of your `Empty` rows in `bugs_and_risks.csv`, or message P4: what you did, what happened, and a screenshot.
