#!/usr/bin/env python3
"""Tests for plan_window_guard.py.   python3 tools/hooks/test_plan_window_guard.py

Each case copies the guard (from PLAN_WINDOW_GUARD_DIR, default this folder) into a new temporary kit
folder, writes a made-up transcript in the shape Claude Code writes (one JSON object per line), and
feeds the guard a PreToolUse event on stdin, as Claude Code does. Reads and writes only inside its own
temporary folder. No network.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK_DIR = Path(os.environ.get("PLAN_WINDOW_GUARD_DIR") or Path(__file__).resolve().parent)
YES = "RUN THE PLAN: 2027-01-01-reading-list.html\nRun the plan. On each question, take the recommended answer unless my notes say otherwise."


def person(text, **extra):
    d = {"type": "user", "origin": {"kind": "human"}, "message": {"role": "user", "content": text}}
    d.update(extra)
    return d


def blocks(text):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}


def tool_result(text):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": text}]}}


def assistant(text):
    return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}


def peer(text):
    return {"type": "attachment", "attachment": {"type": "queued_command", "prompt": text}}


def run(lines, tool="Write", path="app/main.py", raw=None, env=None, break_logic=False, no_transcript=False):
    with tempfile.TemporaryDirectory() as d:
        root = Path(os.path.realpath(d))
        hooks = root / "tools" / "hooks"
        hooks.mkdir(parents=True)
        for f in ("plan_window_guard.py", "plan_window_guard_logic.py"):
            shutil.copy(HOOK_DIR / f, hooks / f)
        if break_logic:
            p = hooks / "plan_window_guard_logic.py"
            p.write_text(p.read_text() + "\ndef broken(:\n")
        transcript = root / "session.jsonl"
        if not no_transcript:
            transcript.write_text("".join(json.dumps(x) + "\n" for x in lines) + "not json at all\n")
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        path = path.replace("{root}", str(root)).replace("{handoffs}", str(root / "notes-home"))
        event = {"hook_event_name": "PreToolUse", "session_id": "s1", "transcript_path": str(transcript), "cwd": str(root),
                 "tool_name": tool, "tool_input": {key: path, "content": "x"}}
        e = dict(os.environ, HANDOFF_HOME=str(root / "notes-home"))
        e.pop("HANDOFF_NOTE", None)
        e.update({k: v.replace("{root}", str(root)) for k, v in (env or {}).items()})
        r = subprocess.run([sys.executable, str(hooks / "plan_window_guard.py")], input=raw if raw is not None else json.dumps(event),
                           capture_output=True, text=True, timeout=20, cwd=str(root), env=e)
        return r.returncode, r.stdout, r.stderr


APPROVED = [person("Write the plan."), assistant("Here is the plan page."), person(YES)]

CASES = [
    # (name, kwargs, want exit, text stderr must hold, stdout and stderr must be empty)
    ("a window with no yes may write anywhere", {"lines": [person("Write the plan.")]}, 0, "", True),
    ("after the yes, a code file write is refused", {"lines": APPROVED}, 2, "a plan was approved in this window", False),
    ("after the yes, an Edit is refused", {"lines": APPROVED, "tool": "Edit"}, 2, "Refused", False),
    ("after the yes, a MultiEdit is refused", {"lines": APPROVED, "tool": "MultiEdit"}, 2, "Refused", False),
    ("after the yes, a notebook edit is refused", {"lines": APPROVED, "tool": "NotebookEdit", "path": "notes/a.ipynb"}, 2, "Refused", False),
    ("after the yes, an absolute path outside is refused", {"lines": APPROVED, "path": "{root}/app/main.py"}, 2, "Refused", False),
    ("after the yes, a path that climbs out of plans/ is refused", {"lines": APPROVED, "path": "plans/../app/main.py"}, 2, "Refused", False),
    ("after the yes, the plan .md may be written", {"lines": APPROVED, "path": "plans/2027-01-01-reading-list.md"}, 0, "", True),
    ("after the yes, the plan .html may be written", {"lines": APPROVED, "path": "{root}/plans/2027-01-01-reading-list.html"}, 0, "", True),
    ("after the yes, the team handoff note may be written", {"lines": APPROVED, "path": ".team/handoffs/Lead.md"}, 0, "", True),
    ("after the yes, a note in the handoff home may be written", {"lines": APPROVED, "path": "{handoffs}/kit/main-1234abcd.md"}, 0, "", True),
    ("after the yes, the note named in HANDOFF_NOTE may be written", {"lines": APPROVED, "path": "{root}/my-note.md", "env": {"HANDOFF_NOTE": "{root}/my-note.md"}}, 0, "", True),
    ("the yes as a list of text blocks counts", {"lines": [blocks(YES)]}, 2, "Refused", False),
    ("the prefix inside a tool result does not count", {"lines": [person("Read the page."), tool_result(YES)]}, 0, "", True),
    ("the prefix in the agent's own words does not count", {"lines": [assistant(YES)]}, 0, "", True),
    ("the prefix in another session's message does not count", {"lines": [peer(YES)]}, 0, "", True),
    ("the prefix in a message not from a person does not count", {"lines": [person(YES, origin={"kind": "agent"})]}, 0, "", True),
    ("the prefix in a helper's transcript lines does not count", {"lines": [person(YES, isSidechain=True)]}, 0, "", True),
    ('"build in this window" after the yes lifts it', {"lines": APPROVED + [person("OK, build in this window.")]}, 0, "", True),
    ('"Build in this window" with a capital lifts it too', {"lines": APPROVED + [person("Build in this window, please.")]}, 0, "", True),
    ('"do not build in this window" does not lift it', {"lines": APPROVED + [person("Please do not build in this window.")]}, 2, "Refused", False),
    ("a yes whose notes hold the lift phrase still blocks", {"lines": [person(YES + "\n\nMY NOTES:\nbuild in this window")]}, 2, "Refused", False),
    ("the prefix in the middle of a sentence does not count", {"lines": [person("Earlier you wrote RUN THE PLAN: plans/x.html for me.")]}, 0, "", True),
    ("a yes pasted inside the paste tags counts", {"lines": [person('\n\n<pasted_content id="a1">\n' + YES + "\n</pasted_content>")]}, 2, "Refused", False),
    ("a new yes after the lift blocks again", {"lines": APPROVED + [person("Build in this window")] + [person(YES)]}, 2, "Refused", False),
    ("a Bash call passes untouched", {"lines": APPROVED, "tool": "Bash"}, 0, "", True),
    ("a missing transcript passes untouched", {"lines": APPROVED, "no_transcript": True}, 0, "", True),
    ("garbage on stdin is let through with one warning line", {"lines": APPROVED, "raw": "{not json"}, 0, "hook error, the write is let through", False),
    ("a syntax error in the logic is let through with one warning line", {"lines": APPROVED, "break_logic": True}, 0, "hook error, the write is let through", False),
]


def main():
    bad = 0
    for name, kw, want, text, silent in CASES:
        code, out, err = run(**kw)
        ok = code == want and text in err and (not silent or (out == "" and err == ""))
        if "one warning line" in name:
            ok = ok and len(err.strip().splitlines()) == 1
        bad += not ok
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  (exit %d; stdout %r; stderr %r)" % (code, out[:80], err.strip()[:200])))
    # the guard and the plan page use the same prefix
    sys.path.insert(0, str(HOOK_DIR))
    sys.path.insert(0, str(HOOK_DIR.parent))
    try:
        import plan_page
        import plan_window_guard_logic
        ok = plan_page.RUN_PREFIX == plan_window_guard_logic.APPROVED
    except ImportError as e:
        ok = False
        print("  (could not import: %s)" % e)
    bad += not ok
    print(("PASS  " if ok else "FAIL  ") + "the guard and the plan page use the same prefix")
    total = len(CASES) + 1
    print("%d of %d cases pass" % (total - bad, total))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
