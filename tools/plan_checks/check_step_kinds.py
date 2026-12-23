#!/usr/bin/env python3
"""
Check that a plan for a stepped workflow says what kind each step is.

Sheni Salami, 9 Dec 2026: "when we are building something that will essentially become a stepped
workflow, I need to know what steps in the workflow are code steps (which should all be
covered in what the .py scripts will end up as from within the skill), what steps are LLM
steps and what steps (if they are) are HITL steps (this'll be uncommon)."

The plan needs one flow table with a 'Step' column, a 'Kind' column and a 'Where' column:
  Code  the Where cell names the file (a .py script or other code file) or the route that does the step
  LLM   the Where cell names the model and where the call runs
  HITL  the Where cell says who acts and what waits for them
Each row has exactly one kind. A plan that is not a stepped workflow says so in one line:
'Not a stepped workflow: <reason>'.

    python3 tools/plan_checks/check_step_kinds.py plans/<plan>.md      # prints one PASS or WARN line
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent))
from plan_text import tables  # noqa: E402

KINDS = ("code", "llm", "hitl")
WORKFLOW_WORDS = re.compile(
    r"\b(workflow|pipeline|skill|handler|cron|routine|loop|automation|scenario|webhook|stepped)\b", re.I
)
OPT_OUT = re.compile(r"not a stepped workflow\s*:\s*\S+", re.I)
MODEL = re.compile(
    r"\b(claude|fable|mythos|opus|sonnet|haiku|gpt[\w.-]*|o\d|deepseek|gemini|jev|llama|mistral|whisper|openrouter)\b",
    re.I,
)
# A Code step names the code that does it: a file (a .py script, or any other code file such as a
# .ts route) or a route path. The kit is for apps in any language, not only Python.
CODE_PLACE = re.compile(r"`[^`]+`|[\w.-]+/[\w./-]+|\b[\w-]{2,}\.[a-z]{1,4}\b")


def _col(row: Dict[str, str], *names: str) -> Optional[str]:
    for key, value in row.items():
        if any(key.startswith(n) for n in names):
            return value
    return None


def flow_table(text: str) -> Optional[List[Dict[str, str]]]:
    for rows in tables(text):
        if rows and _col(rows[0], "kind") is not None and _col(rows[0], "step") is not None:
            return rows
    return None


def check(text: str) -> str:
    rows = flow_table(text)
    if rows is None:
        if OPT_OUT.search(text):
            return "PASS  check_step_kinds  the plan says it is not a stepped workflow (skipped)"
        if not WORKFLOW_WORDS.search(text):
            return "PASS  check_step_kinds  no workflow in this plan (skipped)"
        return (
            "WARN  check_step_kinds  the plan builds a workflow but has no flow table. Add one table with "
            "the columns Step | Kind | Where, one row for each step, Kind = Code, LLM or HITL. "
            "If it is not a stepped workflow, write the line 'Not a stepped workflow: <reason>'"
        )
    if _col(rows[0], "where") is None:
        return "WARN  check_step_kinds  the flow table has no 'Where' column (the code file, the model, or who acts)"
    problems = []
    counts = {k: 0 for k in KINDS}
    for n, row in enumerate(rows, start=1):
        kind = re.sub(r"[*`_]", "", _col(row, "kind") or "").strip().lower()
        where = (_col(row, "where") or "").strip()
        if kind not in KINDS:
            problems.append(
                "row %d: Kind must be exactly one of Code, LLM or HITL (it says '%s')" % (n, kind or "blank")
            )
            continue
        counts[kind] += 1
        if kind == "code" and not CODE_PLACE.search(where):
            problems.append("row %d: a Code step names the file (a .py script or other code file) or the route that does it" % n)
        elif kind == "llm" and not MODEL.search(where):
            problems.append("row %d: an LLM step names the model and where the call runs" % n)
        elif kind == "hitl" and len(where) < 8:
            problems.append("row %d: a HITL step says who acts and what waits for them" % n)
    if problems:
        return "WARN  check_step_kinds  " + "; ".join(problems[:6])
    return "PASS  check_step_kinds  %d Code, %d LLM, %d HITL steps" % (counts["code"], counts["llm"], counts["hitl"])


def main() -> None:
    plan_file = sys.argv[1] if len(sys.argv) > 1 else ""
    text = Path(plan_file).read_text(errors="ignore") if plan_file else ""
    print(check(text))


if __name__ == "__main__":
    main()
