#!/usr/bin/env python3
"""Checks the team's handoff notes. It reads and changes nothing.

    python3 .agents/skills/agent-team/scripts/check_handoffs.py [--root <repo>]

It prints one line per check, PASS or FAIL, and ends with the number of FAILs (exit 1 if any):
  * .team/TEAM.md names the lead and a mode: claude, codex or one-agent;
  * every department file named in TEAM.md exists and has no session column;
  * every member in a department file has a handoff note;
  * every note has 60 lines at most and the nine sections, in order;
  * both sides of every Order line match (a line that names the lead passes by rule: the team is flat);
  * every interface pointer ("see <Provider> > Shared interfaces") leads to the provider's note, and the
    provider's Shared interfaces section names the thing;
  * every note's Session section holds one session name, or `closed`.

The roster comes from .team/TEAM.md (the lead, the mode, and the department files named in backticks)
and the first column of each department file's table.

Python 3.9, standard library only, no network.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Set

SECTIONS = ["Your job now", "Files I own, and why", "Order", "Shared interfaces", "Session",
            "Done", "In progress", "Open questions", "Blockers"]
MODES = ("claude", "codex", "one-agent")
MAX_LINES = 60
POINTER = re.compile(r"I rely on:\s*(.+?):\s*see\s+([A-Za-z]+)\s*>\s*Shared interfaces", re.I)


class Report:
    def __init__(self):
        self.results = []

    def say(self, ok: bool, text: str) -> None:
        self.results.append((ok, text))
        print("%s  %s" % ("PASS" if ok else "FAIL", text))


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def sections(text: str) -> Dict[str, List[str]]:
    out, cur = {}, None
    for line in text.split("\n"):
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def roster(team: Path, rep: Report):
    t = read(team / "TEAM.md")
    m = re.search(r"^- Lead:\s*([A-Za-z]+)", t, re.M)
    rep.say(bool(m), "TEAM.md names the lead ('- Lead: <Name>')")
    lead = m.group(1) if m else "Lead"
    mode = re.search(r"^- Mode:\s*(\S+)\s*$", t, re.M)
    rep.say(bool(mode) and mode.group(1) in MODES,
            "TEAM.md mode is one of %s (found %s)" % (", ".join(MODES), mode.group(1) if mode else "none"))
    members = {}
    deps = re.findall(r"`\.team/([^`]+\.md)`", t)
    rep.say(bool(deps), "TEAM.md names at least one department file in backticks")
    for dep in deps:
        f = team / dep
        if not f.exists():
            rep.say(False, "department file .team/%s named in TEAM.md exists" % dep)
            continue
        rows = [l for l in read(f).split("\n") if l.startswith("|")]
        if rows:
            head = [c.strip().lower() for c in rows[0].strip("|").split("|")]
            rep.say(not any(h in ("session", "tab id", "tab") for h in head),
                    ".team/%s has no session column (sessions live in the notes)" % dep)
        for r in rows[2:]:
            name = r.strip("|").split("|")[0].strip()
            if name:
                members[name] = dep
    return lead, members


def names_in(text: str, known: Set[str]) -> Set[str]:
    return {w for w in re.findall(r"[A-Za-z]+", text) if w in known}


def order_sides(lines: List[str], known: Set[str]):
    """({names I wait for}, {names that wait for me}) from the Order section."""
    waits_for, waited_by = set(), set()
    for line in lines:
        bare = re.sub(r"\([^)]*\)", "", line.strip().lstrip("- "))
        for sent in re.split(r"(?<=[.;])\s+", bare):
            low = sent.lower()
            if low.startswith("i wait for"):
                waits_for |= names_in(sent.split(":", 1)[-1], known)
            elif low.startswith("waits for me"):
                waited_by |= names_in(sent.split(":", 1)[-1], known)
            elif re.search(r"\bwaits? for me\b", low):
                waited_by |= names_in(sent[:low.index("wait")], known)
    return waits_for, waited_by


def check(root: Path) -> int:
    rep = Report()
    team = root / ".team"
    if not (team / "TEAM.md").exists():
        print("FAIL  no .team/TEAM.md under %s: the team is not set up" % root)
        return 1
    lead, members = roster(team, rep)
    known = set(members) | {lead}
    notes = {}
    for name in sorted(members):
        f = team / "handoffs" / ("%s.md" % name)
        rep.say(f.exists(), "%s has a handoff note" % name)
        if not f.exists():
            continue
        text = read(f)
        n = len(text.rstrip("\n").split("\n"))
        rep.say(n <= MAX_LINES, "%s note: %d lines (at most %d)" % (name, n, MAX_LINES))
        heads = [h for h in sections(text) if h in SECTIONS]
        missing = [s for s in SECTIONS if s not in heads]
        rep.say(not missing and heads == SECTIONS,
                "%s note: the nine sections, in order%s" % (name, (": missing " + ", ".join(missing)) if missing
                                                            else ("" if heads == SECTIONS else ": wrong order")))
        notes[name] = sections(text)

    sides = {n: order_sides(s.get("Order", []), known) for n, s in notes.items()}
    for a in sorted(sides):
        waits_for, waited_by = sides[a]
        if not waits_for and not waited_by and not any("nobody" in l.lower() for l in notes[a].get("Order", [])):
            rep.say(False, "%s Order: an 'I wait for' or 'Waits for me' line, or 'nobody'" % a)
        for b in sorted(waits_for):
            if b == lead:
                rep.say(True, "%s waits for %s: a line that names the lead passes by rule" % (a, b))
            else:
                rep.say(b in sides and a in sides[b][1], "%s waits for %s, and %s writes 'Waits for me: %s'" % (a, b, b, a))
        for b in sorted(waited_by):
            if b == lead:
                rep.say(True, "%s waits for %s: a line that names the lead passes by rule" % (b, a))
            else:
                rep.say(b in sides and a in sides[b][0], "%s waits for %s, and %s writes 'I wait for: %s'" % (b, a, b, a))

    for a, s in sorted(notes.items()):
        for line in s.get("Shared interfaces", []):
            m = POINTER.search(line)
            if not m:
                continue
            thing, prov = m.group(1).strip(), m.group(2)
            provided = "\n".join(notes.get(prov, {}).get("Shared interfaces", []))
            key = thing.split()[0]
            rep.say(prov in notes and key in provided,
                    "%s relies on '%s': %s > Shared interfaces names it" % (a, thing, prov))

    for name, s in sorted(notes.items()):
        values = [l.strip().lstrip("- ").strip() for l in s.get("Session", []) if l.strip() and not l.strip().startswith("<!--")]
        rep.say(len(values) == 1 and not values[0].startswith("("),
                "%s Session: one session name or 'closed' (found %d line(s))" % (name, len(values)))

    fails = sum(1 for ok, _ in rep.results if not ok)
    print("\n%d checks, %d FAIL" % (len(rep.results), fails))
    return 1 if fails else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="the repo that holds .team/ (default: this folder)")
    a = ap.parse_args(argv)
    return check(Path(a.root).resolve())


if __name__ == "__main__":
    sys.exit(main())
