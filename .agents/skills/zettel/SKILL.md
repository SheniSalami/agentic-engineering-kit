---
name: zettel
description: "Adds a rule or a fact to the notes folder (context-management/): saves the source word for word in raw/ when it can be kept, writes one note per rule with its trust mark, adds a line to a map in moc/, rebuilds the map lines in INDEX.md and runs the checker until PASS. Use for \"create a zettel\", \"add this to context management\", \"add a rule\", \"save this lesson\", \"add this verbatim\" or \"make a map of content\"."
---

# zettel

Adds rules and facts to `context-management/` in the house format. The script `scripts/zettel.py` formats, files, links and checks. **You** write the prose, choose the maps, pick real links and write the hooks. The script never invents content.

All commands below run from the repo root. `Z` means `python3 .agents/skills/zettel/scripts/zettel.py`. To work on another notes folder, put `--cm <folder>` right after `zettel.py`.

## When to run

- "create a zettel", "add this to context management", "add a rule", "save this lesson".
- At the end of a wave: each lesson the wave taught goes in as one note.
- "add this verbatim", "put this in as-is", "don't change any text": verbatim mode (step 3).
- "make a map of content", or 2 or more notes on a topic that no map covers yet: make a map (step 2).
- "plan", "brainstorm", "options for", "we are not sure yet", or anything not yet tested or decided: it is a plan, not a rule. Use "Plans" below.
- No notes folder yet: `Z init` makes `INDEX.md`, `inbox/` and `moc/`.

## The five steps (do not skip any)

**1. Save the source word for word in `raw/` first, when it can be kept.**
Write the source to a scratch file, then:
```
Z raw --file <file> --name YYYY-MM-DD_short-name --from "where it came from" --date YYYY-MM-DD \
  [--title "..."] [--notes "notes made from it"] [--mask "Private Name"]...
```
- The date in the name is the date the source is FROM, not today.
- The script writes the header, adds the row to `raw/SOURCES.md` and refuses to overwrite.
- **Never copy a private name** (a client, a customer, a partner or their people). Pass each one with `--mask`. The script writes "[a private name]" in its place and counts the changes in the header. If you are not sure whether a name is private, ask the person.
- A source that must not be kept in the repo (a private call, a paid course): skip this step and use the trust mark "source kept by the author, not public".

**2. Make sure a map exists (only for a new topic).**
```
Z moc --spec <moc_spec.json> [--force] [--dry-run]
```
The script writes `moc/<name>_moc.md` with its front matter (`name`, `read_when`, `keywords`, `not_for`, each on one line), then rebuilds INDEX.md and runs the checker. `--force` rewrites a map that exists: read it first and keep its lines.

**3. Write one note per rule.**
```
Z new --spec <spec.json> [--dry-run] [--force]
Z new --spec <meta.json> --body-file <paste.md> --verbatim
```
- One rule per note. Several rules in one source make several notes.
- The note goes in `inbox/` (default) or an area folder (`"folder": "sops"`). Folders are flat.
- The script refuses a note with no trust mark, no map, a raw file that is not in `raw/`, or a map that already has 40 notes.
- A note that uses outside work (a blog, a book, a course, another person's talk) is a summary in your own words, never copied text, with a `"credit"`: the author, the work and a public link.

**4. A line in a map, and the count in INDEX.md.**
`new` adds `- [[Note_Name]]: <hook>` to each map in `maps`, under `section` if you give one. The hook says what the rule is, so an agent can choose the note without opening it. Then it rebuilds every map line in INDEX.md from the map's front matter and its real note count. Never edit those INDEX lines by hand. A map holds at most 40 notes; when one is full, split it into smaller maps that one parent map lists.

**5. The checker until PASS.**
```
Z check
```
It rebuilds the INDEX map lines, then checks the whole folder. `Z check --no-index` checks and changes nothing. If it prints FAIL, fix each problem it names and run it again. The work is done only when it says PASS.

## Trust marks (one on every note)

A Source line says where a claim came from. The trust mark says whether anyone can still check it. The line is `Trust: `<mark>`` (the mark in backticks).

| Mark | Meaning | How to treat it |
|---|---|---|
| `verbatim` | the body IS the source, word for word | trust it as it is |
| `source in raw/` | a summary; every source in its Raw line is in `raw/` | trust it, and compare it with the source when it matters |
| `source kept by the author, not public` | a summary; the source exists, but its author keeps it and it is not in this repo | trust it as the author's word; you cannot compare it |
| `untested idea` | no source exists | **a hypothesis, not a rule**: never make code depend on it until a test proves it |
| `proposal` | a plan note: an option, not tested or decided | **never build on it as a rule** |

**Watch for SELF-REFERENTIAL.** If the source a note cites was made by the same session that wrote the note, a comparison proves nothing. Mark such a note `untested idea` until a test or the person confirms it.

## Plans (ideas still being tested or decided)

A plan note is never a rule. It becomes a rule only by a new rule note outside `plans/`, after a test or the person's decision.

```
context-management/plans/plans_moc.md            the one map at the plans/ root
context-management/plans/<plan>/<plan>_moc.md    the one map in each plan folder
context-management/plans/<plan>/inbox/*.md       the plan's notes, flat
```

- Make a plan: `Z plan --spec <plan_spec.json>`. It makes the folder, the map, the empty `inbox/` and the plan's line in `plans_moc`.
- Add a plan note: `new` with `"plan": "<plan>"`, a `status` line and a `hook`. Its mark is `proposal`.
- Only when the person decided it: pass `"decided_by"` (their name) and `"decision_words"` (their own words, copied from the source in `raw/`). The script quotes them in the Source line. Never paste your own summary as their words.

## Spec shapes

`new`:
```json
{ "title": "Width Is Never A Reason To Split A Table",
  "summary": "One line that says the rule.",
  "body": "para 1\n\npara 2",
  "source": "<their name>, planning chat, 10 December 2026",
  "raw": ["2026-12-10_short-name"],
  "credit": "only for outside work: Author, work, public link",
  "related": ["Keep_The_Fewest_Tables"],
  "maps": [{ "moc": "database_tables", "hook": "what the rule says, in one line", "section": "How many tables" }],
  "tags": ["database", "tables"],
  "folder": "inbox" }
```
`"raw"` decides the mark: a list of raw/ files gives `source in raw/`; `"kept"` gives `source kept by the author, not public`; `"idea"` gives `untested idea`. `--verbatim` gives `verbatim`.

`moc`:
```json
{ "title": "Database Tables",
  "read_when": "you plan, add, change or review a table, a column, or a link between tables",
  "keywords": ["tables", "schema", "columns"],
  "not_for": "storage and keys (read sops_moc)",
  "sections": [{ "heading": "How many tables", "items": [{ "note": "Keep_The_Fewest_Tables", "hook": "..." }] }] }
```

`plan`:
```json
{ "name": "ask", "title": "Ask", "read_when": "you plan or test how the chat finds its answers",
  "keywords": ["ask", "chat", "search"], "not_for": "settled rules (read the maps in moc/)",
  "hook": "the chat: how it finds evidence and answers", "sections": ["Decided", "v1 plan (to test)"] }
```

## Files

| File | What it does |
|---|---|
| `scripts/zettel.py` | init, raw, new, moc, plan, check |
| `scripts/check.py` | the checker (also runs alone: `python3 scripts/check.py --cm context-management`) |
| `references/FORMAT.md` | the house format: read it before you write |
| `tests/test_zettel.py` | the tests: `python3 -m unittest discover -s .agents/skills/zettel/tests` |

## Report

Give the paths written, the `[[link]]` for each note, and the last line of the checker (PASS).
