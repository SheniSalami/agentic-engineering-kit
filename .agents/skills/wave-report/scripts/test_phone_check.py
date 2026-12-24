#!/usr/bin/env python3
"""Tests for phone_check.py. They run the check in headless Chrome on small pages.

    python3 .agents/skills/wave-report/scripts/test_phone_check.py

With no Chrome on this computer, the tests are skipped (exit 0, one skip line).
In CI (CI=true) a missing Chrome is a fail.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import phone_check  # noqa: E402

HEAD = ("<!doctype html><html><head><meta name='viewport' content='width=device-width'>"
        "<style>body{margin:0;padding:0 16px;font:16px sans-serif}"
        ".tablewrap{overflow-x:auto;max-width:100%}td{white-space:nowrap;padding:4px}</style>"
        "</head><body><h1>Plan</h1><p>Short text.</p>")
TABLE = "<table><tr>" + "".join("<td>a wide cell number %d</td>" % i for i in range(12)) + "</tr></table>"
CASES = [
    ("a wide table inside a scroll box passes", HEAD + "<div class='tablewrap'>" + TABLE + "</div></body></html>", 0),
    ("the same table without the box fails", HEAD + TABLE + "</body></html>", 1),
    ("a wide element outside the box still fails",
     HEAD + "<div class='tablewrap'>" + TABLE + "</div><div style='width:900px'>wide</div></body></html>", 1),
]


def main():
    if not phone_check.find_chrome(None):
        if os.environ.get("CI") == "true":  # GitHub sets CI=true: there a missing Chrome is a fail, not a skip
            print("FAIL  phone check tests: Chrome not found in CI")
            return 1
        print("skip  phone check tests: Chrome not found")
        return 0
    print("Chrome: %s" % phone_check.find_chrome(None))
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, (name, html, want) in enumerate(CASES):
            page = Path(tmp, "case%d.html" % i)
            page.write_text(html, encoding="utf-8")
            p = subprocess.run([sys.executable, str(HERE / "phone_check.py"), str(page)],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
            got = 0 if p.returncode == 0 else 1
            ok = got == want
            bad += 0 if ok else 1
            print("%s  %s" % ("PASS" if ok else "FAIL", name))
            if not ok:
                print("\n".join("      " + line for line in p.stdout.splitlines() if "screenshot" not in line))
    print("%d of %d cases pass" % (len(CASES) - bad, len(CASES)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
