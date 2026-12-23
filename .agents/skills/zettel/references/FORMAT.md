# House Format

This is the format that `scripts/zettel.py` writes and `scripts/check.py` checks. Match it exactly.

## Folders

- `INDEX.md`: a small router. Its map lines (under `## Maps`) are built by the checker. It stays under 60 lines.
- Other `.md` files at the root (an audit table, a rules file, a guide) are not notes. Only their `[[links]]` are checked.
- `inbox/` and the area folders (such as `sops/`): notes only. Flat: no subfolders.
- `moc/`: every map, and only maps. Every map file name ends in `_moc.md`.
- `raw/` (optional): each source, word for word, named `YYYY-MM-DD_short-name.md` (the date the source is from). When `raw/` exists, `raw/SOURCES.md` lists every file in it.
- `plans/`: ideas still being tested or decided, never rules. `plans/plans_moc.md`, then one folder per plan with exactly `<plan>_moc.md` and `inbox/`.

## A note

```
# Title In Title Case
> One line that says the rule.

The rule, in plain words: one fact per sentence, short sentences, common words.

Why, if the source gives a reason.

What to do, if the source says.

Source: who said it, where, and when
Trust: `source kept by the author, not public`
Credit: Author, work, public link
Related: [[Other_Note]], [[topic_moc]]
Tags: tag-one, tag-two
```

Rules:
- **One rule per note.** No headings inside a note.
- **File name** = the title with spaces changed to underscores and punctuation removed (`Width Is Never A Reason` -> `Width_Is_Never_A_Reason.md`).
- **Links** use the file name without `.md`: `[[Keep_The_Fewest_Tables]]`. A link must point to a file.
- **Source** names who said it, where and when. No private links (call recordings, private documents).
- **Trust** is one of: `verbatim`, `source in raw/`, `source kept by the author, not public`, `untested idea`, `proposal` (plan notes only). Text after the closing backtick is allowed.
- **Raw** is needed only with `source in raw/`: `Raw: [[2026-12-10_short-name]]`, each a file in `raw/`.
- **Credit** only when the note uses outside work. The note is then a summary in your own words, never copied text.
- **Related** links real neighbours and every map that lists the note. Every note links to at least one other note or map.
- **Never write a private name** (a client, a customer, a partner or their people). Write "[a private name]".

## A plan note

The same as a note, plus a Status line under the summary, and the mark `proposal`:

```
# Title In Title Case
> One line that says the option.

Status: proposed v1; not tested.

The option, why, and how it will be tested.

Source: where it was planned, and when
Trust: `proposal`
Related: [[Other_Plan_Note]], [[ask_moc]]
```

A plan note that the person decided may keep a stronger mark only when its Source line quotes the decision: `<their name>'s decision: "<their own words, three or more>"`. A plan note is listed only in its own plan map.

## A map

```
---
name: topic_moc
read_when: the task that needs this map, in one sentence.
keywords: [word, synonym, another word]
not_for: what this map does not cover, and which map to read instead.
---
# Topic MOC

**Section**
- [[Note_Name]]: what the rule says, in one line.
- [[Other_Note]]: what the rule says, in one line.

Back to [[INDEX]]
```

Rules:
- **Front matter first.** Each field on one line. `name` is the file name without `.md`. `keywords` is a list on one line.
- **One line per note**: the link and a hook that says what the rule is.
- **A note can be in more than one map.** Every note is in at least one map.
- **At most 40 notes in a map.** A bigger map splits into smaller maps that one parent map lists.
- **Back to [[INDEX]]** on every map in `moc/` and on `plans_moc`. A plan map links **Back to [[plans_moc]]**.
