"""Tests for the team note check. Each test builds a .team/ folder from the skill's own templates.

    python3 -m unittest discover -s .agents/skills/agent-team/tests -v

Standard library only, no network.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "check_handoffs.py"
TEMPLATE = (SKILL / "templates" / "handoff.md").read_text(encoding="utf-8")


def note(name, order, interfaces="- I provide: nothing yet", session="- Nova-session"):
    t = TEMPLATE.replace("{Name}", name)
    t = t.replace("- I wait for: (Name (what), or nobody)\n- Waits for me: (Name (what), or nobody)", order)
    t = t.replace("- I provide: (table columns, API shape or file format, written in full)\n"
                  "- I rely on: (thing): see (Provider) > Shared interfaces", interfaces)
    return t.replace("## Session\n- closed", "## Session\n" + session)


class Team:
    def __init__(self, root: Path, mode="claude"):
        self.root = root
        self.team = root / ".team"
        (self.team / "handoffs").mkdir(parents=True)
        (self.team / "TEAM.md").write_text(
            "# Team\n\n- Lead: Boss\n- Mode: %s\n- Departments: `.team/development.md`\n" % mode)
        (self.team / "development.md").write_text(
            "| Name | Role | Duties | Owns |\n|---|---|---|---|\n| Nova | Builder | b | app |\n| Kai | Checker | c | none |\n")
        self.write("Nova", note("Nova", "- I wait for: nobody\n- Waits for me: Kai (the build)",
                                "- I provide: the build command, in full"))
        self.write("Kai", note("Kai", "- I wait for: Nova (the build)\n- Waits for me: nobody",
                               "- I rely on: build command: see Nova > Shared interfaces", "- closed"))

    def write(self, name, text):
        (self.team / "handoffs" / (name + ".md")).write_text(text)

    def run(self):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root)], capture_output=True, text=True)


class CheckHandoffsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_good_team_passes_in_each_mode(self):
        for mode in ("claude", "codex", "one-agent"):
            with self.subTest(mode=mode):
                root = self.root / mode
                root.mkdir()
                r = Team(root, mode).run()
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertIn("0 FAIL", r.stdout)

    def test_an_unknown_mode_fails(self):
        r = Team(self.root, "superteam").run()
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL  TEAM.md mode is one of", r.stdout)

    def test_no_team_folder_fails(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("the team is not set up", r.stdout)

    def test_one_sided_order_fails(self):
        t = Team(self.root)
        t.write("Nova", note("Nova", "- I wait for: nobody\n- Waits for me: nobody"))
        r = t.run()
        self.assertIn("FAIL  Kai waits for Nova, and Nova writes 'Waits for me: Kai'", r.stdout)

    def test_a_pointer_to_nothing_fails(self):
        t = Team(self.root)
        t.write("Nova", note("Nova", "- I wait for: nobody\n- Waits for me: Kai (the build)"))
        self.assertIn("FAIL  Kai relies on 'build command'", t.run().stdout)

    def test_missing_or_moved_section_fails(self):
        t = Team(self.root)
        good = note("Nova", "- I wait for: nobody\n- Waits for me: Kai (the build)",
                    "- I provide: the build command, in full")
        t.write("Nova", good.replace("## Blockers\n- None.\n", ""))
        self.assertIn("missing Blockers", t.run().stdout)
        moved = good.replace("## Done\n", "## Temp\n").replace("## Session\n", "## Done\n").replace("## Temp\n", "## Session\n")
        t.write("Nova", moved)
        self.assertIn("wrong order", t.run().stdout)

    def test_more_than_60_lines_fails(self):
        t = Team(self.root)
        t.write("Kai", note("Kai", "- I wait for: Nova (the build)", "- I rely on: build command: see Nova > Shared interfaces")
                + "\n".join("- line" for _ in range(30)))
        self.assertIn("lines (at most 60)", t.run().stdout)
        self.assertEqual(t.run().returncode, 1)

    def test_session_must_be_one_value(self):
        t = Team(self.root)
        t.write("Kai", note("Kai", "- I wait for: Nova (the build)",
                            "- I rely on: build command: see Nova > Shared interfaces", "- one\n- two"))
        self.assertIn("FAIL  Kai Session", t.run().stdout)

    def test_a_session_column_fails(self):
        t = Team(self.root)
        (t.team / "development.md").write_text(
            "| Name | Role | Session |\n|---|---|---|\n| Nova | Builder | x |\n| Kai | Checker | y |\n")
        self.assertIn("FAIL  .team/development.md has no session column", t.run().stdout)

    def test_member_without_note_fails(self):
        t = Team(self.root)
        with open(str(t.team / "development.md"), "a") as f:
            f.write("| Ivy | Writer | w | docs |\n")
        self.assertIn("FAIL  Ivy has a handoff note", t.run().stdout)

    def test_windows_line_endings_pass(self):
        t = Team(self.root)
        for p in (t.team / "handoffs").glob("*.md"):
            p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(t.run().returncode, 0)

    def test_the_check_names_no_one_tool(self):
        text = SCRIPT.read_text() + (SKILL / "SKILL.md").read_text()
        for word in ("superset", "paradev", "terminalid", "workspace_id"):
            self.assertNotIn(word, text.lower(), word)


if __name__ == "__main__":
    unittest.main()
