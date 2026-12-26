#!/usr/bin/env python3
"""Tests for delete_guard.py: every delete is refused, except inside a kit-copy-* temp folder.

    python3 tools/hooks/test_delete_guard.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOOK = HERE / "delete_guard.py"


def hook(command, cwd, tool="Bash", hook_path=HOOK):
    data = json.dumps({"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd})
    p = subprocess.run([sys.executable, str(hook_path)], input=data, capture_output=True, text=True)
    return p.returncode, p.stderr


def main():
    copy = tempfile.mkdtemp(prefix="kit-copy-")          # allowed: a grader's own copy
    other = tempfile.mkdtemp(prefix="other-")            # refused: a temp folder without the prefix
    project = tempfile.mkdtemp(prefix="kit-copy-proj-")  # a stand-in project, linked from inside the copy
    Path(copy, "f.txt").write_text("x")
    Path(other, "keep.txt").write_text("x")
    os.symlink(other, os.path.join(copy, "link"))
    home = os.path.expanduser("~")
    # (name, command, cwd, want exit)
    cases = [
        ("rm in a kit-copy folder is allowed", "rm %s/f.txt" % copy, home, 0),
        ("rm -rf of the kit-copy folder itself is allowed", "rm -rf %s" % copy, home, 0),
        ("a glob inside a kit-copy folder is allowed", "rm -rf %s/*" % copy, home, 0),
        ("a relative path after cd into the copy is allowed", "cd %s && rm f.txt" % copy, home, 0),
        ("find -delete inside the copy is allowed", "find %s -name '*.pyc' -delete" % copy, home, 0),
        ("rm outside a kit-copy folder is refused", "rm %s/keep.txt" % other, home, 2),
        ("rm in the home folder is refused", "rm notes.txt", home, 2),
        ("rm -rf / is refused", "rm -rf /", home, 2),
        ("a .. path out of the copy is refused", "rm -rf %s/../%s" % (copy, os.path.basename(other)), home, 2),
        ("a link that leads out of the copy is refused", "rm -rf %s/link/" % copy, home, 2),
        ("a folder named kit-copy- outside temp is refused", "rm -rf %s" % os.path.join(home, "kit-copy-x"), home, 2),
        ("a variable target is refused", "rm -rf $DIR", home, 2),
        ("a $(...) target is refused", "rm -rf $(pwd)/x", home, 2),
        ("rm behind xargs is refused", "ls | xargs rm", home, 2),
        ("sudo rm is refused", "sudo -n rm -f /etc/hosts", home, 2),
        ("/bin/rm with a full path is refused", "/bin/rm x", home, 2),
        ("env rm is refused", "env FOO=1 rm x", home, 2),
        ("rm after a safe command is refused", "ls && rm x", home, 2),
        ("rmdir is refused", "rmdir build", home, 2),
        ("unlink is refused", "unlink x", home, 2),
        ("find -exec rm is refused", "find . -name x -exec rm {} +", home, 2),
        ("git rm is refused", "git rm old.txt", home, 2),
        ("git clean is refused", "git clean -fdx", home, 2),
        ("python shutil.rmtree is refused", "python3 -c 'import shutil; shutil.rmtree(\"build\")'", home, 2),
        ("node fs.rmSync is refused", "node -e \"require('fs').rmSync('x')\"", home, 2),
        ("rm with no target is refused", "rm -rf", home, 2),
        ("an unreadable command with rm is refused", "rm 'x", home, 2),
        ("ls is allowed", "ls -la", home, 0),
        ("a commit message that says rm is allowed", "git commit -m 'rm the old file'", home, 0),
        ("grep for os.remove is allowed", "grep -rn 'os.remove' .", home, 0),
        ("git status is allowed", "git status", home, 0),
        ("echo rm is allowed", "echo rm x", home, 0),
        ("a non-Bash tool is let through", "rm x", home, 0),
    ]
    bad = 0
    for name, command, cwd, want in cases:
        code, err = hook(command, cwd, tool="Write" if name.startswith("a non-Bash") else "Bash")
        ok = code == want and (want == 0 or "kit-copy-" in err)
        bad += not ok
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  (exit %d: %s)" % (code, err.strip()[:200])))
    # the hook never deletes anything itself
    ok = Path(copy, "f.txt").exists() and Path(other, "keep.txt").exists()
    bad += not ok
    print(("PASS  " if ok else "FAIL  ") + "the guard deletes nothing itself (both files still there)")
    # a fault in the logic: deletes refused, other commands let through
    broken = Path(tempfile.mkdtemp(prefix="kit-copy-broken-"))
    shutil.copy(HOOK, broken / "delete_guard.py")
    (broken / "delete_guard_logic.py").write_text("this is not python(\n")
    code1, err1 = hook("rm x", home, hook_path=broken / "delete_guard.py")
    code2, err2 = hook("ls", home, hook_path=broken / "delete_guard.py")
    ok = code1 == 2 and code2 == 0 and "hook error" in err2
    bad += not ok
    print(("PASS  " if ok else "FAIL  ") + "a broken logic file refuses rm and lets ls through" + ("" if ok else "  (%d %d)" % (code1, code2)))
    total = len(cases) + 2
    print("%d of %d cases pass" % (total - bad, total))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
