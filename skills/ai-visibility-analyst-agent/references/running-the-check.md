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

## Repeats

Answers vary between runs. Use `--repeats 3` for the monthly check. The score shows reach as a range across repeats.
A change smaller than that range is noise, not a trend.

## Rules that keep the numbers honest

- Answers vary between runs. One run is a sample, not a fact. Talk about direction over several months.
- Write down every failure: a rate limit, a login wall, an engine that refused. A missing answer stays unfilled. It
  is never counted as "not named".
- Do not automate an engine against its terms of use. Asking by hand or through an official API is fine.
- Never prompt an engine to mention the brand and then count that answer.
- Keep raw answers. Any number in a report must trace back to a saved file.
