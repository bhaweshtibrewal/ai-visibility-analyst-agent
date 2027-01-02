# Changelog

All notable changes to AI Visibility Analyst Agent are listed here. Versions follow semantic versioning.

## v0.6.4

- `detect` now counts the list position among the options only. Before, the points written under each option were counted too: the second option with two points above it came out as 4.

## v0.6.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.2

- The page has a new title: "AI Visibility Analyst: find out what AI tells people about you". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.1

- Fixed: `split` lost an answer you had saved by hand when one name stood twice in `paste-here.txt`, for example because an answer quoted that line. The second copy in the same second replaced the first one, although the script said twice that the old file was kept. It now stops before it saves anything and names the line.
- Fixed: `score --out` wrote over any file, also over the sheet it had just read with your judgements in it. It refuses the sheets it reads and keeps a dated copy of any other file.
- Fixed: `plan` replaced `questions.md` and `run.json` without a copy when `sheet.csv` was missing.
- Fixed: a sheet from somebody else could make `detect` read a file outside its folder, and `split` could write into another folder through a link. Both are refused, a file outside counts as missing.

## v0.6.0

- New: `plan --quick` prepares 18 answers in two assistants and one file to paste them into. `split` cuts that file into the answer files.
- New: `score --previous` ends with MORE NAMED, LESS NAMED or CANNOT TELL. It is an exact test on pairs of question and engine, so a rise that chance explains is no longer shown as progress.
- New: `references/running-the-check.md` has a table of how large a change must be.
- Changed: `SKILL.md` is shorter and starts with a result. The set-up asks 3 questions in place of 5.

## v0.5.1

Fixes to `answer_check.py`. If your brand is also an ordinary word, run `detect` on last month's answers again before you compare: that reach was too high.

- Fixed: a brand called "Aim" counted as named when an answer said "our aim is to help". Only the brand's own spelling counts now. The same letters in another case leave the cell empty and the row is listed for you to judge.
- Fixed: `yes`, `TRUE` or `x` in the sheet was counted as no or left out. They are read in any case. A word it cannot read is named, left out of the numbers and gives exit 1.
- Fixed: `detect` without `--domain`, or with a full address such as `https://www.example.com`, marked every row as not cited. A full address works now and without a domain the cell stays empty.
- Fixed: a link to another site with your domain in its path counted as a link to you.
- Fixed: a sheet with no judged rows, no rows or no saved answers passed. That is now exit 2.
- Fixed: a sheet saved by Excel could not be read.
- `--force` keeps the old sheet as a dated copy, because it can hold judgements made by hand.

## v0.5.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- Corrected the worked example: with 4 non-brand questions a repeat can only score 0, 25, 50, 75 or 100%, so the range is 25% to 75%, not 33% to 67%.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `ai-visibility-analyst-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
