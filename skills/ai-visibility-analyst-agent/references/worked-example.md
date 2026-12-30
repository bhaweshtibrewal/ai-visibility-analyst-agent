# Worked example (invented)

Brand: **Quillnest**, a docs host for small teams. Domain `quillnest.example`. One engine shown to keep it short.

## Plan

```text
python3 S/answer_check.py plan --brand Quillnest --category "docs hosting for small teams" \
  --problem "where can a five person team host product docs cheaply" --rival "Pagehold" \
  --engines EngineA --repeats 3 --out runs/2026-11
planned 7 questions x 1 engines x 3 repeats in runs/2026-11/sheet.csv (flags saved to run.json)
```

Next month: `plan --from runs/2026-11 --out runs/2026-12` reuses the exact flags.

## Two saved answers

`answers/enginea__cat-1__r1.txt`:

```text
Good options for small-team docs:
1. Pagehold
2. Quillnest: simple editor, free tier, https://quillnest.example
3. Sheetwise
```

`answers/enginea__brand-1__r1.txt`: "Quillnest is a docs host for small teams. Plans start at a paid tier." The fact
sheet says a free tier exists, so this row is `partly` with the wrong fact quoted.

## Detected rows (excerpt)

| qid | repeat | named | cited | position | accurate |
|---|---|---|---|---|---|
| cat-1 | 1 | y | y | 2 | |
| cat-1 | 2 | n | n | | |
| cat-1 | 3 | y | n | 3 | |
| brand-1 | 1 | y | n | | partly |

## score.md (excerpt)

```text
| EngineA | 6/12 (50%) | 25% to 75% | | 4/21 (19%) | 2.5 | 1/2/0 | Pagehold (5) | 0 |
```

## Hand-back

- Reach 50% on non-brand questions (6 of 12 answers), between 25% and 75% across three repeats (3, 1 and 2 of the 4
  questions). One run would have given any of those.
- Wrong fact: "Plans start at a paid tier" (EngineA, 2026-11). The fact sheet says there is a free tier.
- Named instead: Pagehold in 5 of 12 answers.
- Fixes by distance to being named: (1) a plain free-tier line on the pricing page; (2) a comparison page against
  Pagehold; (3) a listing on two review sites the engine cites.
