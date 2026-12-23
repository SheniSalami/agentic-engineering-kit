#!/usr/bin/env python3
"""plan_window_guard.py: no build in the window where a plan was approved.

The rule: a yes on a plan ends that window's work. The window writes the answers into the plan, writes
its handoff note, and asks for a fresh window. The build happens in the fresh window, which starts
clean and reads only the plan and the note.

How it sees the yes: the plan page's "Run the plan" button copies a message that starts with the fixed
prefix "RUN THE PLAN:". Claude Code gives every hook the path of this window's transcript
(transcript_path). The guard reads it. If a message the person typed or pasted in this window has a
line that starts with "RUN THE PLAN:", and no later message of theirs has the line "build in this
window" on its own, the window is a plan window. Messages from tools, from the agent and from other
sessions do not count. A /clear starts a new transcript, so the fresh window starts with no yes.
The paste-in message for the fresh window and every builder brief never start a line with the prefix.

What it refuses in a plan window (Claude Code hook, PreToolUse, matcher "Edit|Write|MultiEdit|NotebookEdit"):
any file write outside these places:
  - plans/ in this project (the answers go into the plan .md, and its .html is made again);
  - the handoff note: .team/handoffs/ in this project, the folder in $HANDOFF_HOME (else ~/.handoffs/),
    and the file in $HANDOFF_NOTE.
Exit 0: let it run (no output). Exit 2: refused, the reason on stderr.

This file is only the wrapper: the logic is in plan_window_guard_logic.py. Any fault of the logic (even
a syntax error, or a transcript it cannot read) lets the write through with ONE warning line: the hook
never blocks on its own fault. Reads only: no network, no write, no delete. Python 3.9, standard library.

What it leaves open (by design: it takes the easy path away, it is not a wall):
  - writes made through Bash (for example "cat > file") are not seen;
  - Codex and other agents have no such hook; there the write-plan skill's rule is the only guard;
  - Claude Code writes the transcript a little after each message, so a write in the very same turn
    as the yes may pass before the yes is on disk;
  - a person who types "run the plan" in their own words, without the button's prefix, is not seen;
  - a message the person types while the agent is busy may be stored as a queued message, not as
    their own message, and is then not seen (not tested);
  - Claude Code's docs do not describe the transcript's lines; if their shape changes, the guard goes
    quiet without a warning;
  - the project folder is taken from the guard's own place (tools/hooks/ inside the kit).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]  # the kit folder: tools/hooks/ -> the folder that holds tools/


def main() -> int:
    try:
        sys.path.insert(0, str(HERE))
        import plan_window_guard_logic as logic
        return logic.run(sys.stdin.read(), ROOT)
    except SystemExit as e:  # a deliberate exit from the logic keeps its code
        return int(e.code or 0)
    except BaseException as e:  # noqa: BLE001 - the hook must never block on its own fault
        print(("plan_window_guard: hook error, the write is let through (%s: %s)" % (type(e).__name__, e)).splitlines()[0],
              file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
