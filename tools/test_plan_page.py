#!/usr/bin/env python3
"""test_plan_page.py: prove the plan page builder keeps the house shape and puts the person's name in.

    python3 tools/test_plan_page.py

Each case changes one thing in a COPY of a good made-up plan (sample-plan-for-tests.md), in a
temporary folder, and runs plan_page.py on it as a person would. A broken copy must be refused (exit 2)
with the named reason; a good copy must give a page with the named text. Reads and writes only inside
its own temporary folder. No network.
"""
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "plan_page.py")
GOOD = os.path.join(HERE, "sample-plan-for-tests.md")  # a made-up plan waiting for Ana's yes
TEMPLATE = os.path.join(HERE, "plan_template.md")


def section(md, head):
    m = re.search(r"^## " + re.escape(head) + r".*$", md, re.M)
    nxt = re.search(r"^## ", md[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(md)
    return m.start(), end


def drop(md, head):
    a, b = section(md, head)
    return md[:a] + md[b:]


def swap(md, h1, h2):
    a1, b1 = section(md, h1)
    a2, b2 = section(md, h2)
    assert b1 <= a2
    return md[:a1] + md[a2:b2] + md[b1:a2] + md[a1:b1] + md[b2:]


def acceptance(md, n):
    a, b = section(md, "Acceptance criteria")
    body = md[a:b]
    points = re.findall(r"^\d+\. .*$", body, re.M)
    keep = points[:n] if n <= len(points) else points + ["%d. extra point." % i for i in range(len(points) + 1, n + 1)]
    body = re.sub(r"^\d+\. .*\n?", "", body, flags=re.M).rstrip("\n") + "\n\n" + "\n".join(keep) + "\n\n"
    return md[:a] + body + md[b:]


def add_part(md, before, text):
    a, _ = section(md, before)
    return md[:a] + text + md[a:]


def named(md, name):
    """The plan with the person's name changed everywhere."""
    return md.replace("Ana", name)


LONG_PATH = "app/src/screens/plans/PlanDetailScreenWithHybridDataView.tsx"  # 60 characters, no spaces


def run(md, name="Ana", extra=(), raw=None):
    """Run the tool on a copy. Returns (exit code, stderr, page text or None, temp folder path)."""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "plan.md")
        with open(p, "wb") as fh:
            fh.write(raw if raw is not None else md.encode("utf-8"))
        args = [sys.executable, TOOL, p] + (["--name", name] if name is not None else []) + list(extra)
        r = subprocess.run(args, capture_output=True, text=True, cwd=d)
        out = os.path.join(d, "page.html") if "--out" in extra else os.path.join(d, "plan.html")
        page = open(out, encoding="utf-8").read() if os.path.isfile(out) else None
        return r.returncode, r.stderr, page, d


def acceptance_items(page):
    m = re.search(r'<h2 id="acceptance-criteria[^"]*">.*?</h2>\s*(.*?)<h2', page, re.S)
    return len(re.findall(r"<li>", m.group(1))) if m else -1


def main():
    good = open(GOOD, encoding="utf-8").read()
    research = drop(drop(good, "Input contract"), "Must-hold rules").replace("Status: PLAN", "Kind: research\nStatus: PLAN", 1)
    approved_old = drop(good, "Bottom line").replace("Status: PLAN for Ana's yes", "Status: APPROVED", 1)
    decomposed = unicodedata.normalize("NFD", "Zoë")  # the same name, typed with a separate accent mark
    template = open(TEMPLATE, encoding="utf-8").read()
    long_path = good.replace("## Context\n", "## Context\n\n| Step | Where |\n|---|---|\n| Save | " + LONG_PATH + " |\n", 1)

    # (name, plan text, --name, extra args, want exit, text stderr must hold, check on the page or None)
    cases = [
        ("the good plan renders", good, "Ana", (), 0, "", lambda p: p is not None),
        ('"Ana" gives "Questions for Ana"', good, "Ana", (), 0, "", lambda p: '<h2 id="questions">Questions for Ana</h2>' in p),
        ("the page has exactly five acceptance criteria", good, "Ana", (), 0, "", lambda p: acceptance_items(p) == 5),
        ('the "Run the plan" message starts with RUN THE PLAN:', good, "Ana", (), 0, "", lambda p: "copy(`RUN THE PLAN: ${D.plan}" in p),
        ("a research plan without contract and must-hold renders", research, "Ana", (), 0, "", None),
        ("an approved plan with an old shape renders, with a warning", approved_old, "Ana", (), 0, "warning", None),
        # the ten parts
        ("a nine-part plan (no flow) is refused", drop(good, "The flow"), "Ana", (), 2, 'no "## The flow" part', None),
        ("a nine-part plan with no Status line is refused", re.sub(r"^Status:.*\n", "", drop(good, "The flow"), flags=re.M), "Ana", (), 2, 'no "## The flow" part', None),
        ("no bottom line is refused", drop(good, "Bottom line"), "Ana", (), 2, 'no "## Bottom line" part', None),
        ("no context is refused", drop(good, "Context"), "Ana", (), 2, 'no "## Context" part', None),
        ("no how-it-is-checked is refused", drop(good, "How it is checked"), "Ana", (), 2, 'no "## How it is checked" part', None),
        ("no acceptance criteria is refused", drop(good, "Acceptance criteria"), "Ana", (), 2, 'no "## Acceptance criteria" part', None),
        ("an eleven-part plan (an extra part) is refused", add_part(good, "Acceptance criteria", "## Risks\n\n- One risk.\n\n"), "Ana", (), 2, '"## Risks" is an extra part', None),
        ("a doubled part is refused", add_part(good, "Strategic assumptions", "## Context\n\n- More context.\n\n"), "Ana", (), 2, '"## Context" appears 2 times', None),
        ("process before strategic is refused", swap(good, "Strategic assumptions", "Process assumptions"), "Ana", (), 2, "out of order", None),
        ("checks before must-hold is refused", swap(good, "Must-hold rules", "How it is checked"), "Ana", (), 2, "out of order", None),
        ("four acceptance points is refused", acceptance(good, 4), "Ana", (), 2, "have 4 numbered points", None),
        ("six acceptance points is refused", acceptance(good, 6), "Ana", (), 2, "have 6 numbered points", None),
        # the level lines
        ("no Touched-by line is refused", good.replace("Touched by: clients\n", "", 1), "Ana", (), 2, 'exactly one line "Touched by: ..."', None),
        ("a Touched-by word other than clients or team only is refused", good.replace("Touched by: clients", "Touched by: everyone", 1), "Ana", (), 2, 'the line "Touched by: everyone" is not valid', None),
        ("a split card (CARD-3b) renders", good.replace("Board card: none", "Board card: CARD-3b", 1), "Ana", (), 0, "", None),
        ("a board card with two letters is refused", good.replace("Board card: none", "Board card: CARD-3bb", 1), "Ana", (), 2, 'the line "Board card: CARD-3bb" is not valid', None),
        ("a team-only plan renders", good.replace("Touched by: clients", "Touched by: team only", 1), "Ana", (), 0, "", None),
        ("the template's unfilled Touched-by line is refused", good.replace("Touched by: clients", "Touched by: <clients, or team only>", 1), "Ana", (), 2, "Touched by", None),
        # the person's name
        ("a name with a space works", named(good, "Mary Ann"), "Mary Ann", (), 0, "", lambda p: ">Questions for Mary Ann</h2>" in p),
        ("a name with an accent works", named(good, "Zoë"), "Zoë", (), 0, "", lambda p: ">Questions for Zoë</h2>" in p),
        ("an accent typed another way still matches", named(good, decomposed), "Zoë", (), 0, "", lambda p: ">Questions for Zoë</h2>" in p),
        ("a one-letter name works", named(good, "J"), "J", (), 0, "", lambda p: ">Questions for J</h2>" in p),
        ("a name with a regex or HTML character works and is escaped", named(good, "O'Brien & Co"), "O'Brien & Co", (), 0, "", lambda p: ">Questions for O&#x27;Brien &amp; Co</h2>" in p),
        ("a name that is only the start of the heading's name is refused", named(good, "A B"), "A", (), 2, 'names "A B", but --name is "A"', None),
        ("another name than the heading's is refused", good, "Bea", (), 2, 'names "Ana", but --name is "Bea"', None),
        ("no --name is refused", good, None, (), 2, "usage", None),
        ("an empty --name is refused", good, " ", (), 2, "--name is empty", None),
        ("the page names no one but the person", good, "Ana", (), 0, "", lambda p: set(re.findall(r"Questions for ([^<]+)<", p)) == {"Ana"}),
        # files, line endings, network
        ("Windows line endings render", None, "Ana", (), 0, "", lambda p: ">Questions for Ana</h2>" in p),
        ("--check writes nothing", good, "Ana", ("--check",), 0, "", lambda p: p is None),
        ("--out writes the named file", good, "Ana", ("--out", "page.html"), 0, "", lambda p: p is not None),
        ("the page loads nothing from outside", good, "Ana", (), 0, "", lambda p: not re.search(r"<link\b|\bsrc=|@import|url\(", p)),
        ("a long path with no spaces in a table cell can wrap", long_path, "Ana", (), 0, "",
         lambda p: re.search(r"th,td\{[^}]*overflow-wrap:anywhere", p) is not None and "<td>" + LONG_PATH + "</td>" in p),
        ("the page holds no folder path", good, "Ana", (), 0, "", None),  # checked below
        ("a missing file is refused", good, "Ana", (), 2, "not found", None),  # run below
    ]
    bad = 0
    for name, md, who, extra, want_code, want_text, page_ok in cases:
        if name == "Windows line endings render":
            code, err, page, d = run(None, who, extra, raw=good.replace("\n", "\r\n").encode("utf-8"))
        elif name == "a missing file is refused":
            r = subprocess.run([sys.executable, TOOL, os.path.join(HERE, "no-such-plan.md"), "--name", "Ana"], capture_output=True, text=True)
            code, err, page, d = r.returncode, r.stderr, None, ""
        else:
            code, err, page, d = run(md, who, extra)
        ok = code == want_code and want_text in err
        if ok and page_ok is not None:
            ok = bool(page_ok(page))
        if ok and name == "the page holds no folder path":
            ok = page is not None and d not in page and os.path.realpath(d) not in page and HERE not in page
        bad += not ok
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  (exit %d: %s)" % (code, err.strip()[:200])))

    # the template
    t_ok = "two waves at most" in template
    print(("PASS  " if t_ok else "FAIL  ") + 'the template says a first build has "two waves at most"')
    bad += not t_ok
    sys.path.insert(0, HERE)
    import plan_page  # noqa: E402
    probs = plan_page.shape_problems(template.replace("<their name>", "Ana"), "Ana")
    t_ok = probs == []
    print(("PASS  " if t_ok else "FAIL  ") + "the template has the ten parts in order and five acceptance points" + ("" if t_ok else "  (%s)" % probs))
    bad += not t_ok
    code, err, _, _ = run(template.replace("<their name>", "Ana"))
    t_ok = code == 2 and "not valid" in err
    print(("PASS  " if t_ok else "FAIL  ") + "the unfilled template is refused (its header lines still hold <...>)" + ("" if t_ok else "  (exit %d: %s)" % (code, err.strip()[:200])))
    bad += not t_ok

    total = len(cases) + 3
    print("%d of %d cases pass" % (total - bad, total))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
