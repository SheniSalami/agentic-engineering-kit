#!/usr/bin/env python3
"""Pointer skills: make and check them.

The shared skills live in .agents/skills/<name>/SKILL.md (Codex reads them there).
Claude Code reads only its own folder, so each shared skill gets a 5-line pointer
in .claude/skills/<name>/SKILL.md: its name, its description, and one line that
says "read the shared file and follow it".

Usage (from the kit folder, or pass --root):
  python3 tools/pointer_skills.py make    # write or refresh every pointer
  python3 tools/pointer_skills.py check   # exit 1 if a pointer is missing, differs, or points at nothing

Python 3.9, standard library only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SHARED = Path(".agents/skills")
CLAUDE = Path(".claude/skills")
POINTER_LINE = "Read .agents/skills/{name}/SKILL.md and follow it."
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class SkillError(Exception):
    pass


def read_text(path: Path) -> str:
    # Windows line endings and a byte-order mark must not change the result.
    text = path.read_bytes().decode("utf-8-sig")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return json.loads(value)
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def front_matter(text: str, where: str) -> Dict[str, str]:
    """Read the simple YAML front matter of a SKILL.md: single-line keys,
    quoted values, and folded (>) or literal (|) blocks."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise SkillError(f"{where}: no front matter (the first line must be ---)")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise SkillError(f"{where}: front matter is not closed with ---")
    out: Dict[str, str] = {}
    i = 1
    while i < end:
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, value = m.group(1), m.group(2)
        if value.strip() in (">", "|", ">-", "|-"):
            block: List[str] = []
            i += 1
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            joined = (" " if value.strip().startswith(">") else "\n").join(b for b in block if b)
            out[key] = joined.strip()
            continue
        i += 1
        # A plain or quoted value may go on over indented lines (YAML joins them with spaces).
        while i < end and lines[i].startswith((" ", "\t")) and lines[i].strip():
            value = value.rstrip() + " " + lines[i].strip()
            i += 1
        out[key] = _unquote(value)
    return out


def shared_skills(root: Path) -> Dict[str, Tuple[str, str]]:
    """name -> (name, description) for every shared skill."""
    found: Dict[str, Tuple[str, str]] = {}
    base = root / SHARED
    if not base.is_dir():
        return found
    for skill_md in sorted(base.glob("*/SKILL.md")):
        folder = skill_md.parent.name
        meta = front_matter(read_text(skill_md), str(skill_md.relative_to(root)))
        name = meta.get("name", "").strip()
        desc = " ".join(meta.get("description", "").split())
        if name != folder:
            raise SkillError(f"{skill_md.relative_to(root)}: name '{name}' must equal its folder '{folder}'")
        if not NAME_RE.match(name):
            raise SkillError(f"{skill_md.relative_to(root)}: name '{name}' must use a-z, 0-9 and -")
        if not desc:
            raise SkillError(f"{skill_md.relative_to(root)}: no description")
        found[name] = (name, desc)
    return found


def yaml_value(text: str) -> str:
    # Plain text when it is safe in YAML, else a double-quoted (JSON) string.
    if re.search(r"[:#'\"\[\]{}&*!|>%@`]|^[-?\s]|\s$", text):
        return json.dumps(text, ensure_ascii=False)
    return text


def pointer_text(name: str, desc: str) -> str:
    return "\n".join([
        "---",
        f"name: {name}",
        f"description: {yaml_value(desc)}",
        "---",
        POINTER_LINE.format(name=name),
    ]) + "\n"


def make(root: Path) -> List[str]:
    done = []
    for name, (_, desc) in shared_skills(root).items():
        path = root / CLAUDE / name / "SKILL.md"
        want = pointer_text(name, desc)
        if not path.exists() or read_text(path) != want:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(want.encode("utf-8"))
            done.append(f"wrote {path.relative_to(root)}")
    return done


def check(root: Path) -> List[str]:
    problems: List[str] = []
    try:
        shared = shared_skills(root)
    except SkillError as e:
        return [str(e)]
    for name, (_, desc) in shared.items():
        path = root / CLAUDE / name / "SKILL.md"
        rel = path.relative_to(root)
        if not path.exists():
            problems.append(f"{rel}: missing pointer for shared skill '{name}'")
            continue
        try:
            meta = front_matter(read_text(path), str(rel))
        except SkillError as e:
            problems.append(str(e))
            continue
        if meta.get("name") != name:
            problems.append(f"{rel}: name is '{meta.get('name')}', shared skill is '{name}'")
        if " ".join(meta.get("description", "").split()) != desc:
            problems.append(f"{rel}: description differs from .agents/skills/{name}/SKILL.md")
        if read_text(path) != pointer_text(name, desc):
            problems.append(f"{rel}: differs from the pointer that make writes (a pointer holds only name, description and the read line)")
    claude_dir = root / CLAUDE
    if claude_dir.is_dir():
        for path in sorted(claude_dir.glob("*/SKILL.md")):
            if path.parent.name not in shared:
                problems.append(f"{path.relative_to(root)}: points at no shared skill (no .agents/skills/{path.parent.name}/SKILL.md)")
    return problems


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Make or check the pointer skills.")
    ap.add_argument("action", choices=["make", "check"])
    ap.add_argument("--root", default=".", help="the kit folder (default: here)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.action == "make":
            for line in make(root):
                print(line)
        problems = check(root)
    except SkillError as e:
        print(f"FAIL: {e}")
        return 1
    if problems:
        for p in problems:
            print(f"FAIL: {p}")
        print("Fix: python3 tools/pointer_skills.py make")
        return 1
    print(f"PASS: {len(shared_skills(root))} shared skills, each with a matching pointer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
