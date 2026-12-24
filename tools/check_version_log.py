#!/usr/bin/env python3
"""Check that a change bumps VERSION and adds a line to the README version log.

    python3 tools/check_version_log.py --base <commit>

<commit> is the last commit before the change (in CI: the commit before the push).
The check passes when:
  1. VERSION holds a number like 0.1.2;
  2. that number is higher than the number in VERSION at <commit>;
  3. README.md has a "## Version log" part with a line that starts "- **v<number>**".
With no --base, or a base of all zeros (a new branch), or a base without a
VERSION file, only rules 1 and 3 apply. The exit code is 1 on a fail.
"""
import os
import re
import subprocess
import sys

NUM = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def parse(text):
    m = NUM.match(text.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def version_at(root, base):
    p = subprocess.run(["git", "show", "%s:VERSION" % base], cwd=root,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    return p.stdout if p.returncode == 0 else None


def log_lines(readme):
    lines, inside = [], False
    for line in readme.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Version log"
            continue
        if inside:
            lines.append(line)
    return lines


def check(root, base=None):
    """Return a list of problems. An empty list is a pass."""
    problems = []
    path = os.path.join(root, "VERSION")
    if not os.path.exists(path):
        return ["there is no VERSION file"]
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    new = parse(raw)
    if new is None:
        return ["VERSION must hold a number like 0.1.2, not %r" % raw.strip()]
    text = "%d.%d.%d" % new
    if base and set(base) != {"0"}:
        old_raw = version_at(root, base)
        old = parse(old_raw) if old_raw is not None else None
        if old is not None and new <= old:
            problems.append("VERSION is %s; it must be higher than %s (the number before this change)"
                            % (text, "%d.%d.%d" % old))
    readme = os.path.join(root, "README.md")
    body = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    lines = log_lines(body)
    if not lines and "## Version log" not in body:
        problems.append('README.md has no "## Version log" part')
    elif not any(line.startswith("- **v%s**" % text) for line in lines):
        problems.append('the README version log has no line that starts "- **v%s**"' % text)
    return problems


def main(argv):
    base = None
    if "--base" in argv:
        i = argv.index("--base")
        base = argv[i + 1] if i + 1 < len(argv) else None
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = check(root, base)
    for p in problems:
        print("FAIL: " + p)
    if not problems:
        print("PASS: VERSION is bumped and the README version log has its line")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
