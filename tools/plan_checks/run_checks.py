#!/usr/bin/env python3
"""run_checks.py: run every plan check in this folder on one plan, and say what to fix.

    python3 tools/plan_checks/run_checks.py plans/<plan>.md

Each check_*.py prints one line: "PASS  <check>  <what it saw>" or "WARN  <check>  <what to fix>".
Exit 0 when every check passes, exit 1 when any check warns, exit 2 on bad usage.
These checks only warn: the page builder (tools/plan_page.py) is the one that refuses a plan.
Standard library only, Python 3.9, no network.
"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or not Path(argv[0]).is_file():
        print("usage: run_checks.py <plan.md> (the file must exist)", file=sys.stderr)
        return 2
    text = Path(argv[0]).read_text(encoding="utf-8", errors="replace")
    lines = []
    for script in sorted(HERE.glob("check_*.py")):
        try:
            lines.append(importlib.import_module(script.stem).check(text))
        except Exception as e:  # noqa: BLE001 - one broken check must not hide the others
            lines.append("WARN  %s  the check itself failed (%s: %s)" % (script.stem, type(e).__name__, e))
    for line in lines:
        print(line)
    return 1 if any(ln.startswith("WARN") for ln in lines) else 0


if __name__ == "__main__":
    sys.exit(main())
