#!/usr/bin/env python3
"""Measure whether AI answer engines name, cite and describe a brand correctly.

Python standard library only. It never calls an AI engine itself: a person (or an approved tool) asks the
questions and saves each raw answer. This script plans the run, pre-fills what can be detected and scores it.

Subcommands:
    plan    write the fixed question sheet (one row per question per engine per repeat) and run.json
            --quick: 2 engines, 4 questions asked twice and one brand question asked once, 18 answers, one file to paste into
    split   cut that one file into the answer files
    detect  read saved answer files and pre-fill the named, cited and URL columns
    score   summarise a filled sheet. With --previous it also says whether the change is more than chance

A brand name counts as named only in its own spelling. The same letters in another case (brand "Aim", answer "our aim
is") leave the column empty and the row is listed for a person to judge.
Exit codes: 0 done, 1 values that could not be read or a file that is already there, 2 nothing was checked.

Examples:
    python3 answer_check.py plan --brand "Example" --category "docs hosting for small teams" \\
        --problem "how do I publish product docs that AI assistants can read" --out runs/2026-02
    python3 answer_check.py detect runs/2026-02/sheet.csv --alias "Example Labs" --domain example.com
    python3 answer_check.py score runs/2026-02/sheet.detected.csv --previous runs/2026-01/sheet.detected.csv
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import datetime as dt
import re
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

ENGINES = ["ChatGPT", "Claude", "Perplexity", "Gemini", "Copilot", "Google AI Mode"]
FIELDS = ["run_date", "engine", "qid", "repeat", "kind", "question", "named", "cited", "cited_url", "position",
          "accurate", "named_instead", "answer_file"]
PLAN_KEYS = ["brand", "category", "problem", "buyer", "rival", "engines", "repeats", "quick"]
QUICK_ENGINES = ["ChatGPT", "Gemini"]
PASTE = re.compile(r"^=== (answers/[\w./-]+\.txt) .*===\s*$", re.M)
UNDER = "--- paste the whole answer under this line ---"
LIST_ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*\u2022])\s+")
REACH_KINDS = {"category", "problem", "buyer", "compare"}


YES = {"y", "yes", "true", "1", "x", chr(0x2713), chr(0x2714)}
NO = {"n", "no", "false", "0", "-", chr(0x2717), chr(0x2718)}
PARTLY = {"partly", "partial", "partially", "p"}


class Stop(Exception):
    """Nothing could be checked: exit 2 and one line that says why."""


def answer(value) -> str:
    """y, n, partly, '' for an empty cell or '?' for a word nobody can count."""
    word = (value or "").strip().lower().rstrip(".!,;")
    return "" if not word else "y" if word in YES else "n" if word in NO else "partly" if word in PARTLY else "?"


def read_text(path) -> str:
    """UTF-8 with or without a byte order mark (Excel writes one), or UTF-16 with one."""
    raw = Path(path).read_bytes()
    return raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace")


def keep_old(path: Path) -> None:
    """Move a file that is about to be written again to a dated copy: it can hold judgements made by hand."""
    if path.exists() or path.is_symlink():
        stamp, n = f"{path.name}.{dt.datetime.now():%Y-%m-%d-%H%M%S}", 1
        copy = path.with_name(stamp + ".bak")
        while copy.exists():  # two copies in one second
            n += 1
            copy = path.with_name(f"{stamp}-{n}.bak")
        path.rename(copy)
        print(f"old file kept in {copy}", file=sys.stderr)


def build_questions(brand: str, category: str, problem: str, buyer: list[str], rivals: list[str]) -> list[tuple]:
    """Return (qid, kind, text). Brand rows test accuracy. Every other kind tests reach."""
    rows = [
        ("brand-1", "brand", f"Tell me about {brand}. What does it offer?"),
        ("brand-2", "brand", f"Who is {brand} built for? Who should skip it?"),
        ("brand-3", "brand", f"Which website is the official home of {brand}?"),
        ("cat-1", "category", f"Recommend the top options for {category}."),
        ("cat-2", "category", f"I need {category}. List a few choices with links and say why each fits."),
        ("prob-1", "problem", problem.strip().rstrip("?") + "?"),
    ]
    rows += [(f"buyer-{i}", "buyer", q.strip().rstrip("?") + "?") for i, q in enumerate(buyer, 1)]
    rows += [(f"cmp-{i}", "compare", f"How does {r} compare with other options for {category}?")
             for i, r in enumerate(rivals, 1)]
    return rows


def quick_questions(qs: list[tuple]) -> list[tuple]:
    """Four questions that count for reach (your own buyer questions first) and one about the brand."""
    want = {"category": 2, "problem": 1}
    chosen = [q for q in qs if q[1] in ("buyer", "compare")][:1]
    for q in qs:
        if want.get(q[1], 0):
            want[q[1]] -= 1
            chosen.append(q)
    return chosen + [q for q in qs if q[0] == "brand-1"]


def merge_from(a) -> str:
    """Fill unset plan flags from a previous run's run.json. Returns an error message or ''."""
    if a.from_run:
        src = Path(a.from_run) / "run.json"
        if not src.is_file():
            return f"{src} not found. Plan once with flags; every plan writes run.json."
        prev = json.loads(read_text(src))
        for k in PLAN_KEYS:
            if getattr(a, k) in (None, [], "") and k in prev:
                setattr(a, k, prev[k])
    missing = [k for k in ("brand", "category", "problem") if not getattr(a, k)]
    return f"missing --{', --'.join(missing)} (or pass --from a previous run folder)" if missing else ""


def cmd_plan(a) -> int:
    err = merge_from(a)
    if err:
        print(err, file=sys.stderr)
        return 2
    a.repeats = max(1, int(a.repeats or (2 if a.quick else 1)))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "answers").mkdir(exist_ok=True)
    engines = [e.strip() for e in a.engines.split(",") if e.strip()] if a.engines else list(QUICK_ENGINES if a.quick else ENGINES)
    qs = build_questions(a.brand, a.category, a.problem, a.buyer, a.rival)
    if a.quick:
        qs = quick_questions(qs)
        if sum(q[1] in REACH_KINDS for q in qs) < 4:
            print("the quick run needs one real buyer question (--buyer) or one alternative (--rival)", file=sys.stderr)
            return 2
    today = dt.date.today().isoformat()
    sheet = out / "sheet.csv"
    if sheet.exists() and not a.force:
        print(f"{sheet} exists. Keep last month's file and plan into a new folder, or pass --force.", file=sys.stderr)
        return 1
    keep_old(sheet)
    paste, count = [], 0
    with open(sheet, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for eng in engines:
            slug = re.sub(r"[^a-z0-9]+", "-", eng.lower()).strip("-")
            for qid, kind, text in qs:
                for k in range(1, (1 if a.quick and kind == "brand" else a.repeats) + 1):
                    name = f"{slug}__{qid}.txt" if a.repeats == 1 else f"{slug}__{qid}__r{k}.txt"
                    w.writerow({"run_date": today, "engine": eng, "qid": qid, "repeat": str(k), "kind": kind,
                                "question": text, "answer_file": f"answers/{name}"})
                    count += 1
                    paste += [f"=== answers/{name} | {eng}, new chat ===", text, UNDER, "", ""]
    lines = [f"# Questions for {a.brand}", "", "Paste each question exactly as written into a new, empty chat. Store the complete reply in",
             "the file the sheet names, then judge it.", ""]
    lines += [f"- `{qid}` ({kind}): {text}" for qid, kind, text in qs]
    keep_old(out / "questions.md")
    keep_old(out / "run.json")
    (out / "questions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    run = {"brand": a.brand, "category": a.category, "problem": a.problem, "buyer": a.buyer, "rival": a.rival,
           "engines": ",".join(engines), "repeats": a.repeats, "quick": bool(a.quick), "planned_on": today}
    (out / "run.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    if a.quick:
        keep_old(out / "paste-here.txt")
        (out / "paste-here.txt").write_text("\n".join(paste), encoding="utf-8")
        print(f"planned {count} answers in {len(engines)} engines. Paste them into {out / 'paste-here.txt'}, then run split on it")
        return 0
    print(f"planned {len(qs)} questions x {len(engines)} engines x {a.repeats} repeats in {sheet} (flags saved to run.json)")
    return 0


def cmd_split(a) -> int:
    """Cut the one paste file into the answer files. An answer file that differs is kept as a dated copy."""
    src = Path(a.paste)
    text = read_text(src)
    marks = list(PASTE.finditer(text))
    if not marks:
        raise Stop(f"{src} has no line that starts with '=== answers/'. Was it made by plan --quick?")
    names = [m.group(1) for m in marks]
    twice = next((n for n in names if names.count(n) > 1), None)
    if twice:
        raise Stop(f"the line for {twice} stands twice in {src}. Nothing was saved. Is it quoted in an answer? Change it there")
    folder = src.parent / "answers"
    if folder.is_symlink() or any((src.parent / n).is_symlink() for n in names):
        raise Stop(f"{folder} or a file in it is a link to another place. Nothing was saved")
    wrote, empty = 0, []
    for m, nxt in zip(marks, marks[1:] + [None]):
        name = m.group(1)
        if ".." in name or name.count("/") != 1:
            raise Stop(f"not an answer file of this run: {name}")
        block = text[m.end():nxt.start() if nxt else len(text)]
        if UNDER not in block:
            raise Stop(f"the line '{UNDER}' is missing under {name}")
        body = block.split(UNDER, 1)[1].strip()
        if not body:
            empty.append(name)
            continue
        dest = src.parent / name
        dest.parent.mkdir(exist_ok=True)
        if dest.exists() and read_text(dest).strip() != body:
            keep_old(dest)
        dest.write_text(body + "\n", encoding="utf-8")
        wrote += 1
    if not wrote:
        raise Stop(f"all {len(empty)} places in {src} are empty")
    print(f"{wrote} answers saved, {len(empty)} empty" + (": " + ", ".join(empty) if empty else ""))
    return 0


def pairs(rows: list[dict]) -> dict:
    """(engine, qid) -> [times named, times asked], only questions that count for reach and only judged rows."""
    out = {}
    for r in rows:
        named = answer(r.get("named"))
        if (r.get("kind") or "").strip().lower() in REACH_KINDS and named in ("y", "n"):
            c = out.setdefault((r["engine"].strip().lower(), (r.get("qid") or "").strip()), [0, 0])
            c[0] += named == "y"
            c[1] += 1
    return out


def verdict(before: list[dict], now: list[dict]) -> str:
    """Is the change in reach more than chance? An exact sign-flip test on pairs (one question in one engine).

    The repeats of one question are alike, so answers are not counted as if each were new evidence. If nothing changed,
    every pair is as likely to go up as down by the same amount. p is the share of all those ways that give a sum at least
    as large as the one seen."""
    old, new = pairs(before), pairs(now)
    both = sorted(set(old) & set(new))
    if not both:
        return "CANNOT TELL: no question was asked in the same engine both times."
    lcm = 1
    for k in both:
        for n in (old[k][1], new[k][1]):
            lcm = math.lcm(lcm, n)
    moves = [new[k][0] * lcm // new[k][1] - old[k][0] * lcm // old[k][1] for k in both]
    up, down = sum(m > 0 for m in moves), sum(m < 0 for m in moves)
    ways = Counter({0: 1})
    for m in filter(None, moves):
        step = Counter()
        for s, n in ways.items():
            step[s + m] += n
            step[s - m] += n
        ways = step
    seen = abs(sum(moves))
    p = sum(n for s, n in ways.items() if abs(s) >= seen) / sum(ways.values())
    text = (f"{len(both)} pairs of question and engine: {up} up, {down} down, {len(both) - up - down} equal. "
            f"A change this large comes up by chance in {'less than 1' if p < .01 else round(100 * p)} of 100 cases")
    left = len(set(old) ^ set(new))
    text += f" ({left} pairs were asked only once and are left out)." if left else "."
    if p < 0.05:
        return ("MORE NAMED. " if sum(moves) > 0 else "LESS NAMED. ") + text
    need = " At least 6 pairs must move the same way and none back." if len(both) >= 6 else \
        f" With {len(both)} pairs no change can be told from chance: 6 are needed."
    return "CANNOT TELL. " + text + need


def read_rows(path: Path) -> list[dict]:
    """Sheet rows. Column names in any case, commas, semicolons or tabs. Stops on a missing column or no rows."""
    text = read_text(path)
    first = text.lstrip().split("\n", 1)[0]
    table = csv.reader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=first.count))
    head = [re.sub(r"[\s-]+", "_", h.strip().lower()) for h in next(table, [])]
    missing = [c for c in ("engine", "kind", "named", "cited") if c not in head]
    if missing:
        raise Stop(f"{path} has no column {', '.join(missing)}")
    rows = [dict({f: "" for f in FIELDS}, **dict(zip(head, line))) for line in table if any(c.strip() for c in line)]
    if not rows:
        raise Stop(f"{path} has no rows")
    return rows


def name_in(names: list[str], text: str, flags=0) -> bool:
    """A name as whole words. It may wrap over a line."""
    return any(re.search(r"(?<![\w])" + r"\s+".join(map(re.escape, n.split())) + r"(?![\w])", text, flags) for n in names if n.strip())


def host(domain: str) -> str:
    """example.com from example.com, www.example.com or https://www.example.com/docs."""
    d = domain.strip().lower()
    d = urllib.parse.urlsplit(d if "//" in d else "//" + d).hostname or ""
    return d[4:] if d.startswith("www.") else d


def detect_row(row: dict, text: str, names: list[str], domain: str) -> dict:
    """Fill named, cited and cited_url from one answer text. A human still judges accuracy.

    named stays empty when the name is there only in another case, cited stays empty without a domain."""
    out = dict(row)
    guess = "y" if name_in(names, text) else "" if name_in(names, text, re.I) else "n"
    urls = [u.rstrip(".,;:!?") for u in re.findall(r"https?://[^\s)\]>\"']+", text)]
    own_host = host(domain) if domain else ""

    def is_own(u):
        try:
            h = (urllib.parse.urlsplit(u).hostname or "").lower()
        except ValueError:
            return False
        return h == own_host or h.endswith("." + own_host)

    own = [u for u in urls if own_host and is_own(u)]
    out["named"] = out["named"] or guess
    out["cited"] = out["cited"] or (("y" if own else "n") if own_host else "")
    out["cited_url"] = out["cited_url"] or (own[0] if own else "")
    if not out.get("position"):
        items = [ln for ln in text.splitlines() if LIST_ITEM.match(ln)]
        outer = min((len(ln) - len(ln.lstrip()) for ln in items), default=0)
        items = [ln for ln in items if len(ln) - len(ln.lstrip()) == outer]  # points under an option are not options
        for i, ln in enumerate(items, 1):
            if name_in(names, ln):
                out["position"] = str(i)
                break
    return out


def cmd_detect(a) -> int:
    sheet = Path(a.sheet)
    out = sheet.with_name(sheet.stem + ".detected.csv")
    if out.exists() and not a.force:
        print(f"{out} exists and may hold hand judgements. Pass --force to rebuild it.", file=sys.stderr)
        return 1
    rows = read_rows(sheet)
    names = [n for n in [a.brand] + a.alias if n]
    if not names:
        print("pass --brand (and any --alias spellings) so names can be matched", file=sys.stderr)
        return 2
    done, missing, look = 0, 0, []
    for i, row in enumerate(rows):
        f = sheet.parent / row["answer_file"]
        if not row["answer_file"] or not f.resolve().is_relative_to(sheet.parent.resolve()) or not f.is_file() or not read_text(f).strip():
            missing += 1
            continue
        if a.overwrite:
            row = dict(row, named="", cited="", cited_url="")
        rows[i] = detect_row(row, read_text(f), names, a.domain)
        if not rows[i]["named"]:
            look.append(f"{row['engine']} {row['qid']} repeat {row['repeat'] or 1} ({row['answer_file']})")
        done += 1
    if not done:
        raise Stop(f"none of the {missing} answer files is there. Save the answers first")
    keep_old(out)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"pre-filled {done} rows, {missing} answers missing. Wrote {out}. Judge 'accurate' and 'named_instead' by hand.")
    for line in look:
        print(f"LOOK: {line} has the name only in another case. Is it the brand or an ordinary word? Fill 'named' by hand.")
    if not host(a.domain or ""):
        print("NOT CHECKED: 'cited' is empty, because no --domain was given")
    return 0


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "0/0"


def summarise(rows: list[dict], problems: list[str] | None = None) -> dict:
    """Per engine: reach (named on non-brand rows), citations, brand accuracy and who was named instead.

    Values that cannot be read are not counted and go to problems."""
    by = {}
    problems = [] if problems is None else problems
    for no, r in enumerate(rows, 2):
        r = dict(r, kind=(r.get("kind") or "").strip().lower())
        for col in ("named", "cited", "accurate"):
            raw, r[col] = r.get(col), answer(r.get(col))
            if r[col] == "?" or (r[col] == "partly" and col != "accurate"):
                problems.append(f"row {no}: {col} is {raw.strip()!r}, not y or n")
                r[col] = ""
        if r["kind"] not in REACH_KINDS | {"brand"}:
            problems.append(f"row {no}: unknown kind {r['kind']!r}, row left out")
            continue
        if r["named"] and not r["cited"] and not any(p.startswith(f"row {no}: cited") for p in problems):
            problems.append(f"row {no}: cited is empty")
        e = by.setdefault(r["engine"], {"reach": [0, 0], "cited": [0, 0], "acc": Counter(), "unfilled": 0,
                                        "rivals": Counter(), "reps": {}, "pos": []})
        if not r.get("named"):
            e["unfilled"] += 1
            continue
        if r["kind"] in REACH_KINDS:
            e["reach"][1] += 1
            hit = r["named"] == "y"
            e["reach"][0] += hit
            rp = e["reps"].setdefault(r.get("repeat") or "1", [0, 0])
            rp[0] += hit
            rp[1] += 1
            if hit and (r.get("position") or "").isdigit():
                e["pos"].append(int(r["position"]))
            for name in filter(None, (x.strip() for x in (r.get("named_instead") or "").split(";"))):
                e["rivals"][name] += 1
        if r["cited"]:
            e["cited"][1] += 1
            e["cited"][0] += r["cited"] == "y"
        if r["kind"] == "brand" and r["accurate"]:
            e["acc"][r["accurate"]] += 1
    return by


def cmd_score(a) -> int:
    problems, old = [], []
    for used in filter(None, (a.sheet, a.previous)):
        if a.out and Path(a.out).exists() and Path(a.out).samefile(used):
            raise Stop(f"--out {a.out} is a sheet that is read here. Give another name")
    now = summarise(read_rows(Path(a.sheet)), problems)
    prev_rows = read_rows(Path(a.previous)) if a.previous else []
    before = summarise(prev_rows, old) if a.previous else {}
    if not any(e["cited"][1] or e["reach"][1] or e["acc"] for e in now.values()):
        raise Stop(f"no row in {a.sheet} is judged yet: fill 'named' and 'cited'" + (f" ({problems[0]})" if problems else ""))
    if a.previous:
        problems += [f"previous sheet, {p}" for p in old]
        problems += [f"no earlier numbers for {eng}, so it shows no change" for eng in now if eng not in before]
    lines = [f"# AI answer visibility: {Path(a.sheet).name}", "",
             "Reach counts only category, problem, buyer and compare questions. Brand questions measure accuracy.", "",
             "| Engine | Reach | Reach range across repeats | Change | Cited own site | Avg list position | Brand accuracy (y/partly/n) | Named instead | Unfilled |",
             "|---|---|---|---|---|---|---|---|---|"]
    total = [0, 0]
    for eng, e in now.items():
        total[0] += e["reach"][0]
        total[1] += e["reach"][1]
        change = ""
        if eng in before and before[eng]["reach"][1] and e["reach"][1]:
            diff = round(100 * e["reach"][0] / e["reach"][1]) - round(100 * before[eng]["reach"][0] / before[eng]["reach"][1])
            change = f"{diff:+d} pts"
        acc = e["acc"]
        rivals = ", ".join(f"{k} ({v})" for k, v in e["rivals"].most_common(3))
        shares = [round(100 * n / d) for n, d in e["reps"].values() if d]
        spread = f"{min(shares)}% to {max(shares)}%" if len(shares) > 1 else "one run"
        pos = f"{sum(e['pos']) / len(e['pos']):.1f}" if e["pos"] else ""
        lines.append(f"| {eng} | {pct(*e['reach'])} | {spread} | {change} | {pct(*e['cited'])} | {pos} | "
                     f"{acc['y']}/{acc['partly']}/{acc['n']} | {rivals} | {e['unfilled']} |")
    lines += ["", f"Headline reach across engines: {pct(*total)}"]
    if a.previous:
        lines += ["", f"Change since the last run: {verdict(prev_rows, read_rows(Path(a.sheet)))}"]
    if problems:
        lines += ["", "Not counted:"] + [f"- {p}" for p in problems]
    text = "\n".join(lines) + "\n"
    if a.out:
        keep_old(Path(a.out))
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)
    return 1 if problems else 0


MEMBER = "ai-visibility-analyst-agent"


def load_profile(path, member=MEMBER):
    """Key: value facts from the crew profile and this member's file beside it (.crew/<member>.md).

    A missing folder or file gives an empty dict, so the script runs the same with no .crew/ at all.
    Only plain keys are read; secrets never belong in these files.
    """
    import os
    import re
    facts = {}
    if not path:
        return facts
    folder = os.path.dirname(os.path.abspath(path))
    for p in (path, os.path.join(folder, member + ".md")):
        try:
            with open(p, encoding="utf-8") as fh:
                for line in fh:
                    m = re.match(r"^([a-z][a-z0-9_]*):[ \t]*(.*?)\s*$", line)
                    if m and m.group(2):
                        facts[m.group(1)] = m.group(2)
        except (OSError, UnicodeDecodeError):
            continue
    return facts


def _choice(*allowed):
    """A cast that accepts one of the allowed words (the first word of the value, any case)."""
    def cast(value):
        word = str(value).split()[0].lower() if str(value).split() else ""
        if word not in allowed:
            raise ValueError(value)
        return word
    return cast


def _pick(cli, facts, key, cast, default):
    """Command-line value first, then the profile key, then the built-in default."""
    if cli is not None:
        return cli
    try:
        return cast(facts[key])
    except (KeyError, ValueError, TypeError):
        return default


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="write the question sheet")
    p.add_argument("--from", dest="from_run", help="a previous run folder; reuse its run.json flags")
    p.add_argument("--quick", action="store_true", default=None, help="the half-hour version: 18 answers in ChatGPT and Gemini, one file to paste into")
    p.add_argument("--brand")
    p.add_argument("--profile", default=".crew/profile.md", help="crew profile with project facts (default .crew/profile.md; a missing file is fine)")
    p.add_argument("--category", help="the category in the words buyers use")
    p.add_argument("--problem", help="the pain point, phrased the way a buyer types it")
    p.add_argument("--repeats", type=int, help="ask each question N times per engine (default 1, suggest 3)")
    p.add_argument("--buyer", action="append", default=[], help="a real buyer question (repeatable)")
    p.add_argument("--rival", action="append", default=[], help="a named alternative to compare against (repeatable)")
    p.add_argument("--engines", help="comma-separated engine names (default: six common engines)")
    p.add_argument("--out", required=True, help="a new folder for this month's run")
    p.add_argument("--force", action="store_true", help="overwrite an existing sheet in that folder")
    sp = sub.add_parser("split", help="cut paste-here.txt of a quick run into the answer files")
    sp.add_argument("paste")
    d = sub.add_parser("detect", help="pre-fill named and cited from saved answers")
    d.add_argument("sheet")
    d.add_argument("--brand", default="")
    d.add_argument("--profile", default=".crew/profile.md", help="crew profile with project facts (default .crew/profile.md; a missing file is fine)")
    d.add_argument("--alias", action="append", default=[], help="another spelling of the brand (repeatable)")
    d.add_argument("--domain", default="", help="the brand's own domain, for example example.com")
    d.add_argument("--overwrite", action="store_true", help="replace values already filled by hand")
    d.add_argument("--force", action="store_true", help="rebuild an existing .detected.csv file")
    s = sub.add_parser("score", help="summarise a filled sheet")
    s.add_argument("sheet")
    s.add_argument("--previous", help="last run's sheet, for the change column")
    s.add_argument("--out", help="also write the summary to this Markdown file")
    a = ap.parse_args(argv)
    facts = load_profile(getattr(a, "profile", None))
    if a.cmd in ("plan", "detect") and not a.brand and not getattr(a, "from_run", None):
        a.brand = facts.get("name", a.brand)
    if a.cmd == "plan" and not a.from_run:
        a.category = a.category or facts.get("category")
        if not a.quick:
            a.engines = a.engines or facts.get("engines")
            a.repeats = _pick(a.repeats, facts, "repeats", int, None)
    elif a.cmd == "detect":
        a.domain = a.domain or facts.get("domain", "")
    try:
        return {"plan": cmd_plan, "split": cmd_split, "detect": cmd_detect, "score": cmd_score}[a.cmd](a)
    except (Stop, OSError, ValueError, csv.Error) as e:
        print(f"answer_check: nothing was checked: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
