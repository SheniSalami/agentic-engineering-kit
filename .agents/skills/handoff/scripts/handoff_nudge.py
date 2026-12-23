#!/usr/bin/env python3
"""End-of-turn hook: ask once for a handoff note when the note is old and the work moved on.

    handoff_nudge.py             the hook (reads the hook payload on stdin)
    handoff_nudge.py --where     print this window's note, its template and its line limit
    handoff_nudge.py --outside   the hook, installed for the whole computer: it acts only in the
                                 repos listed in config.json, and stands down where the project's
                                 own settings already start a handoff hook

It asks when ALL of these are true:
  - a person is at the window (a headless run is never asked);
  - the note (or, with no note yet, the window's start) is at least 45 minutes old;
  - this window changed something after that;
  - it did not already ask in the last 45 minutes.
It asks once per stop and can never loop. On any error it stays silent and the window stops as usual.

Which note, first match wins:
  1. $HANDOFF_NOTE
  2. a pointer in config.json for this folder
  3. an agent-team roster:  agent-team/teams/<$AGENT_TEAM>.json -> <home>/handoffs/<role>.md
                             (or the seat whose session_name is the window's title)
  4. a team folder:         .team/handoffs/<Name>.md (the name from $AGENT_ROLE, else the window's title)
  5. <notes home>/<repo>/<branch>-<first 8 of the session id>.md

The notes home is $HANDOFF_HOME or ~/.handoffs. It sits outside every repo, so a note is never
committed and survives when a worktree is removed. Optional <notes home>/config.json:
  {"repos": ["<main folder name>"], "notes": {"<folder>": "<note file>"}}

Standard library only, no network. Python 3.9.
"""

import glob
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime

MINUTES = int(os.environ.get("HANDOFF_STALE_MINUTES", "45"))
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def home():
    return os.path.expanduser(os.environ.get("HANDOFF_HOME") or "~/.handoffs")


def read_json(path):
    try:
        with open(path) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def git(cwd, *a):
    try:
        r = subprocess.run(["git", "-C", cwd] + list(a), capture_output=True, text=True, timeout=10)
        return r.stdout.rstrip("\n") if r.returncode == 0 else ""
    except Exception:
        return ""


def attended():
    """Is a person at this window? A headless run says no; no signal at all also counts as no."""
    entry = os.environ.get("CLAUDE_CODE_ENTRYPOINT", "")
    if entry.startswith("sdk"):
        return False
    flag = os.environ.get("CLAUDE_CODE_SESSION_ATTENDED")
    return flag == "1" if flag else bool(entry)


def repo_name(cwd):
    """The main checkout's folder name, also from inside a worktree."""
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return os.path.basename(os.path.dirname(common)) if common else ""


def window_title(session):
    root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    for p in glob.glob(os.path.join(root, "sessions", "*.json")):
        d = read_json(p)
        if session and d.get("sessionId") == session:
            return str(d.get("name") or "")
    return ""


def roster_seat(top, session):
    """(team home, role) from agent-team/teams: by $AGENT_TEAM and $AGENT_ROLE, else by the window's title."""
    teams = os.path.join(top, "agent-team", "teams")
    team, role = os.environ.get("AGENT_TEAM"), os.environ.get("AGENT_ROLE")
    if team and role:
        return read_json(os.path.join(teams, team + ".json")).get("home") or "", role
    title = window_title(session) if os.path.isdir(teams) else ""
    for p in sorted(glob.glob(os.path.join(teams, "*.json"))) if title else []:
        roster = read_json(p)
        for name, seat in (roster.get("roles") or {}).items():
            if isinstance(seat, dict) and seat.get("session_name") == title:
                return roster.get("home") or "", name
    return "", ""


def team_member(top, session):
    """The name of this window's note in .team/handoffs, or '' when the window is not in the team."""
    role = os.environ.get("AGENT_ROLE")
    if role:
        return role
    title = re.sub(r"^[^A-Za-z]+", "", window_title(session)).strip()
    if re.search(r"\(lead\)", title, re.I):
        try:
            with open(os.path.join(top, ".team", "TEAM.md")) as f:
                m = re.search(r"^- Lead:\s*([A-Z][A-Za-z]*)\b", f.read(), re.M)
            return m.group(1) if m else "Lead"
        except Exception:
            return "Lead"
    name = title.split(" (")[0].strip()
    ok = re.match(r"^[A-Za-z]+$", name) and os.path.exists(os.path.join(top, ".team", "handoffs", name + ".md"))
    return name if ok else ""


def find_note(cwd, session):
    """(note, template). Used by the hook and by the skill, so both always mean the same file."""
    top = git(cwd, "rev-parse", "--show-toplevel") or cwd
    own = os.path.join(SKILL, "templates", "handoff.md")
    fixed = os.environ.get("HANDOFF_NOTE")
    if fixed:
        return os.path.expanduser(fixed), own
    for folder, note in (read_json(os.path.join(home(), "config.json")).get("notes") or {}).items():
        base = os.path.realpath(os.path.expanduser(folder))
        if (os.path.realpath(cwd) + os.sep).startswith(base + os.sep):
            return os.path.expanduser(note), own
    folder, role = roster_seat(top, session)
    if folder:
        t = os.path.join(top, "agent-team", "templates", "handoff.md")
        note = os.path.join(os.path.expanduser(folder), "handoffs", role.lower() + ".md")
        return note, t if os.path.exists(t) else own
    if os.path.isdir(os.path.join(top, ".team", "handoffs")):
        name = team_member(top, session)
        if name:
            for skills in (".agents", ".claude"):
                t = os.path.join(top, skills, "skills", "agent-team", "templates", "handoff.md")
                if os.path.exists(t):
                    own = t
                    break
            return os.path.join(top, ".team", "handoffs", name + ".md"), own
    branch = re.sub(r"[^A-Za-z0-9._-]+", "-", git(cwd, "branch", "--show-current") or "no-branch")
    repo = repo_name(cwd) or os.path.basename(top)
    return os.path.join(home(), repo, "{}-{}.md".format(branch, (session or "window")[:8])), own


def line_limit(template):
    try:
        with open(template) as f:
            m = re.search(r"(\d+) lines at most", f.read())
        return int(m.group(1)) if m else 40
    except Exception:
        return 40


def stamp(entry):
    try:
        return datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0


def window_start(transcript):
    try:
        with open(transcript, errors="ignore") as f:
            for line in f:
                try:
                    t = stamp(json.loads(line))
                except Exception:
                    continue
                if t:
                    return t
    except Exception:
        pass
    return 0.0


def files_changed(cwd, since):
    """Did a file in this folder change after `since`? The file's own time decides, because a
    folder can hold old unsaved files for weeks."""
    ct = git(cwd, "log", "-1", "--format=%ct")
    if ct and float(ct) > since:
        return True
    top = git(cwd, "rev-parse", "--show-toplevel") or cwd
    parts = git(cwd, "status", "--porcelain", "-z", "--untracked-files=all").split("\0")
    for p in parts:
        path = os.path.join(top, p[3:]) if len(p) > 3 else ""
        try:
            if path and os.path.getmtime(path) > since:
                return True
        except OSError:
            continue
    return False


def window_changed(transcript, cwd, since, note):
    """Did THIS window change something after `since`? Several windows can share one folder."""
    ran_shell = False
    real_note = os.path.realpath(note)
    try:
        with open(transcript, errors="ignore") as f:
            for line in f:
                if '"tool_use"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                    blocks = entry["message"]["content"]
                except Exception:
                    continue
                if stamp(entry) <= since or not isinstance(blocks, list):
                    continue
                for b in blocks:
                    if not isinstance(b, dict) or b.get("type") != "tool_use":
                        continue
                    if b.get("name") in EDIT_TOOLS:
                        inp = b.get("input") or {}
                        path = inp.get("file_path") or inp.get("notebook_path") or ""
                        if os.path.realpath(path) != real_note:
                            return True
                    elif b.get("name") in ("Bash", "Agent", "Task"):
                        ran_shell = True
    except Exception:
        return False
    return ran_shell and files_changed(cwd, since)


def decide(payload, now=None):
    if payload.get("stop_hook_active") or not attended():
        return {}
    now = time.time() if now is None else now
    cwd = payload.get("cwd") or os.getcwd()
    session = payload.get("session_id") or ""
    transcript = payload.get("transcript_path") or ""
    note, template = find_note(cwd, session)
    since = os.path.getmtime(note) if os.path.exists(note) else window_start(transcript)
    if not since or now - since < MINUTES * 60:
        return {}
    asked = os.path.join(home(), ".asked", re.sub(r"[^A-Za-z0-9_-]", "_", session or "window"))
    if os.path.exists(asked) and now - os.path.getmtime(asked) < MINUTES * 60:
        return {}
    if not window_changed(transcript, cwd, since, note):
        return {}
    os.makedirs(os.path.dirname(asked), exist_ok=True)
    with open(asked, "w") as f:
        f.write(note + "\n")
    os.utime(asked, (now, now))
    return {
        "decision": "block",
        "reason": "Your handoff note is over {} minutes behind your work. Run the handoff skill now: update {} "
        "(template {}, {} lines at most), then stop. Do not start new work, and do not repeat your last answer: "
        "say in one line that the note is updated.".format(MINUTES, note, template, line_limit(template)),
    }


def stands_down(cwd):
    """For the whole-computer copy: True where it must not act."""
    if repo_name(cwd) not in (read_json(os.path.join(home(), "config.json")).get("repos") or []):
        return True
    top = git(cwd, "rev-parse", "--show-toplevel")
    text = ""
    for name in ("settings.json", "settings.local.json"):
        try:
            with open(os.path.join(top, ".claude", name)) as f:
                text += f.read()
        except Exception:
            continue
    if "handoff_nudge" in text:
        return True
    in_team = os.environ.get("AGENT_TEAM") and os.environ.get("AGENT_ROLE")
    return bool(in_team and "checkpoint_nudge" in text)  # the older team-only reminder


def main(argv):
    if "--where" in argv:
        note, template = find_note(os.getcwd(), os.environ.get("CLAUDE_CODE_SESSION_ID", ""))
        print("note:     {}{}".format(note, "" if os.path.exists(note) else "  (new)"))
        print("template: {}  ({} lines at most)".format(template, line_limit(template)))
        return 0
    try:
        payload = json.load(sys.stdin)
        if "--outside" in argv and stands_down(payload.get("cwd") or os.getcwd()):
            return 0
        out = decide(payload)
    except Exception:
        return 0
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
