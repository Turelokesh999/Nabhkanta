# Start here: P1, P2 and P3

You do not need to know how to code, and you never wait for anyone. If something breaks, P4 fixes it.

## What we are making
A website that checks whether India's dumpsite clean-up numbers add up. Each site gets one answer: **Consistent**, **Inconsistent** or **Cannot tell**.

## Your job

| You are | You do | Your folder | Your instructions |
|---|---|---|---|
| **P1** | Draw dumpsite outlines and collect map facts | `team/p1/` | `plan.md`, section 6 |
| **P2** | Build simple web pages and designs | `web/pages/` | `plan.md`, section 7 |
| **P3** | Check sources, write the story, slides and test sheet | `team/p3/` | `plan.md`, section 8 |

Only change files in your own folder, plus your own rows in `features.csv` and `bugs_and_risks.csv`.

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
   git checkout -b feat/p1-f21-outlines-batch-1
   ```
4. Do the task. Tick off its "Done when" list.
5. In `features.csv`, change your row from `Not Started` to `Done`. Use Notepad, not Excel. Leave the `LOCK` rows alone.
6. Save it to your branch. Name each file or folder you changed:
   ```
   git status
   git add team/p1/outlines team/p1/log_batch_1.csv features.csv
   git commit -m "feat(F21): add outlines for ten sites"
   git push -u origin feat/p1-f21-outlines-batch-1
   ```
7. Git prints a link. Open it, fill in the form, and press **Create pull request**. Do not merge it. P4 does that.

Then start your next row. You do not need to wait for P4. In a long task, repeat step 6 whenever a part works.

**Never push to `main`.**

**CSV files:** open `features.csv` and `bugs_and_risks.csv` only in Notepad. For the CSV files in your own folder, Google Sheets or Excel is fine. Save as CSV (UTF-8), keep the column names, and check that dates still look like `2026-12-18`.

## Using an AI helper (ChatGPT, Gemini, Copilot, Cursor, Claude)
Give it `AGENTS.md` and `plan.md`, then paste this with your own letter and task:

> I am P1. Follow AGENTS.md and plan.md. Do only task F21. Only change files in my folder and my own rows in features.csv. Never invent links or numbers. If you cannot check something, write [UNVERIFIED].

Check its work yourself. An AI can invent links, quotes and map positions.

## Without Git
1. Open the repo on github.com and go to your folder.
2. Choose **Add file**, then **Upload files**, and drop your files in.
3. Choose **Create a new branch for this commit and start a pull request**, type the branch name, and submit.

If that fails too, send P4 a zip of your folder.

## Stuck?
- **45 minutes on one thing is the limit.** Write `not_found`, `unsure` or `[NEEDS VERIFICATION]`, say what you tried, and go on.
- **Found a problem?** Fill one of your `Empty` rows in `bugs_and_risks.csv`, or message P4: what you did, what happened, and a screenshot.
