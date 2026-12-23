#!/usr/bin/env python3
"""max_round_guard.py: check rules A and B. A maximum round starts only on a card that clients touch.

Two ways to run it, one contract (the plan, not the card):

  Plain script (any agent, a plain terminal):
      python3 tools/hooks/max_round_guard.py plans/<plan>.md
      Exit 0: the plan says "Touched by: clients", so a maximum round may start.
      Exit 2: refused; the reason is on stderr. Exit 1: the guard could not check; do not start the round.

  Claude Code hook (PreToolUse, matcher "Agent"): reads the hook event on stdin. A helper whose brief
  holds the line "Level: maximum" is refused unless the brief's line "Plan: <path>" names a plan that
  says "Touched by: clients". Every other helper and tool passes untouched, with no output.

A maximum-round grader brief starts with these two lines:
      Level: maximum
      Plan: plans/<plan>.md

This file is only the wrapper: the logic is in max_round_guard_logic.py. In hook mode any fault of the
logic (even a syntax error) lets the call through with ONE warning line: the hook never blocks on its
own fault. Reads only: no network, no write, no delete. Standard library only, Python 3.9.
What it leaves open: a maximum round started without those two lines, or in an agent with no hook
(Codex): there, the check rules tell the agent to run the plain script first.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]  # the kit folder: tools/hooks/ -> the folder that holds tools/


def main(argv) -> int:
    hook_mode = not argv
    if hook_mode and sys.stdin.isatty():  # a person typed it with no plan: say how to use it
        print("usage: max_round_guard.py <plan.md>   (exit 0 = a maximum round may start, 2 = refused)", file=sys.stderr)
        return 2
    try:
        sys.path.insert(0, str(HERE))
        import max_round_guard_logic as logic
        if hook_mode:
            return logic.run_hook(sys.stdin.read(), ROOT)
        return logic.run_plain(argv, ROOT)
    except SystemExit as e:  # a deliberate exit from the logic keeps its code
        return int(e.code or 0)
    except BaseException as e:  # noqa: BLE001 - the guard must never block on its own fault
        msg = ("max_round_guard: hook error, the call is let through (%s: %s)" if hook_mode
               else "max_round_guard: could not check, do not start the round (%s: %s)") % (type(e).__name__, e)
        print(msg.splitlines()[0], file=sys.stderr)
        return 0 if hook_mode else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
