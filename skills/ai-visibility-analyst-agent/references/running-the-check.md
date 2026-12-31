# Running the check

## Each month

1. `answer_check.py plan ... --out runs/<yyyy-mm>` into a new folder. Never edit a past run.
2. For every row, open a fresh chat. Sign out or use a private window where the engine allows it, so past chats and
   personalisation do not leak in. Note the mode (for example search on or off) if the engine offers one, and keep
   it the same each month.
3. Paste the question word for word. Save the whole answer, links included, to the `answer_file` path in the sheet.
   Save first, judge later.
4. `answer_check.py detect runs/<yyyy-mm>/sheet.csv --brand "<name>" --alias "<other spelling>" --domain <domain>`
   pre-fills `named`, `cited` and `cited_url`. Check a few by eye. Name matching misses misspellings.
5. Fill `accurate` on brand rows (y, partly or n) and `named_instead` on reach rows (names split by `;`).
6. `answer_check.py score runs/<yyyy-mm>/sheet.detected.csv --previous runs/<last>/sheet.detected.csv --out score.md`.

## Engine log (one row per engine per run)

Keep `runs/<yyyy-mm>/engine-log.csv` so month-to-month changes can be explained.

| engine | mode or model | signed in or out | region | date | repeats | failures or refusals |
|---|---|---|---|---|---|---|
| EngineA | default | out | EU | 2026-11-03 | 3 | none |

A change in any column other than date breaks comparability for that engine. Say so in the score note.

## How large must a change be?

The repeats of one question in one engine are alike, so ten answers to one question are not ten pieces of evidence. `score
--previous` compares pairs: one question in one engine, this run against the last. If nothing changed, each pair could as well
have gone the other way. The script counts all those ways.

| Pairs that moved, all one way | A change like this by chance, of 100 cases | What you may say |
|---|---|---|
| 3 | 25 | Nothing |
| 4 | 13 (12.5) | Nothing |
| 5 | 6 | Nothing yet. Ask again next month |
| 6 | 3 | Named more often (or less often) |
| 8 | under 1 | The same, with more confidence |

Computed: 2 divided by 2 to the power of the number of pairs. Every pair that moves back makes it weaker. The line at 5 of 100
is a custom, not a law. Two things it cannot know: an engine that got a new version and a day with odd answers.

The quick run has 8 pairs (4 questions, 2 engines). It shows a large change only. For smaller ones ask more questions, not more
repeats.

## Rules that keep the numbers honest

- Answers vary between runs. One run is a sample, not a fact. Talk about direction over several months.
- Write down every failure: a rate limit, a login wall, an engine that refused. A missing answer stays unfilled. It
  is never counted as "not named".
- Do not automate an engine against its terms of use. Asking by hand or through an official API is fine.
- Never prompt an engine to mention the brand and then count that answer.
- Keep raw answers. Any number in a report must trace back to a saved file.
