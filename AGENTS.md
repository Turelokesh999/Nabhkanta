# Rules for every AI agent and every person

These rules are mandatory for every task, however small. `CLAUDE.md` points here, so both stay the same. Only P4 changes this file.

## 1. Before you start
1. Find out who you are working for: **P1, P2, P3 or P4**. If you were not told, ask. Never guess.
2. Read `plan.md` sections 0 to 5, then that person's section. P4 also reads `contracts.md`.
3. Pick one row in `features.csv` that belongs to that person.
4. Check the tools: `git config user.name`, `git config user.email`, `gh auth status`. If `gh` is missing or logged out, do the work, push, and give the person the pull request link to open by hand.

## 2. Branches
- Start every task from fresh `main`:
  ```
  git checkout main && git pull origin main
  git checkout -b <branch>
  ```
- **Never commit or push to `main`.** There are no exceptions, not even a typo.
- One branch per feature **and** per sub-feature. One task per branch.

| Type | Pattern | Example |
|---|---|---|
| Feature | `feat/<owner>-<feature-id>-<short-name>` | `feat/p1-f23-totals-bar` |
| Sub-feature | `feat/<owner>-<feature-id><letter>-<short-name>` | `feat/p4-f01a-drap-ingest` |
| Bug fix | `fix/<owner>-<bug-id>-<short-name>` | `fix/p4-b-p2-01-broken-link` |
| Docs, plans, rules | `docs/<owner>-<short-name>` | `docs/p4-update-schedule` |

## 3. Commits
- Commit each small piece as soon as it works. Never one giant commit at the end.
- Format: `<type>(<scope>): <clear description>`. Types: `feat`, `fix`, `docs`, `test`, `chore`, `refactor`.
- Before **every** commit, run `git status` and `git diff --staged`. Look for secrets, temporary files, cache folders and files that are not yours.
- Stage files by name. Do not use `git add .` or `git add -A`.

## 4. Pull requests
- Every feature, sub-feature and fix gets its own PR, even a one-line change.
  ```
  git push -u origin <branch>
  gh pr create --base main --title "feat(F01a): save DRAP snapshot" --body-file <file>
  ```
- The title uses the commit format with the feature ID as the scope.
- Fill in every part of `.github/pull_request_template.md`. Write `None` where nothing applies.
- **Only P4 merges.** An agent merges only when P4 asks for that PR in the current session.
- Never merge broken code. Never use `git push --force` on `main` or on any branch someone else uses.

## 5. Who may edit what

| Owner | May edit |
|---|---|
| P1 | `web/list/` |
| P2 | `web/pages/` |
| P3 | `web/tools/` |
| P4 | Everything else. Teammates' folders only on a `fix/` branch |

- Everyone may also edit **their own rows** in `features.csv` and `bugs_and_risks.csv`.
- In those two files, never touch a `LOCK` row, never sort, and never save from Excel.
- Never quietly change `contracts.md`, `mocks/` or someone else's folder. If a contract must change: stop, write down why, and open a small PR with only that change first.
- Never change a `*.test.html` file or anything in `web/shared/` to make a check pass. If a check looks wrong, tell P4. Only P4 changes them, in a separate PR.
- Change only what the task needs. No extra features, no tidying of nearby files.
- If the task seems to need a file you do not own, stop and tell the person.

## 6. Checks before a pull request
- Run the checks in the task's "Done when" list and paste the real output into the PR.
- For a website part, the test page must say "All N checks pass". Open the page to see it, and never claim it without looking.
- P4 also runs `web/shared/all-tests.html` and, once they exist, `python -m unittest discover pipeline/tests` and `python pipeline/validate.py web/data`.
- Fix failures first. If something cannot be fixed, open the PR as a draft and say so.
- **Never invent** test results, numbers, quotes, links or API responses. Mark anything you could not check `[UNVERIFIED]`.
- In the same PR, set your row in `features.csv` to the status that will be true once it is merged: `Not Started`, `In Progress`, `Blocked`, `Needs Fix` or `Done`.
- Found a problem? Fill one of your own `Empty` rows in `bugs_and_risks.csv`, with status `Open`.

## 7. Secrets and large files
- Never commit `.env`, keys, tokens, passwords, or personal details such as drivers' names or vehicle numbers.
- Never commit `data/cache/` or any file over 5 MB. Update `.gitignore` and `.env.example` instead.
- If a secret is ever pushed, tell P4 at once. Deleting the file is not enough: the key must be cancelled.

## 8. Product rules
- Never call a site, city or contractor fraudulent, fake, lying or false. Use the three verdicts: Consistent, Inconsistent, Cannot tell.
- Every number shown to a visitor needs a source.
- Sample values are labelled as samples and never attached to a real place.
- The website never calls an outside data server during the demo.
- Never change a threshold just to get a nicer verdict.

## 9. When you finish
Tell the person, in a few lines: what changed, what you checked and the result, what is not verified, and the PR link.
