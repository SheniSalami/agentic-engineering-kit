#!/usr/bin/env python3
"""Checks a Day 1 brief (made from templates/brief.md). It reads and changes nothing.

    python3 .agents/skills/ideation/scripts/check_brief.py <brief.md> --name "<their name>"

It fails (exit 1, one line per problem) when:
  * the brief is longer than one page (80 lines);
  * the title is not "# Brief: <app name>", or the Status line is missing;
  * a part is missing, doubled, out of order or empty. The parts, in order: The idea in one line,
    Who it is for, The main job, The screens, What it is not, Done means, Look and feel,
    Questions for <their name>;
  * "The main job" has fewer than 3 or more than 9 numbered steps;
  * a question (### N. ...) has no "Best assumption:" line, or the questions are not numbered 1, 2, 3...;
  * a template blank such as <app name> is still in the text.
A brief with no gaps writes "None." under its questions heading.
It ends with PASS or FAIL. Python 3.9, standard library only, no network.
"""

import argparse
import re
import sys
from pathlib import Path

MAX_LINES = 80
PARTS = ["The idea in one line", "Who it is for", "The main job", "The screens", "What it is not",
         "Done means", "Look and feel", "Questions for {name}"]
BLANK = re.compile(r"<(?!!--)[a-z][^<>\n]{0,60}>")


def check(text, name):
    problems = []
    text = text.replace("\r\n", "\n")
    lines = text.rstrip("\n").split("\n")
    if len(lines) > MAX_LINES:
        problems.append("the brief has %d lines; one page is %d lines at most" % (len(lines), MAX_LINES))
    if not re.match(r"^# Brief: \S", lines[0] if lines else ""):
        problems.append('the first line must be "# Brief: <app name>"')
    if not re.search(r"^Status: BRIEF for .+", text, re.M):
        problems.append('a "Status: BRIEF for <their name> (<date>)" line is missing')
    want = [p.format(name=name) for p in PARTS]
    heads = re.findall(r"^## (.+?)\s*$", text, re.M)
    for p in want:
        n = heads.count(p)
        if n != 1:
            problems.append('the part "## %s" is %s' % (p, "missing" if n == 0 else "there %d times" % n))
    extra = [h for h in heads if h not in want]
    for h in extra:
        problems.append('"## %s" is not a part of the brief (use ### inside a part)' % h)
    found = [h for h in heads if h in want]
    if not problems and found != want:
        problems.append("the parts are out of order; the order is: " + "; ".join(want))
    body = {}
    for m in re.finditer(r"^## (.+?)\s*$\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        body[m.group(1)] = m.group(2)
    for p in want:
        if p in body and not re.sub(r"<!--.*?-->", "", body[p], flags=re.S).strip():
            problems.append('the part "## %s" is empty' % p)
    steps = re.findall(r"^\d+\.\s+\S", body.get("The main job", ""), re.M)
    if "The main job" in body and not 3 <= len(steps) <= 9:
        problems.append('"## The main job" has %d numbered steps; it needs 3 to 9' % len(steps))
    q = body.get(want[-1], "")
    qs = re.findall(r"^### (\d+)\. (.+)$", q, re.M)
    if want[-1] in body and not qs and not re.search(r"^None\.?\s*$", q, re.M):
        problems.append('"## %s" has no "### 1. ..." question; write "None." when there is no gap' % want[-1])
    if [int(n) for n, _ in qs] != list(range(1, len(qs) + 1)):
        problems.append("the questions must be numbered 1, 2, 3 ... in order")
    for block in re.split(r"^(?=### \d+\. )", q, flags=re.M):
        m = re.match(r"### (\d+)\. ", block)
        if m and not re.search(r"^Best assumption:\s*\S", block, re.M):
            problems.append('question %s has no "Best assumption:" line' % m.group(1))
    for i, line in enumerate(lines, 1):
        for blank in BLANK.findall(re.sub(r"<!--.*?-->", "", line)):
            problems.append("line %d still holds the template blank %s" % (i, blank))
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a Day 1 brief.")
    ap.add_argument("brief")
    ap.add_argument("--name", required=True, help='the person\'s name, as in "## Questions for <name>"')
    a = ap.parse_args(argv)
    problems = check(Path(a.brief).read_text(encoding="utf-8"), a.name.strip())
    if problems:
        print("FAIL: %d problem(s)" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS: one page, the eight parts in order, 3 to 9 steps in the main job, every gap has a best assumption.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
