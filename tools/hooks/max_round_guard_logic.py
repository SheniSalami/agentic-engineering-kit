"""The logic of max_round_guard.py (check rules A and B). Reads only; no network."""
import json
import re
import sys
from pathlib import Path

LEVEL_MAX = re.compile(r"^[ \t]*Level:[ \t]*maximum[ \t]*$", re.M | re.I)
PLAN_LINE = re.compile(r"^[ \t]*Plan:[ \t]*(.+?)[ \t]*$", re.M)
TOUCHED = re.compile(r"^Touched by:[ \t]*(.+?)[ \t]*$", re.M)
SUBAGENT_TOOLS = ("Agent", "Task")  # the Claude Code helper tool; "Task" is its older name


def refusal(why: str) -> str:
    return ("Refused by check rules A and B: a maximum round starts only on code that clients touch. "
            + why + " A team-only tool gets the minimum level: no fresh checkers, no free hunt, no rounds. "
            "If the card is client code, its plan must say \"Touched by: clients\"; if it is mixed, split it first (rule C).")


def plan_problem(plan_arg: str, root: Path):
    """None when the plan allows a maximum round, else the reason it does not."""
    p = Path(plan_arg.strip().strip("`\"'"))
    if not p.is_absolute():
        p = root / p
    if not p.is_file():
        return "The plan %s was not found." % plan_arg
    text = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    lines = TOUCHED.findall(text)
    if not lines:
        return "The plan %s has no \"Touched by\" line (rule A: no line, no maximum check)." % plan_arg
    if len(lines) > 1:
        return "The plan %s has %d \"Touched by\" lines; it needs exactly one." % (plan_arg, len(lines))
    if lines[0].strip().lower() != "clients":
        return "The plan %s says \"Touched by: %s\"." % (plan_arg, lines[0].strip())
    return None


def run_plain(argv, root: Path) -> int:
    if len(argv) != 1:
        print("usage: max_round_guard.py <plan.md>   (exit 0 = a maximum round may start, 2 = refused)", file=sys.stderr)
        return 2
    why = plan_problem(argv[0], root)
    if why:
        print(refusal(why), file=sys.stderr)
        return 2
    print("max_round_guard: %s says \"Touched by: clients\"; a maximum round may start." % argv[0])
    return 0


def run_hook(stdin: str, root: Path) -> int:
    data = json.loads(stdin or "{}")
    if data.get("tool_name") not in SUBAGENT_TOOLS:
        return 0
    brief = (data.get("tool_input") or {}).get("prompt") or ""
    if not LEVEL_MAX.search(brief):
        return 0
    plans = PLAN_LINE.findall(brief)
    if len(plans) != 1:
        print(refusal("The helper's brief says \"Level: maximum\" but has %d \"Plan: <path>\" lines; it needs exactly one."
                      % len(plans)), file=sys.stderr)
        return 2
    why = plan_problem(plans[0], root)
    if why:
        print(refusal(why), file=sys.stderr)
        return 2
    return 0
