#!/usr/bin/env python3
"""Tests for max_round_guard.py (check rules A and B).   python3 tools/hooks/test_max_round_guard.py

Each case copies the guard (from MAX_ROUND_GUARD_DIR, default this folder) into a new temporary kit
folder with made-up plans, then runs it as a plain script, or feeds it a Claude Code PreToolUse event on
stdin as Claude Code does. Reads and writes only inside its own temporary folder. No network.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK_DIR = Path(os.environ.get("MAX_ROUND_GUARD_DIR") or Path(__file__).resolve().parent)
PLANS = {
    "client.md": "# Plan: client card\n\nBoard card: none\nTouched by: clients\n",
    "team.md": "# Plan: team card\n\nBoard card: none\nTouched by: team only\n",
    "noline.md": "# Plan: old card\n\nBoard card: none\n",
    "twolines.md": "# Plan: two lines\n\nTouched by: clients\nTouched by: team only\n",
    "crlf.md": "# Plan: Windows file\r\n\r\nTouched by: clients\r\n",
}


def run(args=None, event=None, raw=None, break_logic=False, absolute=False):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        hooks = root / "tools" / "hooks"
        hooks.mkdir(parents=True)
        for f in ("max_round_guard.py", "max_round_guard_logic.py"):
            shutil.copy(HOOK_DIR / f, hooks / f)
        if break_logic:  # a syntax error in the logic file
            p = hooks / "max_round_guard_logic.py"
            p.write_text(p.read_text() + "\ndef broken(:\n")
        (root / "plans").mkdir()
        for name, text in PLANS.items():
            (root / "plans" / name).write_bytes(text.encode("utf-8"))
        if absolute and event:
            event = json.loads(json.dumps(event).replace("Plan: plans/", "Plan: " + str(root / "plans") + "/"))
        stdin = raw if raw is not None else (json.dumps(event) if event is not None else "")
        r = subprocess.run([sys.executable, str(hooks / "max_round_guard.py")] + list(args or []), input=stdin,
                           capture_output=True, text=True, timeout=20, cwd=d)
        return r.returncode, r.stdout, r.stderr


def agent(brief, tool="Agent"):
    return {"hook_event_name": "PreToolUse", "tool_name": tool, "session_id": "s1", "cwd": "/",
            "tool_input": {"description": "grader", "prompt": brief, "subagent_type": "general-purpose"}}


MAX = "Level: maximum\nPlan: plans/{plan}\n\nCheck the card.\n"

CASES = [
    # (name, kwargs for run, want exit, text that stdout+stderr must hold, stdout and stderr must be empty)
    ("plain: a clients plan may start a round", {"args": ["plans/client.md"]}, 0, "may start", False),
    ("plain: a team-only plan is refused", {"args": ["plans/team.md"]}, 2, 'says "Touched by: team only"', False),
    ("plain: a plan with no line is refused", {"args": ["plans/noline.md"]}, 2, 'no "Touched by" line', False),
    ("plain: a plan with two lines is refused", {"args": ["plans/twolines.md"]}, 2, "exactly one", False),
    ("plain: a missing plan is refused", {"args": ["plans/nothere.md"]}, 2, "not found", False),
    ("plain: a Windows-ending clients plan may start", {"args": ["plans/crlf.md"]}, 0, "may start", False),
    ("no arguments and an empty stdin (hook mode) passes untouched", {"args": []}, 0, "", True),
    ("plain: two plans given is refused (usage)", {"args": ["plans/client.md", "plans/team.md"]}, 2, "usage", False),
    ("plain: a broken guard says it could not check (exit 1)", {"args": ["plans/client.md"], "break_logic": True}, 1, "could not check", False),
    ("hook: a maximum brief on a clients plan passes", {"event": agent(MAX.format(plan="client.md"))}, 0, "", True),
    ("hook: a maximum brief on a team-only plan is refused", {"event": agent(MAX.format(plan="team.md"))}, 2, 'says "Touched by: team only"', False),
    ("hook: the old tool name Task is refused the same way", {"event": agent(MAX.format(plan="team.md"), tool="Task")}, 2, "rules A and B", False),
    ("hook: a maximum brief on a plan with no line is refused", {"event": agent(MAX.format(plan="noline.md"))}, 2, 'no "Touched by" line', False),
    ("hook: a maximum brief with no Plan line is refused", {"event": agent("Level: maximum\nCheck the card.\n")}, 2, '0 "Plan: <path>" lines', False),
    ("hook: a maximum brief naming a missing plan is refused", {"event": agent(MAX.format(plan="nothere.md"))}, 2, "not found", False),
    ("hook: a plan path in backticks is read", {"event": agent("Level: maximum\nPlan: `plans/team.md`\n")}, 2, "team only", False),
    ("hook: an absolute plan path is read", {"event": agent(MAX.format(plan="team.md")), "absolute": True}, 2, "team only", False),
    ("hook: a lower-case level line is read", {"event": agent("level: Maximum\nPlan: plans/team.md\n")}, 2, "team only", False),
    ("hook: a minimum brief passes untouched", {"event": agent("Level: minimum\nPlan: plans/team.md\n")}, 0, "", True),
    ("hook: the words inside a sentence do not count", {"event": agent("Do not use Level: maximum here.\nPlan: plans/team.md\n")}, 0, "", True),
    ("hook: a Bash command passes untouched", {"event": {"tool_name": "Bash", "tool_input": {"command": "Level: maximum"}}}, 0, "", True),
    ("hook: garbage on stdin is let through with one warning line", {"raw": "{not json"}, 0, "hook error, the call is let through", False),
    ("hook: a syntax error in the logic is let through with one warning line", {"event": agent(MAX.format(plan="team.md")), "break_logic": True}, 0, "hook error, the call is let through", False),
]


def main():
    bad = 0
    for name, kw, want, text, silent in CASES:
        code, out, err = run(**kw)
        ok = code == want and text in (out + err) and (not silent or (out == "" and err == ""))
        if "one warning line" in name:
            ok = ok and len(err.strip().splitlines()) == 1
        bad += not ok
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  (exit %d; stdout %r; stderr %r)" % (code, out[:80], err.strip()[:200])))
    print("%d of %d cases pass" % (len(CASES) - bad, len(CASES)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
