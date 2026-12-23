#!/usr/bin/env python3
"""
Check that a plan lists its assumptions: two sets, in this order.

Sheni Salami, 2 and 3 Nov 2026: "Bad assumptions are what kills builds and wastes money." A plan
needs strategic assumptions (statements of logic that choose the equations) and then process
assumptions (IF <situation> -> THEN <action> lines).

    python3 tools/plan_checks/check_assumptions.py plans/<plan>.md     # prints one PASS or WARN line
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from plan_text import find_section  # noqa: E402

IF_THEN = re.compile(r"\bif\b.+?(→|->|=>|\bthen\b)", re.I)


def check(text: str) -> str:
    strategic = find_section(text, r"strategic assumptions?")
    process = find_section(text, r"process assumptions?")
    if not strategic and not process:
        return (
            "WARN  check_assumptions  the plan has no assumptions. Add a 'Strategic assumptions' "
            "heading (what each answer is built from, where each part comes from, how the parts "
            "join, and why) and then a 'Process assumptions' heading (IF <situation> -> THEN <action> lines)"
        )
    if not strategic:
        return "WARN  check_assumptions  no 'Strategic assumptions' heading. It comes before the process assumptions"
    if not process:
        return "WARN  check_assumptions  no 'Process assumptions' heading with IF <situation> -> THEN <action> lines"
    if strategic[0] > process[0]:
        return "WARN  check_assumptions  put 'Strategic assumptions' before 'Process assumptions'"
    if not [ln for ln in strategic[2].splitlines() if len(ln.strip()) > 20]:
        return "WARN  check_assumptions  the 'Strategic assumptions' section is empty"
    n = len([ln for ln in process[2].splitlines() if IF_THEN.search(ln)])
    if n == 0:
        return "WARN  check_assumptions  'Process assumptions' has no IF <situation> -> THEN <action> line"
    return "PASS  check_assumptions  strategic first, then %d IF/THEN lines" % n


def main() -> None:
    plan_file = sys.argv[1] if len(sys.argv) > 1 else ""
    text = Path(plan_file).read_text(errors="ignore") if plan_file else ""
    print(check(text))


if __name__ == "__main__":
    main()
