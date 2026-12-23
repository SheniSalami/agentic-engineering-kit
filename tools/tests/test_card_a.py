"""Tests for the pointer skills tool, the key guard and the git commit hook.

Run: python3 -m unittest discover -s tools/tests
Python 3.9, standard library only, no network. Each test works in a new temp folder.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))
sys.path.insert(0, str(KIT / "tools" / "hooks"))

import key_guard  # noqa: E402
import pointer_skills as ps  # noqa: E402

# Fake keys are built from parts at run time, so no key sits in this file.
FAKE_AWS = "AKIA" + "Q" * 4 + "7" * 12
FAKE_GH = "gh" + "p_" + "a1B2" * 9
FAKE_ANT = "sk-" + "ant-" + "api03-" + "x9" * 20


def write_skill(root: Path, name: str, desc: str, crlf: bool = False) -> None:
    d = root / ".agents" / "skills" / name
    d.mkdir(parents=True, exist_ok=True)
    text = f"---\nname: {name}\ndescription: {desc}\n---\n\n# {name}\n\nBody.\n"
    if crlf:
        text = text.replace("\n", "\r\n")
    (d / "SKILL.md").write_bytes(text.encode("utf-8"))


class PointerSkills(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        write_skill(self.root, "write-plan", "Writes a plan in the house shape. Use for: write the plan.")
        write_skill(self.root, "zettel", 'Adds a note: "quoted", with a colon and #hash.')

    def test_make_then_check_passes(self):
        ps.make(self.root)
        self.assertEqual(ps.check(self.root), [])
        p = (self.root / ".claude/skills/write-plan/SKILL.md").read_text()
        self.assertEqual(len(p.strip().split("\n")), 5)
        self.assertIn("Read .agents/skills/write-plan/SKILL.md and follow it.", p)

    def test_missing_pointer_fails(self):
        ps.make(self.root)
        write_skill(self.root, "handoff", "Writes the handoff note.")
        problems = ps.check(self.root)
        self.assertTrue(any("missing pointer" in x and "handoff" in x for x in problems), problems)

    def test_changed_description_fails(self):  # answer key row 5
        ps.make(self.root)
        write_skill(self.root, "write-plan", "A new description that the pointer does not have.")
        problems = ps.check(self.root)
        self.assertTrue(any("description differs" in x for x in problems), problems)

    def test_hand_edited_pointer_fails(self):
        ps.make(self.root)
        p = self.root / ".claude/skills/zettel/SKILL.md"
        p.write_text(p.read_text().replace("Read .agents", "Maybe read .agents"))
        self.assertTrue(ps.check(self.root))

    def test_orphan_pointer_fails(self):
        ps.make(self.root)
        shutil.move(str(self.root / ".agents/skills/zettel"), str(self.root / "zettel-moved"))
        problems = ps.check(self.root)
        self.assertTrue(any("points at no shared skill" in x for x in problems), problems)

    def test_windows_line_endings_pass(self):
        write_skill(self.root, "crlf-skill", "Has Windows line endings.", crlf=True)
        ps.make(self.root)
        self.assertEqual(ps.check(self.root), [])

    def test_name_must_match_folder(self):
        d = self.root / ".agents/skills/odd"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: other\ndescription: x\n---\n")
        self.assertTrue(any("must equal its folder" in x for x in ps.check(self.root)))

    def test_folded_description(self):
        d = self.root / ".agents/skills/folded"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: folded\ndescription: >\n  Line one\n  line two.\n---\n")
        ps.make(self.root)
        self.assertEqual(ps.check(self.root), [])
        meta = ps.front_matter(ps.read_text(self.root / ".claude/skills/folded/SKILL.md"), "x")
        self.assertEqual(meta["description"], "Line one line two.")


class KeyGuard(unittest.TestCase):
    def test_finds_keys(self):
        for k in (FAKE_AWS, FAKE_GH, FAKE_ANT, "-----BEGIN RSA " + "PRIVATE KEY-----",
                  'API_KEY="' + "abc123XYZ" * 3 + '"'):
            self.assertTrue(key_guard.find_keys("x = 1\nvalue " + k + "\n"), k)

    def test_plain_text_passes(self):
        text = "The key guard refuses keys.\npassword: <put yours in .env>\ntoken = os.environ['TOKEN']\n"
        self.assertEqual(key_guard.find_keys(text), [])

    def test_allow_marker(self):
        self.assertEqual(key_guard.find_keys(FAKE_AWS + "  # key-guard: allow"), [])

    def test_claude_hook_refuses_and_allows(self):
        bad = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "a.py", "content": "k = '" + FAKE_ANT + "'"}})
        good = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "a.py", "new_string": "print(1)"}})
        self.assertEqual(key_guard.check_claude_hook(bad), 2)
        self.assertEqual(key_guard.check_claude_hook(good), 0)
        multi = json.dumps({"tool_input": {"edits": [{"new_string": FAKE_GH}]}})
        self.assertEqual(key_guard.check_claude_hook(multi), 2)


class CommitHook(unittest.TestCase):
    """Answer key row 4: a commit with a test key, in a plain terminal with no agent."""

    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        shutil.copytree(KIT / "tools", self.repo / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        write_skill(self.repo, "write-plan", "Writes a plan.")
        subprocess.run([sys.executable, "tools/pointer_skills.py", "make"], cwd=self.repo, check=True,
                       capture_output=True)
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
                   PATH=os.environ.get("PATH", ""))
        env.pop("CLAUDECODE", None)
        self.env = env
        for cmd in (["git", "init", "-q"], ["git", "config", "user.name", "Test"],
                    ["git", "config", "user.email", "test@example.com"],
                    ["git", "config", "core.hooksPath", "tools/hooks/git"]):
            subprocess.run(cmd, cwd=self.repo, check=True, env=env)

    def commit(self, name: str, text: str):
        (self.repo / name).write_text(text)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True, env=self.env)
        return subprocess.run(["sh", "-c", "git commit -q -m test"], cwd=self.repo, env=self.env,
                              capture_output=True, text=True)

    def test_key_is_refused_and_named(self):
        r = self.commit("config.txt", "line one\nAWS=" + FAKE_AWS + "\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("config.txt:2", r.stdout + r.stderr)

    def test_clean_commit_passes(self):
        r = self.commit("notes.txt", "no secrets here\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_changed_skill_without_pointer_is_refused(self):
        self.assertEqual(self.commit("notes.txt", "first\n").returncode, 0)
        write_skill(self.repo, "write-plan", "A changed description.")
        r = self.commit("notes2.txt", "second\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("description differs", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
