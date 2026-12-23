#!/usr/bin/env python3
"""Write house-format notes, maps and word-for-word source copies into the notes folder (context-management/).

The agent (see SKILL.md) writes the prose and the JSON spec. This script only formats, files, links and checks.
It never invents content.

Usage (--cm comes before the command; default: context-management/ in the repo that holds this skill,
else ./context-management):
    python3 zettel.py [--cm DIR] init
    python3 zettel.py [--cm DIR] raw  --file PATH --name YYYY-MM-DD_short-name --from "where it came from"
                                      --date YYYY-MM-DD [--title TITLE] [--notes "what it feeds"]
                                      [--mask "Name"]... [--force]
    python3 zettel.py [--cm DIR] new  --spec spec.json [--verbatim] [--body-file PATH] [--force] [--dry-run]
    python3 zettel.py [--cm DIR] moc  --spec spec.json [--force] [--dry-run]
    python3 zettel.py [--cm DIR] plan --spec plan.json [--force] [--dry-run]
    python3 zettel.py [--cm DIR] check [--no-index]

Order of work: `raw` first when the source can be kept (the source, word for word), then `new` for each note,
then `moc` for a new map. `new` refuses a note with no map, no trust mark, a missing raw file, a subfolder,
or a map that already has 40 notes. `new`, `moc`, `plan` and `check` rebuild the map lines in INDEX.md and run
every check (scripts/check.py).

`new` spec keys:
    title (req), summary, body, source (req), trust (one of the five marks; or let `raw` decide it),
    raw (a list of raw/ file names -> `source in raw/`; "kept" -> `source kept by the author, not public`;
         "idea" -> `untested idea`), credit (outside work: author, work, public link),
    related[], maps[{moc, hook (req), section}], tags[], folder ("inbox" by default, or an area folder)
A plan note (an idea still being tested or decided) goes in plans/<plan>/inbox/: pass "plan".
Its trust mark is `proposal` unless you pass "decision_words" (the decider's own words) and "decided_by";
the script quotes them in the Source line. A plan note goes only in its own plan map.
`plan` spec keys: name (req), read_when (req), keywords[] (req), not_for (req), hook (req), sections[], source, raw[]
`moc` spec keys: title (req), read_when (req), keywords[] (req), not_for (req),
    sections[{heading, items[{note, hook}]}], source, raw[]

Python 3.9, standard library only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as checker  # noqa: E402  (the checker next to this file)

MAX_MAP_NOTES = checker.MAX_MAP_NOTES
RAW_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+$")
LINK = checker.LINK
RAW_WORDS = {"idea": checker.IDEA, "kept": checker.KEPT}

INDEX_DEFAULT = """# Notes: INDEX

**The goal:** every agent finds the rules it needs before any change, without opening every note.

## Maps

## How to look something up

1. Read this INDEX.
2. Open only the maps that match your task. Each map gives one line per note that says what the rule is.
   The maps in moc/ hold rules. A plan note (in plans/) is never a rule; never build on it as one.
3. Open only the notes you need. Each note has a trust mark: read it before you build on the note.
4. To compare every map at once, read only the front matter of each map (the first 6 lines of each file in moc/).
5. If no map matches, search the notes for a word (for example `grep -ril "<word>" context-management/inbox`).

To add a note or a map, use the zettel skill.
"""

SOURCES_DEFAULT = """# Sources

Each file in raw/ is a source, word for word. One row per file.

| Raw file | Where it came from | Date it is from | Notes made from it |
|---|---|---|---|
"""

PLANS_MOC_DEFAULT = """---
name: plans_moc
read_when: you plan, test or decide something that is not yet a rule; each plan has its own folder and map.
keywords: [plans, planning, proposal, proposals, options, ideas, brainstorm, v1, test, decide, draft]
not_for: settled rules (read the maps in moc/, listed in INDEX). A plan note is never a rule.
---
# Plans MOC

A plan note is a proposal: an idea or option that is not tested or decided. It becomes a rule only by a new note outside plans/, after a test or a decision by the person who owns the project.

**Plans**

Back to [[INDEX]]
"""

CM = None  # set in main()


def find_cm() -> Path:
    if CM is not None:
        cm = Path(CM).expanduser().resolve()
    else:
        here = Path(__file__).resolve().parents[4] / "context-management"
        cm = here if here.is_dir() else Path.cwd() / "context-management"
    if not (cm / "INDEX.md").is_file():
        raise SystemExit("No INDEX.md in %s. Make the notes folder first with `zettel.py --cm %s init`." % (cm, cm))
    return cm


def slugify(title: str) -> str:
    s = str(title).strip().strip("[]").replace("&", "And")
    s = re.sub(r"[’'`]", "", s)
    s = re.sub(r"[^0-9A-Za-z_ ]+", " ", s)
    return "_".join(s.replace("_", " ").split())


def moc_name(name: str) -> str:
    s = re.sub(r"(_moc|\s+moc)$", "", slugify(name).lower(), flags=re.I)
    return s + "_moc"


def link_list(items: List[str]) -> str:
    return ", ".join("[[%s]]" % x for x in items)


def note_folders(cm: Path) -> List[Path]:
    return [d for d in cm.iterdir() if d.is_dir() and d.name not in ("raw", "moc", "__pycache__")]


def note_names(cm: Path) -> set:
    rules = {p.stem.lower() for d in note_folders(cm) if d.name != "plans" for p in d.glob("*.md")}
    return rules | {p.stem.lower() for p in cm.glob("plans/*/inbox/*.md")}


def map_path(cm: Path, name: str) -> Path:
    n = moc_name(name)
    if n == "plans_moc":
        return cm / "plans" / "plans_moc.md"
    plan = cm / "plans" / n[:-4] / (n + ".md")
    return plan if plan.is_file() else cm / "moc" / (n + ".md")


def write(path: Path, text: str, force: bool, dry_run: bool) -> bool:
    if dry_run:
        print("----- DRY RUN: %s -----\n%s" % (path, text))
        return False
    if path.exists() and not force:
        raise SystemExit("Refusing to overwrite %s (use --force)" % path)
    path.write_text(text, encoding="utf-8")
    print("WROTE %s" % path)
    return True


def run_check(cm: Path, write_index: bool = True) -> int:
    problems, _ = checker.check(cm, write_index)
    if problems:
        print("\nFAIL: %d problem(s)" % len(problems))
        for line in problems:
            print("  - " + line)
        print("NOT DONE: the check found problems. Fix them, then run `zettel.py check` until it says PASS.")
        return 1
    print("\nPASS: every note is in a map, has its Source line and a known trust mark, and every link points to a file.")
    return 0


FOOT = re.compile(r"^(Source:|Trust:|Raw:|Back to \[\[(INDEX|plans_moc)\]\])")


def add_to_map(cm: Path, moc: str, note: str, hook: str, section: str = "") -> None:
    path = map_path(cm, moc)
    if not path.is_file():
        raise SystemExit("No map %s. Make it first with `zettel.py moc`." % path.relative_to(cm))
    lines = path.read_text(encoding="utf-8").splitlines()
    listed_all = {t.strip().lower() for t in LINK.findall("\n".join(lines))}
    if note.lower() in listed_all:
        print("MAP %s already lists [[%s]]" % (path.name, note))
        return
    if len(listed_all & note_names(cm)) >= MAX_MAP_NOTES:
        raise SystemExit("Map %s already lists %d notes, the limit. Split it into smaller maps."
                         % (path.name, MAX_MAP_NOTES))
    entry = "- [[%s]]: %s" % (note, hook.strip())
    lines = [l for l in lines if l.strip() != "No notes yet."]
    at = None
    if section:
        head = next((i for i, l in enumerate(lines) if l.strip() == "**%s**" % section.strip()), None)
        if head is None:
            foot = next((i for i, l in enumerate(lines) if FOOT.match(l)), len(lines))
            lines[foot:foot] = ["**%s**" % section.strip(), entry, ""]
            at = -1
        else:
            at = head + 1
            while at < len(lines) and lines[at].startswith("- "):
                at += 1
    if at is None:
        bullets = [i for i, l in enumerate(lines) if l.startswith("- [[")]
        if bullets:
            at = bullets[-1] + 1
        else:
            foot = next((i for i, l in enumerate(lines) if FOOT.match(l)), len(lines))
            lines[foot:foot] = [entry, ""]
            at = -1
    if at != -1:
        lines.insert(at, entry)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print("MAP %s lists [[%s]]" % (path.name, note))


def cmd_init(a: argparse.Namespace) -> int:
    """Make an empty notes folder: INDEX.md, inbox/ and moc/. raw/ is made by the first `raw`."""
    if CM is not None:
        cm = Path(CM).expanduser().resolve()
    else:
        cm = Path.cwd() / "context-management"
    for d in ("inbox", "moc"):
        (cm / d).mkdir(parents=True, exist_ok=True)
        (cm / d / ".keep").touch()
    if not (cm / "INDEX.md").exists():
        (cm / "INDEX.md").write_text(INDEX_DEFAULT, encoding="utf-8")
        print("WROTE %s" % (cm / "INDEX.md"))
    print("NOTES FOLDER %s" % cm)
    return run_check(cm)


def cmd_raw(a: argparse.Namespace) -> int:
    cm = find_cm()
    if not RAW_NAME.match(a.name):
        raise SystemExit("--name must look like 2026-12-10_short-name (date, underscore, lower-case words with dashes)")
    text = Path(a.file).read_text(encoding="utf-8")
    masked = 0
    for name in a.mask or []:
        text, n = re.subn(r"\b%s\b" % re.escape(name), "[a private name]", text, flags=re.I)
        masked += n
    title = a.title or a.name.split("_", 1)[1].replace("-", " ").capitalize()
    head = ["# %s (source copy)" % title, "",
            "Where it came from: %s" % a.source_from,
            "Date it is from: %s" % a.date,
            "How it was copied: word for word. " + (
                "Changes: %d private name(s) replaced with \"[a private name]\". Nothing else is changed." % masked
                if a.mask else "Nothing is changed."),
            "", "---", ""]
    (cm / "raw").mkdir(exist_ok=True)
    if not write(cm / "raw" / (a.name + ".md"), "\n".join(head) + text.rstrip("\n") + "\n", a.force, False):
        return 1
    sources = cm / "raw" / "SOURCES.md"
    if not sources.exists():
        sources.write_text(SOURCES_DEFAULT, encoding="utf-8")
    s = sources.read_text(encoding="utf-8")
    if "[[%s]]" % a.name not in s:
        row = "| [[%s]] | %s | %s | %s |" % (a.name, a.source_from.replace("|", "/"), a.date,
                                            a.notes or "(add the notes made from it)")
        lines = s.rstrip("\n").splitlines()
        last = max(i for i, l in enumerate(lines) if l.startswith("|"))
        lines.insert(last + 1, row)
        sources.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("SOURCES.md lists [[%s]]" % a.name)
    print("RAW [[%s]]" % a.name)
    return 0


def trust_for(spec: Dict) -> str:
    if spec.get("_trust"):
        return spec["_trust"]
    if spec.get("verbatim"):
        return checker.VERBATIM
    if spec.get("trust"):
        t = str(spec["trust"]).strip().strip("`")
        if t not in checker.TRUST or t == checker.PROPOSAL:
            raise SystemExit("`trust` must be one of: %s" % "; ".join(k for k in checker.TRUST if k != checker.PROPOSAL))
        return t
    raw = spec.get("raw")
    if isinstance(raw, str) and raw in RAW_WORDS:
        return RAW_WORDS[raw]
    if isinstance(raw, list) and raw:
        return checker.IN_RAW
    raise SystemExit("the spec needs a trust mark: `raw` (a list of raw/ files, \"kept\" or \"idea\") or `trust`")


def render_note(spec: Dict) -> str:
    tier = trust_for(spec)
    raw = spec.get("raw")
    if spec.get("verbatim"):
        lines = [str(spec.get("body", "")).rstrip("\n"), ""]
    else:
        lines = ["# %s" % str(spec["title"]).strip()]
        if str(spec.get("summary", "")).strip():
            lines.append("> %s" % str(spec["summary"]).strip())
        if str(spec.get("status", "")).strip():
            lines += ["", "Status: %s" % str(spec["status"]).strip()]
        lines += ["", str(spec.get("body", "")).strip(), ""]
    related = [slugify(r) for r in spec.get("related", [])] + [moc_name(m["moc"]) for m in spec.get("maps", [])]
    lines += ["Source: %s" % str(spec["source"]).strip(),
              "Trust: `%s` — %s" % (tier, checker.TRUST[tier])]
    if isinstance(raw, list) and raw:
        lines.append("Raw: %s" % link_list([str(r).strip().strip("[]") for r in raw]))
    if str(spec.get("credit", "")).strip():
        lines.append("Credit: %s" % str(spec["credit"]).strip())
    if related:
        lines.append("Related: %s" % link_list(list(dict.fromkeys(related))))
    if spec.get("tags"):
        lines.append("Tags: %s" % ", ".join(str(t).strip().lstrip("#") for t in spec["tags"]))
    return "\n".join(lines).rstrip() + "\n"


def cmd_new(a: argparse.Namespace) -> int:
    cm = find_cm()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    if a.verbatim:
        spec["verbatim"] = True
    if a.body_file:
        spec["body"] = Path(a.body_file).read_text(encoding="utf-8")
    if spec.get("verbatim") and not spec.get("title"):
        m = re.search(r"^#\s+(.+?)\s*$", str(spec.get("body", "")), re.M)
        if not m:
            raise SystemExit("a verbatim note needs a `title` or a '# Heading' in the body")
        spec["title"] = m.group(1)
    for key in ("title", "source"):
        if not spec.get(key):
            raise SystemExit("the spec needs `%s`" % key)
    plan = str(spec.get("plan", "")).strip().lower()
    if plan:
        if not (cm / "plans" / plan / (plan + "_moc.md")).is_file():
            raise SystemExit("No plan %r. Make it first with `zettel.py plan`." % plan)
        if not str(spec.get("status", "")).strip():
            raise SystemExit("a plan note needs `status`: proposed, being tested, or decided (and by whom)")
        if not spec.get("maps"):
            if not spec.get("hook"):
                raise SystemExit("a plan note needs `hook`: the line for it in its plan map")
            spec["maps"] = [{"moc": plan, "hook": spec["hook"], "section": spec.get("section", "")}]
        wrong = [m["moc"] for m in spec["maps"] if moc_name(m["moc"]) != plan + "_moc"]
        if wrong:
            raise SystemExit("a plan note goes only in its own plan map (%s_moc), never in a rule map: %s"
                             % (plan, ", ".join(wrong)))
        words = str(spec.get("decision_words", "")).strip().strip('"')
        if words:
            who = str(spec.get("decided_by", "")).strip()
            if not who:
                raise SystemExit("`decision_words` needs `decided_by`: the person who decided")
            if not isinstance(spec.get("raw"), list):
                raise SystemExit("a decision needs its source saved in raw/ first (zettel.py raw)")
            spec["source"] = "%s. %s's decision: \"%s\"" % (str(spec["source"]).strip().rstrip("."), who, words)
        else:
            spec["_trust"] = checker.PROPOSAL
        spec["folder"] = "plans/%s/inbox" % plan
    if not spec.get("maps") or not all(m.get("moc") and m.get("hook") for m in spec["maps"]):
        raise SystemExit("the spec needs `maps`: at least one {moc, hook}; every note is in a map")
    trust_for(spec)  # refuses a note with no trust mark before anything is written
    folder = str(spec.get("folder", "inbox")).strip("/")
    if not plan and (folder in ("raw", "moc", "plans") or "/" in folder or not (cm / folder).is_dir()):
        raise SystemExit("`folder` must be inbox or an existing area folder (no subfolders); "
                         "for a plan note pass `plan`: %r" % folder)
    if isinstance(spec.get("raw"), list):
        missing = [r for r in spec["raw"] if not (cm / "raw" / (str(r).strip("[]") + ".md")).exists()
                   and not (cm / "raw" / str(r).strip("[]")).exists()]
        if missing:
            raise SystemExit("save the source in raw/ first (zettel.py raw); not found: %s" % ", ".join(missing))
    name = slugify(spec["title"])
    for m in spec["maps"]:
        path = map_path(cm, m["moc"])
        if not plan and path.parent.name != "moc":
            raise SystemExit("a rule note goes in a map in moc/, not in a plan map: %s" % m["moc"])
        if not path.is_file():
            raise SystemExit("No map %s. Make it first with `zettel.py moc`." % path.relative_to(cm))
        n = len({t.strip().lower() for t in LINK.findall(path.read_text(encoding="utf-8"))} & note_names(cm))
        if n >= MAX_MAP_NOTES:
            raise SystemExit("Map %s already lists %d notes, the limit. Split it into smaller maps." % (path.name, n))
    if not write(cm / folder / (name + ".md"), render_note(spec), a.force, a.dry_run):
        return 0
    for m in spec["maps"]:
        add_to_map(cm, m["moc"], name, m["hook"], m.get("section", ""))
    print("WIKILINK [[%s]]" % name)
    return run_check(cm)


def one_line(v: str, field: str) -> str:
    v = " ".join(str(v).split())
    if not v:
        raise SystemExit("the map spec needs `%s`" % field)
    return v


def cmd_moc(a: argparse.Namespace) -> int:
    cm = find_cm()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    name = moc_name(spec.get("title", ""))
    read_when = one_line(spec.get("read_when", ""), "read_when").rstrip(".") + "."
    keywords = [one_line(k, "keywords").replace(",", " ") for k in spec.get("keywords", [])]
    if not keywords:
        raise SystemExit("the map spec needs `keywords`: the words an agent would search for, with synonyms")
    not_for = one_line(spec.get("not_for", ""), "not_for").rstrip(".") + "."
    title = re.sub(r"\s*MOC$", "", str(spec["title"]).strip(), flags=re.I) + " MOC"
    lines = ["---", "name: %s" % name, "read_when: %s" % read_when,
             "keywords: [%s]" % ", ".join(keywords), "not_for: %s" % not_for, "---", "# %s" % title, ""]
    items = 0
    for sec in spec.get("sections", []):
        if sec.get("heading"):
            lines.append("**%s**" % sec["heading"].strip())
        for it in sec.get("items", []):
            lines.append("- [[%s]]: %s" % (slugify(it["note"]), it["hook"].strip()))
            items += 1
        lines.append("")
    if items > MAX_MAP_NOTES:
        raise SystemExit("%d notes is more than %d: split this map into smaller maps" % (items, MAX_MAP_NOTES))
    if not items:
        lines += ["No notes yet.", ""]
    if spec.get("source"):
        lines.append("Source: %s" % spec["source"].strip())
    if spec.get("raw"):
        lines.append("Raw: %s" % link_list(spec["raw"]))
    lines.append("Back to [[INDEX]]")
    (cm / "moc").mkdir(exist_ok=True)
    if not write(cm / "moc" / (name + ".md"), "\n".join(lines) + "\n", a.force, a.dry_run):
        return 0
    print("WIKILINK [[%s]]" % name)
    return run_check(cm)


def cmd_plan(a: argparse.Namespace) -> int:
    cm = find_cm()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    name = re.sub(r"[^a-z0-9]+", "_", str(spec.get("name", "")).strip().lower()).strip("_")
    if not name:
        raise SystemExit("the plan spec needs `name`, a short word such as ask")
    hook = one_line(spec.get("hook", ""), "hook")
    read_when = one_line(spec.get("read_when", ""), "read_when").rstrip(".") + "."
    keywords = [one_line(k, "keywords").replace(",", " ") for k in spec.get("keywords", [])]
    if not keywords:
        raise SystemExit("the plan spec needs `keywords`: the words an agent would search for, with synonyms")
    not_for = one_line(spec.get("not_for", ""), "not_for").rstrip(".") + "."
    title = str(spec.get("title") or name.replace("_", " ").title()).strip()
    folder = cm / "plans" / name
    if (folder / (name + "_moc.md")).exists() and not a.force:
        raise SystemExit("plan %r exists (use --force to rewrite its map)" % name)
    lines = ["---", "name: %s_moc" % name, "read_when: %s" % read_when, "keywords: [%s]" % ", ".join(keywords),
             "not_for: %s" % not_for, "---", "# %s Plan MOC" % title, ""]
    for heading in spec.get("sections", []):
        lines += ["**%s**" % str(heading).strip(), ""]
    lines += ["No notes yet.", ""]
    if spec.get("source"):
        lines.append("Source: %s" % spec["source"].strip())
    if spec.get("raw"):
        lines.append("Raw: %s" % link_list(spec["raw"]))
    lines.append("Back to [[plans_moc]]")
    if a.dry_run:
        print("----- DRY RUN: %s -----\n%s" % (folder / (name + "_moc.md"), "\n".join(lines)))
        return 0
    (folder / "inbox").mkdir(parents=True, exist_ok=True)
    (folder / "inbox" / ".keep").touch()
    write(folder / (name + "_moc.md"), "\n".join(lines) + "\n", True, False)
    pm = cm / "plans" / "plans_moc.md"
    if not pm.exists():
        pm.write_text(PLANS_MOC_DEFAULT, encoding="utf-8")
        print("WROTE %s" % pm)
    pl = pm.read_text(encoding="utf-8").splitlines()
    if "[[%s_moc]]" % name not in "\n".join(pl):
        head = next((i for i, l in enumerate(pl) if l.strip() == "**Plans**"), None)
        if head is None:
            foot = next((i for i, l in enumerate(pl) if FOOT.match(l)), len(pl))
            pl[foot:foot] = ["**Plans**", "- [[%s_moc]]: %s" % (name, hook), ""]
        else:
            at = head + 1
            while at < len(pl) and pl[at].startswith("- "):
                at += 1
            pl.insert(at, "- [[%s_moc]]: %s" % (name, hook))
        pm.write_text("\n".join(pl).rstrip() + "\n", encoding="utf-8")
        print("MAP plans_moc.md lists [[%s_moc]]" % name)
    print("PLAN plans/%s/ (notes go in plans/%s/inbox/ with `new` and \"plan\": \"%s\")" % (name, name, name))
    return run_check(cm)


def cmd_check(a: argparse.Namespace) -> int:
    return run_check(find_cm(), write_index=not a.no_index)


def main(argv=None) -> int:
    global CM
    ap = argparse.ArgumentParser(description="Write notes, maps and source copies into the notes folder.")
    ap.add_argument("--cm", help="the notes folder (default: context-management/ of this repo)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init", help="make an empty notes folder")
    i.set_defaults(func=cmd_init)
    r = sub.add_parser("raw", help="save a source word for word in raw/ and list it in raw/SOURCES.md")
    r.add_argument("--file", required=True)
    r.add_argument("--name", required=True)
    r.add_argument("--from", dest="source_from", required=True)
    r.add_argument("--date", required=True)
    r.add_argument("--title")
    r.add_argument("--notes")
    r.add_argument("--mask", action="append", help="a private name to replace with [a private name]; repeat it")
    r.add_argument("--force", action="store_true")
    r.set_defaults(func=cmd_raw)
    for name, fn in (("new", cmd_new), ("moc", cmd_moc), ("plan", cmd_plan)):
        p = sub.add_parser(name)
        p.add_argument("--spec", required=True)
        p.add_argument("--force", action="store_true")
        p.add_argument("--dry-run", action="store_true")
        p.set_defaults(func=fn)
        if name == "new":
            p.add_argument("--verbatim", action="store_true", help="the body is the source, word for word")
            p.add_argument("--body-file", help="read the body from this file")
    c = sub.add_parser("check", help="rebuild the map lines in INDEX.md, then run every check")
    c.add_argument("--no-index", action="store_true", help="check only; change nothing")
    c.set_defaults(func=cmd_check)
    a = ap.parse_args(argv)
    CM = a.cm
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
