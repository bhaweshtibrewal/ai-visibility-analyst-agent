<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="AI Visibility Analyst Agent: Learn whether AI assistants name you and whether last month's rise was real. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# AI Visibility Analyst: find out what AI tells people about you

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Learn whether AI assistants name you and whether last month's rise was real.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.2" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/ai-visibility-analyst-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the invented worked example: a rise of 17 points looks like success, then the test on every question says it cannot tell." width="100%"></picture></p>

</div>

**AI Visibility Analyst Agent** is a free, open-source AI agent skill. It tells you whether AI assistants name your product, what they get wrong, who is named instead and whether that really changed since last time. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

**Your brand went from 4 to 6 of 12 answers. Did the new pages work?** Half an hour of pasting a month gives you the numbers. The
script then says what most reports leave out:

```text
$ python3 answer_check.py score nov/sheet.csv --previous oct/sheet.csv
| EngineA | 6/12 (50%) | 50% to 50% | +17 pts | ...
| EngineB | 3/12 (25%) | 0% to 50%  | -25 pts | ...
Change since the last run: CANNOT TELL. 8 pairs of question and engine: 2 up, 3 down, 3 equal. A change this
large comes up by chance in 100 of 100 cases. At least 6 pairs must move the same way and none back.
```

Shortened, on the invented sheets in `examples/`. `plan --quick` prepares 18 questions for two assistants and one file to paste the
answers into. No engine is called and no chat is scraped.

## What it does

<h3>Named, linked or left out</h3>

<img align="right" src="assets/row-1.svg" alt="Named, linked or left out: a captured run" width="470">

For each AI engine: how often it names you, how that moved and which rival it named instead.

<br clear="all">

<h3>Wrong facts word for word</h3>

<img align="right" src="assets/row-2.svg" alt="Wrong facts word for word: quoted from the worked example" width="470">

A false sentence about you is quoted, with the fact it gets wrong.

<br clear="all">

<h3>A missing answer is not a miss</h3>

<img align="right" src="assets/row-3.svg" alt="A missing answer is not a miss: a captured run" width="470">

It reads the answers you saved and counts the gaps apart, so a skipped question never lowers your score.

<br clear="all">

<h3>The same questions every month</h3>

<img align="right" src="assets/row-4.svg" alt="The same questions every month: a captured run" width="470">

One command copies last month's questions and engines into a new sheet, so the numbers can be compared.

<br clear="all">

**What it won't do:** getting the brand onto the pages that answers rest on (use the [AI Search Strategist Agent](https://github.com/bhaweshtibrewal/ai-search-strategist-agent)) or on-page fixes (use the [SEO Specialist Agent](https://github.com/bhaweshtibrewal/seo-specialist-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. **A half-hour run.** Four buyer questions asked twice in two assistants and one about the brand: 18 answers, one file to paste into.
2. **Named, linked and at which place in the list**, filled in from the saved answers.
3. **More, less or CANNOT TELL.** An exact test on each question in each engine, so chance is not sold as progress.
4. **Wrong facts word for word**, judged against one sheet of facts.
5. **Who is named instead of you.**
6. **A fixed set.** Next month asks the same questions with one command.
7. **The large version** with six engines when you need it.

**What the script does not see:** `answer_check.py` cannot tell the brand from an ordinary word at the start of a sentence, such as "Aim for clear docs". Read those answers.
It counts only full links that start with http as cited, not a domain written as plain text. It does not know that an engine changed its model.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/ai-visibility-analyst-agent
cd ai-visibility-analyst-agent/examples
python3 ../skills/ai-visibility-analyst-agent/scripts/answer_check.py score nov/sheet.csv --previous oct/sheet.csv | grep '|' | cut -d'|' -f2,3,5,9
python3 ../skills/ai-visibility-analyst-agent/scripts/answer_check.py plan --from oct/ --out dec
python3 ../skills/ai-visibility-analyst-agent/scripts/answer_check.py detect check/sheet.csv --brand Quillnest --domain quillnest.example
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/ai-visibility-analyst-agent
```

Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add ai-visibility-analyst -- npx -y bhaweshtibrewal-crew --only ai-visibility-analyst-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run</b></summary>

## First run

You get a first result from what you paste or point at, before any question. Then the skill reads `.crew/profile.md` (shared
by every crew member) and `.crew/ai-visibility-analyst-agent.md` if they exist, asks at most 3 short questions with defaults and offers to
save the answers: the category in the words of buyers, the site and which two assistants the buyers use. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Do AI assistants mention us when people ask for tools like ours?"
- "Run this month's AI visibility check."
- "Which brands does ChatGPT recommend instead of us?"
- "Set up a repeatable way to track our share of AI answers."
- "Perplexity says the wrong thing about our pricing. How widespread is it?"

## Example prompts

```text
We went from 4 to 6 of 12 answers since last month. Is that real? The two sheets are in runs/.

Set up a monthly check of whether AI assistants recommend us for docs hosting. Our brand is Example, domain example.com.

Here are this month's saved answers in runs/2026-02. Score them against January.

Which brands do the AI engines name instead of us, and what should we fix first?

Plan this month's AI answer check from last month's run folder, with three repeats per question. Show the reach range.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

AI Visibility Analyst Agent is one folder in the open Agent Skills format (`skills/ai-visibility-analyst-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install ai-visibility-analyst-agent@bhaweshtibrewal` or copy `skills/ai-visibility-analyst-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/ai-visibility-analyst-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/ai-visibility-analyst-agent
mkdir -p ~/.agents/skills && cp -R ai-visibility-analyst-agent/skills/ai-visibility-analyst-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is AI Visibility Analyst Agent?

AI Visibility Analyst Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It tells you whether AI assistants name your product, what they get wrong, who is named instead and whether that really changed since last time.

### Is AI Visibility Analyst Agent a Claude skill?

Yes. AI Visibility Analyst Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does AI Visibility Analyst Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does AI Visibility Analyst Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/ai-visibility-analyst-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can AI Visibility Analyst Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### Does it call ChatGPT, Perplexity or other AI engines itself?

No. The script uses only the Python standard library and never calls an AI engine. A person asks each question in a fresh chat and saves the full answer; the script plans, pre-fills and scores.

### How are the numbers kept comparable month to month?

The question set and its flags are saved in `run.json` and reused with `--from`. Each question is asked N times (`--repeats 3`), so reach is reported with its range across repeats.

### Is AI Visibility Analyst Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install ai-visibility-analyst-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/ai-visibility-analyst-agent
/plugin install ai-visibility-analyst-agent@ai-visibility-analyst-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/ai-visibility-analyst-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/ai-visibility-analyst-agent
cp -R ai-visibility-analyst-agent/skills/ai-visibility-analyst-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/ai-visibility-analyst-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/ai-visibility-analyst-agent/SKILL.md
    the workflow (Agent Skills format)
skills/ai-visibility-analyst-agent/references/
    tables, templates and the worked example
skills/ai-visibility-analyst-agent/scripts/
    the scripts the skill runs
tests/                            offline tests: python3 tests/run_all.py
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic turns off checks that only apply to video-study repos
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only
pip install skills-ref && agentskills validate skills/ai-visibility-analyst-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/ai-visibility-analyst-agent/issues/new?template=agent-got-it-wrong.yml&agent=AI%20Visibility%20Analyst%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/ai-visibility-analyst-agent/edit/main/skills/ai-visibility-analyst-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`.

AI Visibility Analyst Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
