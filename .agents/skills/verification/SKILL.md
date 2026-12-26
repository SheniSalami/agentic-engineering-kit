---
name: verification
description: "Checks a card of a plan in a fresh window at the minimum level (one grader, the card's tests, pass, fail or could not check), following the check rules A to J, and makes a project-local skill that drives the app the way a user does. Part 1 is Lauren Tan's create-verification-skill (MIT); part 2 is Sheni Salami's lessons on checks. Use for \"check this card\", \"verify wave N\", \"grade this\", \"make a verify skill for this app\", or when a card or a wave is built and needs its check."
---

# verification

Two parts, by two authors. Read `SOURCE.md` for the credits.

| File | What it is | Author |
|---|---|---|
| `CREATE.md` | How to make a `verify-<app>` skill that launches the app, drives it like a user and keeps the proof | Lauren Tan (MIT, `LICENSE`) |
| `references/feature-map-example/` | Her example of a feature map | Lauren Tan (MIT) |
| `LESSONS.md` | His lessons: where the check rules A to J live (`context-management/CHECK_RULES.md`, one copy for the kit), what fails a card, and planted faults | Sheni Salami |

## When the app has no verify skill yet

Follow `CREATE.md` once, after the first screen of the app runs. It makes `.agents/skills/verify-<app>/`. Then run `python3 tools/pointer_skills.py make` so Claude Code sees it too.

## Check a card at the minimum level (the default)

The lead agent does this when a card or a wave is built. The builder never checks its own work.

1. Read `LESSONS.md`, the check rules in `context-management/CHECK_RULES.md`, and the plan. Find the card's `Touched by` line. No line: stop and ask the lead to add it (rule A).
2. Split a mixed card first (rule C).
3. Start a fresh window or a fresh helper as the grader. Give it only the thing to check and how to judge it: the card's acceptance criteria, its tests, its outside judges from the plan's "How it is checked", and the `verify-<app>` skill. Never give it the builder's reasons or its own opinion of the work. Every grader brief also says: "Make each copy with `mktemp -d -t kit-copy-XXXXXX`. Delete only inside your own kit-copy folders; the delete guard refuses every other delete."
4. The grader runs each test and each check itself, and keeps the raw output.
5. The grader gives one answer per criterion: **pass**, **fail** (with the output that shows it) or **could not check** (with the reason). What fails a card is in `LESSONS.md` ("What fails a card").
6. A fail: follow rules E to H before any new round. A card that failed twice gets no third round before the person hears why (rule F).
7. After a deploy: rule J, every time.

## A maximum check (only when the person asks for one)

Maximum checks cost much more. Offer them only when the person wants more checking, and only for code that clients touch (rule B).

1. Run the guard first: `python3 tools/hooks/max_round_guard.py <plan.md>`. Exit 0: you may start. Exit 2: refused; the reason is on the error line. Fix the plan (rule A), never the guard.
2. Every grader brief for a maximum round starts with these two lines, so the guard can read them:
   ```
   Level: maximum
   Plan: <path to the plan .md>
   ```
3. Then fresh checkers, a free hunt and rounds, following rules D, G and H, and the planted-fault lesson in `LESSONS.md`.
4. Close a green card with rule I.

## Do not

- Do not grade your own work. The grader, the tests and the outside judges decide.
- Do not report a thing as checked when no test, scan or screenshot proved it. Write "not tested".
- Do not make a tool safe with a longer list of forbidden things (rule D). Take its power away.
