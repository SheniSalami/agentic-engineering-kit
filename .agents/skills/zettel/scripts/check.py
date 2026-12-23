#!/usr/bin/env python3
"""Checks a notes folder (context-management/). It reads and changes nothing, unless you pass --write-index.

    python3 check.py --cm <repo>/context-management                 # check only
    python3 check.py --cm <repo>/context-management --write-index   # rewrite the map lines in INDEX.md, then check

It prints the number of notes in each folder, the number of notes for each trust mark and the number of
notes in each map, then every problem it finds:
  * a [[link]] that points to no file (in notes, maps, INDEX.md, the other root files and raw/SOURCES.md);
  * two files with the same name (a [[link]] must point to one file only);
  * a file more than two folder levels down (plans/ has its own shape, below);
  * a subfolder inside inbox/, moc/ or an area folder (every folder but raw/ and plans/ is flat);
  * plans/ in any other shape than:
        plans/plans_moc.md                  the one map at the plans/ root
        plans/<plan>/<plan>_moc.md          the one map in each plan folder
        plans/<plan>/inbox/*.md             the plan's notes, flat
  * a map that is not in moc/ (or in its place in plans/), or whose file name does not end in _moc.md;
  * a map with no front matter, or with a missing, empty or multi-line field
    (name, read_when, keywords, not_for), a name that is not its file name, or keywords that are not a [list];
  * a map in moc/, or plans_moc, that INDEX.md does not list, or that does not link back to [[INDEX]];
  * a plan map that plans_moc does not list, or that does not link back to [[plans_moc]];
  * a map line in INDEX.md that is not built from the map: "- [[name]] (N notes): read when <read_when>";
  * a map with more than 40 notes; INDEX.md with 60 lines or more;
  * a note that is in no map, or that links to no other note or map; a plan note that its plan map does not list;
  * a plan note listed in a map in moc/ (a plan note is never a rule);
  * a note with no "Source:" line;
  * a note with no trust mark, or a trust mark that is not one of TRUST below ("Trust: `<mark>`");
  * a `proposal` outside plans/; a plan note that is not a `proposal`, unless its Source line quotes the
    decision ("<who>'s decision: "<at least three words>"");
  * a note marked `source in raw/` with no "Raw: [[file]]" line that links files in raw/;
    a Raw line on any other note that is not a link to raw/ or "none";
  * an empty "Credit:" line;
  * when raw/ exists: no raw/SOURCES.md, or a file in raw/ that raw/SOURCES.md does not list.
Every .md file at the root of the folder (INDEX.md, an audit table, a rules file) is not a note:
only its links are checked. It ends with PASS or FAIL (exit 1).

Python 3.9, standard library only, no network.
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

MOC = "moc"
RAW = "raw"
PLANS = "plans"
PLANS_MOC = "plans_moc"
SOURCES = "SOURCES.md"
MAX_MAP_NOTES = 40
MAX_INDEX_LINES = 60
LINK = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
COUNT = re.compile(r"\((\d+) (notes?|plans?)\)")
TRUST_LINE = re.compile(r"^\**Trust:\**[ \t]*(.*)$", re.M)
TRUST_VALUE = re.compile(r"^`([^`]+)`")
SOURCE_LINE = re.compile(r"^\**Source:\**(.*)$", re.M)
RAW_LINE = re.compile(r"^\**Raw:\**[ \t]*(.*)$", re.M)
CREDIT_LINE = re.compile(r"^\**Credit:\**[ \t]*(.*)$", re.M)
FIELDS = ("name", "read_when", "keywords", "not_for")
SKIP = (".DS_Store", ".keep", ".gitkeep")

VERBATIM = "verbatim"
IN_RAW = "source in raw/"
KEPT = "source kept by the author, not public"
IDEA = "untested idea"
PROPOSAL = "proposal"
TRUST = {
    VERBATIM: "the body is the source, word for word",
    IN_RAW: "compressed; the source is in raw/ and can be compared",
    KEPT: "compressed; the source exists, but the author keeps it and it is not public",
    IDEA: "no source exists; treat it as a hypothesis, never as a rule to build on",
    PROPOSAL: "a plan note: an option not yet tested or decided; never build on it as a rule",
}


def frontmatter(text):
    """The map's front matter as {field: one-line value}, or None if the file does not start with it."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None
    out = {}
    for line in lines[1:end]:
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
        elif line.strip():
            out.setdefault("_bad", []).append(line)
    return out


def index_line(name, n, read_when, unit="note"):
    return "- [[%s]] (%d %s%s): read when %s" % (name, n, unit, "" if n == 1 else "s", read_when)


def links(text):
    out = []
    for t in LINK.findall(text):
        t = t.strip().lower()
        out.append(t[:-3] if t.endswith(".md") else t)
    return out


def trust_of(text):
    """The note's trust mark, '' when the line is there but holds no mark in backticks, None with no line."""
    m = TRUST_LINE.search(text)
    if not m:
        return None
    v = TRUST_VALUE.match(m.group(1).strip())
    return v.group(1).strip() if v else ""


def quotes_decision(text):
    """True when the Source line says whose decision it is and quotes at least three words of it."""
    m = SOURCE_LINE.search(text)
    return bool(m and re.search(r"decision:\s*[\"“][^\"”]*\w+\W+\w+\W+\w+[^\"”]*[\"”]", m.group(1), re.I))


def check(cm, write_index=False):
    cm = Path(cm).resolve()

    def parts(p):
        return p.relative_to(cm).parts

    def top(p):
        return parts(p)[0]

    def is_map(p):
        stem = p.stem.lower()
        return p.suffix == ".md" and (top(p) == MOC and len(parts(p)) > 1 or stem.endswith("_moc"))

    def map_in_place(p):
        r = parts(p)
        return ((len(r) == 2 and r[0] == MOC and p.name.endswith("_moc.md"))
                or r == (PLANS, PLANS_MOC + ".md")
                or (len(r) == 3 and r[0] == PLANS and r[2] == r[1] + "_moc.md"))

    def is_plan_note(p):
        r = parts(p)
        return len(r) == 4 and r[0] == PLANS and r[2] == "inbox"

    def read(p):
        return p.read_text(encoding="utf-8").replace("\r\n", "\n")

    problems = []
    if not cm.is_dir():
        return ["%s: no such folder" % cm], {}
    every = sorted(p for p in cm.rglob("*") if p.is_file() and p.name not in SKIP
                   and "__pycache__" not in p.parts)
    by_name = defaultdict(set)
    for p in every:
        if p.suffix == ".md":
            by_name[p.stem.lower()].add(p)
        elif top(p) == RAW:
            by_name[p.name.lower()].add(p)
            by_name[p.stem.lower()].add(p)

    for name, places in sorted(by_name.items()):
        if len(places) > 1:
            problems.append("two files are named " + name + ": "
                            + ", ".join(sorted(str(p.relative_to(cm)) for p in places)))
    for p in every:
        if len(parts(p)) > 2 and top(p) != PLANS:
            problems.append("%s: more than two folder levels down" % p.relative_to(cm))
    for folder in sorted(d for d in cm.iterdir() if d.is_dir() and d.name not in (RAW, PLANS, "__pycache__")):
        for sub in sorted(d for d in folder.iterdir() if d.is_dir() and d.name != "__pycache__"):
            problems.append("%s: a subfolder; %s/ must stay flat" % (sub.relative_to(cm), folder.name))

    plans_dir = cm / PLANS
    plan_names = []
    if plans_dir.is_dir():
        for f in sorted(x for x in plans_dir.iterdir() if x.name not in SKIP + ("__pycache__",)):
            if f.is_file() and f.name != PLANS_MOC + ".md":
                problems.append("plans/%s: only %s.md may sit at the plans/ root" % (f.name, PLANS_MOC))
            if f.is_dir():
                plan_names.append(f.name)
                if not (f / (f.name + "_moc.md")).is_file():
                    problems.append("plans/%s: has no %s_moc.md (a plan folder needs exactly one map)" % (f.name, f.name))
                for g in sorted(x for x in f.iterdir() if x.name not in SKIP + ("__pycache__",)):
                    if g.name not in (f.name + "_moc.md", "inbox") or (g.name == "inbox" and not g.is_dir()):
                        problems.append("plans/%s/%s: a plan folder holds only %s_moc.md and inbox/"
                                        % (f.name, g.name, f.name))
                inbox = f / "inbox"
                if inbox.is_dir():
                    for h in sorted(x for x in inbox.iterdir() if x.name not in SKIP + ("__pycache__",)):
                        if h.is_dir():
                            problems.append("plans/%s/inbox/%s: a subfolder; a plan inbox/ must stay flat" % (f.name, h.name))
                        elif h.suffix != ".md":
                            problems.append("plans/%s/inbox/%s: a plan inbox/ holds only .md notes" % (f.name, h.name))

    md = [p for p in every if p.suffix == ".md"]
    root_files = [p for p in md if len(parts(p)) == 1]
    in_folders = [p for p in md if len(parts(p)) > 1 and top(p) != RAW]
    maps = [p for p in in_folders if is_map(p)]
    notes = [p for p in in_folders if p not in maps]
    sources = cm / RAW / SOURCES
    index = cm / "INDEX.md"
    note_names = {p.stem.lower() for p in notes}
    fronts = {m: frontmatter(read(m)) for m in maps}
    plans_moc = plans_dir / (PLANS_MOC + ".md")
    plan_maps = [m for m in maps if len(parts(m)) == 3 and top(m) == PLANS]
    plan_map_names = {m.stem.lower() for m in plan_maps}
    index_maps = [m for m in maps if m not in plan_maps]

    def counted(m):
        out = set(links(read(m)))
        return out & plan_map_names if m == plans_moc else out & note_names

    if not index.exists():
        problems.append("INDEX.md: missing; it lists every map (make it with `zettel.py init`)")
    elif write_index:
        built = []
        for m in sorted(index_maps, key=lambda m: (m == plans_moc, -len(counted(m)), m.name)):
            fm = fronts[m] or {}
            if fm.get("name") and fm.get("read_when"):
                built.append(index_line(fm["name"], len(counted(m)), fm["read_when"],
                                        "plan" if m == plans_moc else "note"))
        old = read(index).split("\n")
        keep = [l for l in old if not (l.startswith("- [[") and l[4:].split("]]")[0].lower().endswith("_moc"))]
        at = keep.index("## Maps") + 2 if "## Maps" in keep else len(keep)
        new = "\n".join(keep[:at] + built + keep[at:])
        if new != read(index):
            index.write_text(new, encoding="utf-8")
        print("INDEX.md: wrote %d map line(s)" % len(built))
    index_text = read(index) if index.exists() else ""
    index_links = links(index_text)

    for p in notes + maps + root_files + ([sources] if sources.exists() else []):
        for target in links(read(p)):
            if target not in by_name:
                problems.append("%s: the link [[%s]] points to no file" % (p.relative_to(cm), target))

    plans_moc_links = set(links(read(plans_moc))) if plans_moc.exists() else set()
    for name in plan_names:
        if (plans_dir / name / (name + "_moc.md")).is_file() and (name + "_moc").lower() not in plans_moc_links:
            problems.append("plans/%s: %s does not list this plan" % (name, PLANS_MOC))

    map_notes = {}
    for m in maps:
        rel = m.relative_to(cm)
        if not map_in_place(m):
            problems.append("%s: a map must be in moc/%s" % (rel, " (or plans/<plan>/<plan>_moc.md)" if top(m) == PLANS else ""))
        if not m.name.endswith("_moc.md"):
            problems.append("%s: a map file name must end in _moc.md" % rel)
        out = links(read(m))
        if m in plan_maps:
            if PLANS_MOC not in out:
                problems.append("%s: does not link back to [[%s]]" % (rel, PLANS_MOC))
        else:
            if m.stem.lower() not in index_links:
                problems.append("%s: INDEX.md does not link to this map" % rel)
            if "index" not in out:
                problems.append("%s: does not link back to [[INDEX]]" % rel)
        listed = sorted(counted(m))
        map_notes[m.stem.lower()] = sorted(set(out) & note_names)
        if len(listed) > MAX_MAP_NOTES:
            problems.append("%s: %d notes, more than %d; split it into smaller maps" % (rel, len(listed), MAX_MAP_NOTES))
        fm = fronts[m]
        if fm is None:
            problems.append("%s: has no front matter (a '---' block at the top with %s)" % (rel, ", ".join(FIELDS)))
            fm = {}
        else:
            for f in FIELDS:
                if not fm.get(f):
                    problems.append("%s: front matter field '%s' is missing or empty" % (rel, f))
            for bad in fm.get("_bad", []):
                problems.append("%s: front matter line '%s' is not 'field: value' on one line" % (rel, bad.strip()))
            if fm.get("name") and fm["name"] != m.stem:
                problems.append("%s: front matter name '%s' is not the file name '%s'" % (rel, fm["name"], m.stem))
            if fm.get("keywords") and not re.fullmatch(r"\[\s*[^\[\],]+(\s*,\s*[^\[\],]+)*\s*\]", fm["keywords"]):
                problems.append("%s: front matter keywords must be a list on one line, like [tables, schema]" % rel)
        if m in plan_maps:
            continue
        unit = "plan" if m == plans_moc else "note"
        line = next((l for l in index_text.splitlines() if m.stem.lower() in links(l)), None)
        if line is not None:
            c = COUNT.search(line)
            if not c:
                problems.append("%s: its line in INDEX.md has no '(N %ss)' count" % (rel, unit))
            elif int(c.group(1)) != len(listed):
                problems.append("%s: INDEX.md says %s %s, the map lists %d" % (rel, c.group(1), c.group(2), len(listed)))
            elif fm.get("name") and fm.get("read_when") and \
                    line.strip() != index_line(fm["name"], len(listed), fm["read_when"], unit):
                problems.append("%s: its line in INDEX.md is not built from its front matter "
                                "(run `zettel.py check`, which rebuilds it)" % rel)

    if len(index_text.splitlines()) >= MAX_INDEX_LINES:
        problems.append("INDEX.md: %d lines; keep it under %d" % (len(index_text.splitlines()), MAX_INDEX_LINES))

    in_a_map = set(t for listed in map_notes.values() for t in listed)
    in_a_rule_map = {t: m for m, listed in map_notes.items() for t in listed
                     if m not in plan_map_names and m != PLANS_MOC}
    raw_names = {n for n, ps in by_name.items() if any(top(x) == RAW for x in ps)}
    counts = defaultdict(int)
    marks = defaultdict(int)
    for p in notes:
        rel = p.relative_to(cm)
        r = parts(p)
        area = "/".join(r[:2]) if is_plan_note(p) else r[0]
        counts[area] += 1
        text = read(p)
        out = links(text)
        mark = trust_of(text)
        marks[mark if mark else "(no trust mark)"] += 1
        if mark is None:
            problems.append("%s: has no trust mark; add a line 'Trust: `<mark>`' with one of: %s"
                            % (rel, "; ".join(TRUST)))
        elif mark not in TRUST:
            problems.append("%s: the trust mark '%s' is not one of: %s" % (rel, mark or "(empty)", "; ".join(TRUST)))
        if is_plan_note(p):
            plan_map = (r[1] + "_moc").lower()
            if p.stem.lower() not in map_notes.get(plan_map, []):
                problems.append("%s: its plan map %s does not list it" % (rel, plan_map))
            if p.stem.lower() in in_a_rule_map:
                problems.append("%s: listed in %s; a plan note is never a rule" % (rel, in_a_rule_map[p.stem.lower()]))
            if mark in TRUST and mark != PROPOSAL and not quotes_decision(text):
                problems.append("%s: trust `%s`; a plan note is `proposal` unless its Source line quotes the "
                                "decision (<who>'s decision: \"...\")" % (rel, mark))
        else:
            if p.stem.lower() not in in_a_map:
                problems.append("%s: is in no map" % rel)
            if mark == PROPOSAL:
                problems.append("%s: trust `proposal` outside plans/; a proposal lives in plans/<plan>/inbox/" % rel)
        if not [t for t in out if t != p.stem.lower()]:
            problems.append("%s: links to no other note or map" % rel)
        if not SOURCE_LINE.search(text):
            problems.append("%s: has no 'Source:' line" % rel)
        raw = RAW_LINE.search(text)
        raw_links = links(raw.group(1)) if raw else []
        if mark == IN_RAW:
            if not raw_links or not all(t in raw_names for t in raw_links):
                problems.append("%s: marked `source in raw/`, so it needs a 'Raw: [[file]]' line that links "
                                "files in raw/" % rel)
        elif raw:
            value = raw.group(1).strip()
            if raw_links and not all(t in raw_names for t in raw_links):
                problems.append("%s: the Raw line links a file that is not in raw/" % rel)
            elif not raw_links and not value.lower().startswith("none"):
                problems.append("%s: the Raw line must be a [[link]] to a file in raw/, or 'none'" % rel)
        credit = CREDIT_LINE.search(text)
        if credit and not credit.group(1).strip():
            problems.append("%s: the Credit line is empty; name the outside work, or remove the line" % rel)

    raw_dir = cm / RAW
    if raw_dir.is_dir():
        listed_sources = set(links(read(sources))) if sources.exists() else set()
        if not sources.exists():
            problems.append("%s/%s: missing; it must list every file in raw/" % (RAW, SOURCES))
        for p in every:
            if top(p) == RAW and p != sources and len(parts(p)) == 2:
                if p.stem.lower() not in listed_sources and p.name.lower() not in listed_sources:
                    problems.append("%s: raw/%s does not list it" % (p.relative_to(cm), SOURCES))

    print("Notes in each folder (maps not counted):")
    for area in sorted(counts):
        print("  %s: %d" % (area, counts[area]))
    print("  total: %d notes, %d maps, %d plan(s)" % (sum(counts.values()), len(maps), len(plan_names)))
    print("Notes for each trust mark:")
    for mark in sorted(marks):
        print("  %s: %d" % (mark, marks[mark]))
    print("Notes in each map:")
    for m in sorted(map_notes):
        print("  %s: %s" % (m, "%d plan(s)" % len(plan_names) if m == PLANS_MOC else len(map_notes[m])))
    return problems, counts


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a notes folder (context-management/).")
    ap.add_argument("--cm", default="context-management", help="the notes folder (default: ./context-management)")
    ap.add_argument("--write-index", action="store_true", help="rewrite the map lines in INDEX.md first")
    a = ap.parse_args(argv)
    problems, _ = check(a.cm, a.write_index)
    if problems:
        print("\nFAIL: %d problem(s)" % len(problems))
        for line in problems:
            print("  - " + line)
        return 1
    print("\nPASS: every link points to a file, every folder is flat, every map is in place and in INDEX with the "
          "right count, every note is in a map with its Source line and a known trust mark, and every plan note "
          "is a proposal or quotes its decision.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
