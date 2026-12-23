#!/usr/bin/env python3
"""Self-test for check_wave_report.py: the outside judge for the check itself.

Usage:
  python3 self_test.py [--example <old page.html>]

It runs the check on the template (it must PASS), then on one broken copy per rule
(each must FAIL with that rule's own code). With --example, it also runs the check on a
page in the old shape (rows that do not open), which must FAIL with the code "done-row".
Python 3.9, standard library, no network. Broken copies go in a new temp folder; nothing is deleted.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK = HERE / "check_wave_report.py"
TEMPLATE = HERE.parent / "template.html"

FIRST_ROW = ('<details><summary><span>The kit has its own new git history.</span>'
             '<span class="status">Done</span></summary>')
LONG = ("This sentence is far too long on purpose because it keeps adding one more plain word "
        "after another until it goes well past the limit for a description sentence.")


def cut_section(s: str, sid: str):
    m = re.search(r'<section id="%s".*?</section>\n?' % sid, s, flags=re.S)
    return m.group(0), s[:m.start()] + s[m.end():]


def swap_done_next(s: str) -> str:
    done, s2 = cut_section(s, "done")
    nxt, _ = cut_section(s2, "next")
    return s2.replace(nxt, nxt + done)


# (name, expected code, change). A change is (old, new) or a function.
CASES = [
    ("a section is missing", "section-missing", ('<section id="next"', '<section id="later"')),
    ("sections out of order", "section-order", swap_done_next),
    ("two sections share a background (light)", "background-shared",
     ("#next{background:var(--b3)", "#next{background:var(--b2)")),
    ("two sections share a background (dark only)", "background-shared",
     ("--b3:light-dark(#fbefb0,#2b2508)", "--b3:light-dark(#fbefb0,#0f1626)")),
    ("a section's text cannot be read", "contrast", ("--i4:#fff6f2", "--i4:#c04a35")),
    ("a section has no background rule", "background", ("#need{background:var(--b4);", "#need{")),
    ("a done row does not open", "done-row",
     (FIRST_ROW + "\n<div class=\"proof\"><p>Nothing came from the client app's history. "
      "Nothing is on GitHub yet.</p></div></details>",
      '<div class="row"><span>The kit has its own new git history.</span><span class="status">Done</span>'
      "<small>Nothing came from the client app's history.</small></div>")),
    ("a done row as a plain box with spans and no class", "done-row",
     (FIRST_ROW + "\n<div class=\"proof\"><p>Nothing came from the client app's history. "
      "Nothing is on GitHub yet.</p></div></details>",
      "<div><span>The kit has its own new git history.</span><span>Done</span></div>")),
    ("a done row as bare text in a box", "done-row",
     (FIRST_ROW + "\n<div class=\"proof\"><p>Nothing came from the client app's history. "
      "Nothing is on GitHub yet.</p></div></details>",
      "<div class=\"item\">The kit has its own new git history. Done</div>")),
    ("a loose paragraph in What is done", "done-row",
     ('</div>\n</div></section>\n\n<section id="next"',
      '</div>\n<p>A loose line that is not in a row.</p>\n</div></section>\n\n<section id="next"')),
    ("a done row line is too long", "done-row",
     ("The kit has its own new git history.",
      "The kit has its own new git history, which came from a clean start with nothing old in it.")),
    ("a done row has no status", "done-row", ('history.</span><span class="status">Done</span>', 'history.</span>')),
    ("a done row has a status that is not on the list", "done-row",
     ('history.</span><span class="status">Done</span>', 'history.</span><span class="status">Mostly</span>')),
    ("a done row opens to nothing", "done-row",
     ("<div class=\"proof\"><p>Nothing came from the client app's history. Nothing is on GitHub yet.</p></div>", "")),
    ("an action has no box", "need-box",
     ('<div class="ask"><h3>1. Sign in', '<div><h3>1. Sign in')),
    ("an action box has no paste block", "need-box",
     ('<pre class="paste">I have signed in', '<pre>I have signed in')),
    ("an action box has no 'what you should see'", "need-box",
     ('<p class="see">The sign-in page', '<p>The sign-in page')),
    ("action boxes are not numbered in order", "need-box", ("<h3>2. Claude app", "<h3>4. Claude app")),
    ("an ask in section 4 outside a box", "need-box",
     ("One reply with both screenshots is enough.</p>",
      "One reply with both screenshots is enough.</p>\n<p>Send me the logs too.</p>")),
    ("a description sentence is over 25 words", "sentence",
     ("They get tested before the kit goes public.</p>", "They get tested before the kit goes public. " + LONG + "</p>")),
    ("an instruction sentence is over 20 words", "sentence",
     ("Sign in with your Grok account.",
      "Sign in with your Grok account and then wait for the page to load and then check that it shows your name.")),
    ("a file path outside Receipts", "path",
     ("They get tested before the kit goes public.</p>",
      "They get tested before the kit goes public. The list is in plans/wave-2.md now.</p>")),
    ("an ID outside Receipts", "id",
     ("Nothing is on GitHub yet.</p>", "Nothing is on GitHub yet. The commit is 2a08e6e.</p>")),
    ("the title does not match the pattern", "title",
     ("<title>Agentic Engineering Kit - Wave 1: What went down</title>", "<title>Wave 1 report</title>")),
    ("the h1 is not the title", "title",
     ("<h1>Agentic Engineering Kit - Wave 1: What went down</h1>", "<h1>Agentic Engineering Kit - Wave 1</h1>")),
    ("a heading is a label, not a sentence", "heading",
     ("<h2>Every wave 1 job is done and proven by a test, except Grok, Pi and Hermes</h2>", "<h2>What is done</h2>")),
    ("the Receipts row is open", "receipts", ('<details class="receipts">', '<details class="receipts" open>')),
    ("the Receipts row is missing", "receipts", ('<details class="receipts">', '<details class="notes">')),
    ("text after the Receipts row", "receipts", ("</ul></details>", "</ul></details>\n<p>Thanks for reading.</p>")),
    ("Receipts does not name the decisions file", "receipts",
     ("<li>Decisions: <code>&lt;sources folder&gt;/wave1-decisions.md</code></li>", "")),
    ("a sign-in asked for outside section 4", "ask-outside",
     ("They get tested before the kit goes public.</p>",
      "They get tested before the kit goes public. Click the sign-in link now.</p>")),
    ("the page loads an outside file", "external",
     ("<style>", '<link rel="stylesheet" href="https://example.com/font.css">\n<style>')),
]


def run(path: Path, extra=()):
    p = subprocess.run([sys.executable, str(CHECK), str(path)] + list(extra),
                       capture_output=True, text=True)
    codes = set(re.findall(r"^FAIL \[([a-z-]+)\]", p.stdout, flags=re.M))
    return p.returncode, codes, p.stdout


def main(argv) -> int:
    example = None
    if "--example" in argv:
        example = Path(argv[argv.index("--example") + 1])
    base = TEMPLATE.read_text(encoding="utf-8")
    out = Path(tempfile.mkdtemp(prefix="wave-report-selftest-"))
    bad = 0

    rc, codes, text = run(TEMPLATE, ["--plan", "Agentic Engineering Kit", "--wave", "1"])
    ok = rc == 0 and text.strip().endswith("PASS")
    print(("ok   " if ok else "BAD  ") + "template passes")
    if not ok:
        print(text)
        bad += 1

    rc, codes, text = run(TEMPLATE, ["--plan", "Agentic Engineering Kit", "--wave", "2"])
    ok = rc == 1 and "title" in codes
    print(("ok   " if ok else "BAD  ") + "template fails when the wave number is wrong  [title]")
    bad += 0 if ok else 1

    for i, (name, code, change) in enumerate(CASES, 1):
        if callable(change):
            s = change(base)
        else:
            old, new = change
            if old not in base:
                print(f"BAD  {name}: the self-test could not find the text to change")
                bad += 1
                continue
            s = base.replace(old, new, 1)
        if s == base:
            print(f"BAD  {name}: the broken copy is the same as the template")
            bad += 1
            continue
        f = out / f"broken-{i:02d}.html"
        f.write_text(s, encoding="utf-8")
        rc, codes, text = run(f)
        ok = rc == 1 and code in codes
        print(("ok   " if ok else "BAD  ") + f"{name}  [{code}]" + ("" if ok else f"  got {sorted(codes)}"))
        bad += 0 if ok else 1

    if example is not None:
        rc, codes, text = run(example)
        ok = rc == 1 and "done-row" in codes
        print(("ok   " if ok else "BAD  ") + "the old-shape example fails on its done rows  [done-row]")
        bad += 0 if ok else 1

    print(f"broken copies are in {out}")
    total = len(CASES) + 2 + (1 if example is not None else 0)
    if bad:
        print(f"SELF-TEST FAIL: {bad} of {total} cases")
        return 1
    print(f"SELF-TEST PASS: {total} of {total} cases")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
