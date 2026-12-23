#!/usr/bin/env python3
"""Key guard: refuse a key, password or token before it lands in the kit.

Two ways to run it:
  python3 tools/hooks/key_guard.py --staged
      Reads the staged changes (git diff --cached). Exit 1, naming the file and the
      line, when an added line holds something that looks like a key. The git
      pre-commit hook runs this, so it works for every agent and a plain terminal.
      When gitleaks is installed, it also runs `gitleaks git --staged` as a second judge.
  python3 tools/hooks/key_guard.py --claude-hook
      Reads a Claude Code PreToolUse event on stdin (Write, Edit, MultiEdit).
      Exit 2 with the reason when the new text holds a key, so Claude does not write it.
  python3 tools/hooks/key_guard.py FILE...
      Checks files.

A line that must hold a key-shaped example may end with the marker: key-guard: allow
Python 3.9, standard library only, no network.
"""

import json
import re
import shutil
import subprocess
import sys
from typing import Iterable, List, Optional, Tuple

ALLOW_MARK = "key-guard: allow"

# (name, pattern). Patterns are built from parts so this file does not trip other scanners.
PATTERNS: List[Tuple[str, "re.Pattern[str]"]] = [
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI key", re.compile(r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{20,}")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Stripe key", re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("JSON web token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("password inside a link", re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@<>${}]+:[^\s/@<>${}]{6,}@", re.I)),
    ("Supabase or service key", re.compile(r"\bsb_secret_[A-Za-z0-9_-]{20,}")),
    ("password or secret in a setting", re.compile(
        r"(?i)(?<![A-Za-z0-9])(?:api[_-]?key|secret|token|password|passwd|pwd|access[_-]?key|private[_-]?key|client[_-]?secret)"
        r"[A-Za-z0-9_-]*[\"']?\s*[:=]\s*[\"']?(?=[A-Za-z0-9+/_\-.]*[0-9])(?=[A-Za-z0-9+/_\-.]*[A-Za-z])[A-Za-z0-9+/_\-.]{20,}")),
]


def find_keys(text: str) -> List[Tuple[int, str]]:
    """Return (line number, kind) for each line that looks like it holds a key."""
    hits: List[Tuple[int, str]] = []
    text = text.replace("\x00", "")  # UTF-16 text (as old Windows tools write it) reads as ASCII
    for n, line in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        if ALLOW_MARK in line:
            continue
        for kind, pat in PATTERNS:
            if pat.search(line):
                hits.append((n, kind))
                break
    return hits


def staged_added_lines() -> List[Tuple[str, int, str]]:
    """(file, line number in the new file, text) for every added line in the staged diff."""
    out = subprocess.run(["git", "diff", "--cached", "-U0", "--no-color", "--no-ext-diff", "--text",
                          "--no-renames", "--src-prefix=a/", "--dst-prefix=b/"], capture_output=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.decode("utf-8", "replace").strip() or "git diff --cached failed")
    result: List[Tuple[str, int, str]] = []
    path: Optional[str] = None
    line_no = 0
    in_header = False
    # Split on LF only: a lone CR inside a line must not end the line.
    for raw_b in out.stdout.split(b"\n"):
        raw = raw_b.decode("utf-8", "replace")
        if raw.startswith("diff --git "):
            in_header, path = True, None
        elif in_header and raw.startswith("+++ "):
            target = raw[4:]
            path = None if target == "/dev/null" else (target[2:] if target.startswith("b/") else target)
        elif raw.startswith("@@"):
            in_header = False
            m = re.search(r"\+(\d+)", raw)
            line_no = int(m.group(1)) if m else 0
        elif not in_header and raw.startswith("+") and path is not None:
            for part in raw[1:].split("\r"):
                result.append((path, line_no, part))
            line_no += 1
    return result


def check_staged() -> int:
    problems = []
    for path, n, text in staged_added_lines():
        for _, kind in find_keys(text):
            problems.append(f"{path}:{n}: looks like a {kind}")
    if shutil.which("gitleaks"):
        g = subprocess.run(["gitleaks", "git", "--staged", "--no-banner", "--redact", "-v"],
                           capture_output=True, text=True)
        if g.returncode == 1:
            found = re.findall(r"^File:\s+(\S.*)$\n(?:.*\n)*?^Line:\s+(\d+)", g.stdout + g.stderr, re.M)
            where = ", ".join(f"{f}:{n}" for f, n in found) or "the staged changes"
            problems.append(f"gitleaks found a secret in {where}")
    if problems:
        print("Key guard: commit refused.")
        for p in problems:
            print("  " + p)
        print("Take the key out of the file, and keep keys in a .env file that git ignores.")
        return 1
    return 0


def check_claude_hook(stdin_text: str) -> int:
    try:
        event = json.loads(stdin_text or "{}")
    except json.JSONDecodeError:
        return 0
    tool_input = event.get("tool_input") or {}
    texts: List[str] = []
    for key in ("content", "new_string"):
        if isinstance(tool_input.get(key), str):
            texts.append(tool_input[key])
    for edit in tool_input.get("edits") or []:
        if isinstance(edit, dict) and isinstance(edit.get("new_string"), str):
            texts.append(edit["new_string"])
    hits = [h for t in texts for h in find_keys(t)]
    if hits:
        where = tool_input.get("file_path", "the file")
        kinds = ", ".join(sorted({k for _, k in hits}))
        print(f"Key guard: refused. The new text for {where} looks like it holds a key ({kinds}). "
              "Put keys in a .env file that git ignores, and read them from there.", file=sys.stderr)
        return 2
    return 0


def check_files(paths: Iterable[str]) -> int:
    bad = 0
    for p in paths:
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print(f"{p}: cannot read ({e})")
            bad = 1
            continue
        for n, kind in find_keys(text):
            print(f"{p}:{n}: looks like a {kind}")
            bad = 1
    return bad


def main(argv: Optional[List[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--staged"]:
        return check_staged()
    if argv[:1] == ["--claude-hook"]:
        return check_claude_hook(sys.stdin.read())
    if argv:
        return check_files(argv)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
