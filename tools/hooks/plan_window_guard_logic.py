"""The logic of plan_window_guard.py. Reads only; no network."""
import json
import os
import re
import sys
from pathlib import Path

APPROVED = "RUN THE PLAN:"   # the plan page's "Run the plan" button (tools/plan_page.py, RUN_PREFIX)
LIFTED = "build in this window"
APPROVED_LINE = re.compile(r"^[ \t>]*" + re.escape(APPROVED), re.M)  # the prefix at the start of a line
LIFTED_LINE = re.compile(r"^[ \t]*(ok(ay)?[ ,.]+)?" + re.escape(LIFTED) + r"[ \t.!,]*(please[ \t.!]*)?$", re.M | re.I)  # the phrase as a whole line
WRITE_TOOLS = {"Edit": "file_path", "Write": "file_path", "MultiEdit": "file_path", "NotebookEdit": "notebook_path"}


def person_texts(transcript: Path):
    """The text of each message the person typed or pasted in this window, oldest first."""
    out = []
    with transcript.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not isinstance(d, dict) or d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
                continue
            origin = d.get("origin")
            if isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
                continue
            content = (d.get("message") or {}).get("content")
            if isinstance(content, str):
                out.append(content)
            elif isinstance(content, list):  # a list of blocks: tool results are not the person's words
                if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                    continue
                out.append("\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"))
    return out


def plan_window(transcript: Path) -> bool:
    if not transcript.is_file():  # a new window has no transcript yet, so no yes either
        return False
    if APPROVED not in transcript.read_text(encoding="utf-8", errors="replace"):  # the quick, common case
        return False
    state = False
    for text in person_texts(transcript):
        if APPROVED_LINE.search(text):  # a yes first: notes inside a yes never lift it
            state = True
        elif LIFTED_LINE.search(text):
            state = False
    return state


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
        return True
    except ValueError:
        return False


def allowed(path: Path, root: Path) -> bool:
    places = [root / "plans", root / ".team" / "handoffs",
              Path(os.environ.get("HANDOFF_HOME") or (Path.home() / ".handoffs")).expanduser()]
    if any(_inside(path, Path(os.path.realpath(p))) for p in places):
        return True
    note = os.environ.get("HANDOFF_NOTE")
    return bool(note) and path == Path(os.path.realpath(os.path.expanduser(note)))


def run(stdin: str, root: Path) -> int:
    data = json.loads(stdin or "{}")
    key = WRITE_TOOLS.get(data.get("tool_name"))
    if not key:
        return 0
    transcript = data.get("transcript_path")
    if not transcript or not plan_window(Path(transcript)):
        return 0
    raw = (data.get("tool_input") or {}).get(key) or ""
    p = Path(os.path.expanduser(raw))
    if not p.is_absolute():
        p = Path(data.get("cwd") or root) / p
    path = Path(os.path.realpath(p))
    if allowed(path, Path(os.path.realpath(root))):
        return 0
    print("Refused: a plan was approved in this window (a message here holds \"%s\"), so this window does not build. "
          "Write the answers into the plan in plans/, write the handoff note, and ask the person to open a fresh "
          "window; the build happens there. Writes allowed here: plans/ and the handoff note. "
          "If the person really wants the build in this window, they say \"%s\"." % (APPROVED, LIFTED), file=sys.stderr)
    return 2
