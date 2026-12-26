#!/usr/bin/env python3
"""delete_guard.py: no agent deletes a file, except inside its own temp copies.

The rule (the person, 26 Dec 2026): a global block on deletes, with one allowlist so that a grader can
delete the temp copies it made. A delete is a write that can hit the wrong path, and it cannot be undone.

The allowlist: a delete is allowed only when every target lies in (or is) a folder whose name starts
with "kit-copy-" inside the system temp folder (/tmp, $TMPDIR, /var/tmp). Make each copy with
    mktemp -d -t kit-copy-XXXXXX        or Python: tempfile.mkdtemp(prefix="kit-copy-")
Paths are resolved first, so "..", "~" and links that lead out of the copy are refused.

What it refuses (Claude Code hook, PreToolUse, matcher "Bash"), for every agent in the project:
  - rm, rmdir, unlink, shred, srm, trash (also behind sudo, env, command, nohup, time, xargs);
  - find with -delete, or with -exec rm;
  - git rm and git clean;
  - delete calls inside a script on the command line (shutil.rmtree, os.remove, fs.rm, rimraf, ...);
  - a delete whose target it cannot see: a variable, a $(...) or `...` substitution, xargs.
Exit 0: let it run (no output). Exit 2: refused; the reason and the allowlist are on stderr.

This file is only the wrapper: the logic is in delete_guard_logic.py. If the logic fails (even a syntax
error), the command is refused only when its text holds a delete word; any other command goes through
with one warning line. Reads only: no network, no write, no delete. Python 3.9, standard library.

What it leaves open (it takes the easy path away; a locked box would be the wall):
  - a script file that deletes (python3 clean.py) is not read;
  - the Write and Edit tools can still empty a file; the key guard and the plan-window guard see those;
  - Codex and other agents have no such hook; there the verification skill's brief rule is the guard;
  - the person deletes by hand in their own terminal: the hook sees only agents.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DELETE_WORD = re.compile(r"\b(rm|rmdir|unlink|shred|srm|trash|rmtree|remove|rimraf)\b|-delete\b|git\s+(clean|rm)\b")


def main() -> int:
    text = sys.stdin.read()
    try:
        sys.path.insert(0, str(HERE))
        import delete_guard_logic as logic
        return logic.run(text)
    except SystemExit as e:
        return int(e.code or 0)
    except BaseException as e:  # noqa: BLE001 - a fault in the logic refuses only commands that may delete
        line = ("delete_guard: hook error (%s: %s)" % (type(e).__name__, e)).splitlines()[0]
        if DELETE_WORD.search(text):
            print(line + "; this command may delete, so it is refused", file=sys.stderr)
            return 2
        print(line + "; the command is let through", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
