"""Tests for the zettel writer and checker. Each test runs the real scripts on a new notes folder.

    python3 -m unittest discover -s .agents/skills/zettel/tests -v
    (or: python3 -m pytest -q .agents/skills/zettel/tests)

Standard library only, no network.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
ZETTEL = SCRIPTS / "zettel.py"
CHECK = SCRIPTS / "check.py"

NOTE = """# Small Parts Fit Any App
> Build screens from small generic parts.

A big part fits one kind of app. A small part fits any app.

Source: the author's own notes, 2026
Trust: `{mark}`
Related: [[design_moc]]
Tags: design
"""

MAP = """---
name: design_moc
read_when: you design a screen.
keywords: [design, parts]
not_for: plans (read planning_moc).
---
# Design MOC

**Parts**
- [[Small_Parts_Fit_Any_App]]: build screens from small generic parts.

Back to [[INDEX]]
"""


class Folder:
    def __init__(self, root: Path):
        self.root = root
        self.cm = root / "context-management"

    def zettel(self, *args):
        return subprocess.run([sys.executable, str(ZETTEL), "--cm", str(self.cm)] + list(args),
                              capture_output=True, text=True)

    def check(self, *args):
        return subprocess.run([sys.executable, str(CHECK), "--cm", str(self.cm)] + list(args),
                              capture_output=True, text=True)

    def spec(self, name, data):
        p = self.root / name
        p.write_text(json.dumps(data), encoding="utf-8")
        return str(p)

    def seeded(self, mark="source kept by the author, not public"):
        """A folder with one map and one hand-written note, as the kit's seeded notes are."""
        self.zettel("init")
        (self.cm / "moc" / "design_moc.md").write_text(MAP, encoding="utf-8")
        (self.cm / "inbox" / "Small_Parts_Fit_Any_App.md").write_text(NOTE.format(mark=mark), encoding="utf-8")
        return self.zettel("check")


class ZettelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.f = Folder(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_init_makes_a_folder_that_passes(self):
        r = self.f.zettel("init")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)
        self.assertTrue((self.f.cm / "INDEX.md").is_file())

    def test_each_kit_trust_mark_passes(self):
        for mark in ("source kept by the author, not public", "untested idea", "verbatim"):
            with self.subTest(mark=mark):
                r = self.f.seeded(mark)
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertIn("design_moc]] (1 note)", (self.f.cm / "INDEX.md").read_text())

    def test_a_note_with_no_trust_mark_is_refused(self):
        self.f.seeded()
        p = self.f.cm / "inbox" / "Small_Parts_Fit_Any_App.md"
        p.write_text(p.read_text().replace("Trust: `source kept by the author, not public`\n", ""))
        r = self.f.zettel("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Small_Parts_Fit_Any_App.md: has no trust mark", r.stdout)

    def test_an_unknown_or_empty_trust_mark_is_refused(self):
        for line in ("Trust: `probably true`", "Trust: kept by the author", "Trust:"):
            with self.subTest(line=line):
                self.f.seeded()
                p = self.f.cm / "inbox" / "Small_Parts_Fit_Any_App.md"
                p.write_text(p.read_text().replace("Trust: `source kept by the author, not public`", line))
                r = self.f.zettel("check")
                self.assertEqual(r.returncode, 1)
                self.assertIn("is not one of", r.stdout)

    def test_source_in_raw_needs_a_raw_link(self):
        r = self.f.seeded("source in raw/")
        self.assertEqual(r.returncode, 1)
        self.assertIn("needs a 'Raw: [[file]]' line", r.stdout)

    def test_proposal_outside_plans_is_refused(self):
        r = self.f.seeded("proposal")
        self.assertEqual(r.returncode, 1)
        self.assertIn("outside plans/", r.stdout)

    def test_empty_credit_line_is_refused_and_a_full_one_passes(self):
        self.f.seeded()
        p = self.f.cm / "inbox" / "Small_Parts_Fit_Any_App.md"
        base = p.read_text()
        p.write_text(base.replace("Related:", "Credit:\nRelated:"))
        self.assertIn("Credit line is empty", self.f.zettel("check").stdout)
        p.write_text(base.replace("Related:", "Credit: A. Writer, a public design blog\nRelated:"))
        self.assertEqual(self.f.zettel("check").returncode, 0)

    def test_root_files_are_not_notes_but_their_links_are_checked(self):
        self.f.seeded()
        (self.f.cm / "AUDIT.md").write_text("| 1 | [[Small_Parts_Fit_Any_App]] |\n")
        self.assertEqual(self.f.zettel("check").returncode, 0)
        (self.f.cm / "AUDIT.md").write_text("| 1 | [[No_Such_Note]] |\n")
        r = self.f.zettel("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("AUDIT.md: the link [[no_such_note]] points to no file", r.stdout)

    def test_note_in_no_map_is_refused(self):
        self.f.seeded()
        (self.f.cm / "inbox" / "Lonely.md").write_text(NOTE.replace("Small Parts", "Lonely").format(mark="untested idea"))
        r = self.f.zettel("check")
        self.assertIn("Lonely.md: is in no map", r.stdout)

    def test_no_index_changes_nothing(self):
        self.f.seeded()
        idx = self.f.cm / "INDEX.md"
        idx.write_text(idx.read_text().replace("(1 note)", "(7 notes)"))
        r = self.f.zettel("check", "--no-index")
        self.assertEqual(r.returncode, 1)
        self.assertIn("INDEX.md says 7 notes", r.stdout)
        self.assertIn("(7 notes)", idx.read_text())

    def test_windows_line_endings_pass(self):
        self.f.seeded()
        p = self.f.cm / "inbox" / "Small_Parts_Fit_Any_App.md"
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        m = self.f.cm / "moc" / "design_moc.md"
        m.write_bytes(m.read_bytes().replace(b"\n", b"\r\n"))
        r = self.f.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_new_writes_a_note_with_each_mark(self):
        self.f.zettel("init")
        self.assertEqual(self.f.zettel("moc", "--spec", self.f.spec("m.json", {
            "title": "Design", "read_when": "you design a screen", "keywords": ["design"],
            "not_for": "plans"})).returncode, 0)
        for raw, mark in (("kept", "source kept by the author, not public"), ("idea", "untested idea")):
            r = self.f.zettel("new", "--spec", self.f.spec("n.json", {
                "title": "Rule %s" % raw, "summary": "s", "body": "b", "source": "the author, 2026",
                "raw": raw, "maps": [{"moc": "design", "hook": "h"}]}))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("Trust: `%s`" % mark, (self.f.cm / "inbox" / ("Rule_%s.md" % raw)).read_text())

    def test_new_refuses_a_spec_with_no_trust_mark(self):
        self.f.zettel("init")
        self.f.zettel("moc", "--spec", self.f.spec("m.json", {
            "title": "Design", "read_when": "x", "keywords": ["d"], "not_for": "y"}))
        r = self.f.zettel("new", "--spec", self.f.spec("n.json", {
            "title": "No Mark", "source": "s", "maps": [{"moc": "design", "hook": "h"}]}))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("needs a trust mark", r.stderr)
        self.assertFalse((self.f.cm / "inbox" / "No_Mark.md").exists())

    def test_raw_then_new_gives_source_in_raw(self):
        self.f.zettel("init")
        src = self.f.root / "talk.txt"
        src.write_text("I said: small parts, always. Ask Pat.")
        r = self.f.zettel("raw", "--file", str(src), "--name", "2026-12-20_small-parts", "--from", "a talk",
                          "--date", "2026-12-20", "--mask", "Pat")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("[a private name]", (self.f.cm / "raw" / "2026-12-20_small-parts.md").read_text())
        self.f.zettel("moc", "--spec", self.f.spec("m.json", {
            "title": "Design", "read_when": "x", "keywords": ["d"], "not_for": "y"}))
        r = self.f.zettel("new", "--spec", self.f.spec("n.json", {
            "title": "Small Parts", "source": "a talk", "raw": ["2026-12-20_small-parts"],
            "maps": [{"moc": "design", "hook": "h"}]}))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Trust: `source in raw/`", (self.f.cm / "inbox" / "Small_Parts.md").read_text())

    def test_plan_note_is_a_proposal_unless_it_quotes_a_decision(self):
        self.f.zettel("init")
        self.assertEqual(self.f.zettel("plan", "--spec", self.f.spec("p.json", {
            "name": "ask", "read_when": "x", "keywords": ["a"], "not_for": "y", "hook": "h"})).returncode, 0)
        r = self.f.zettel("new", "--spec", self.f.spec("n.json", {
            "plan": "ask", "title": "Try Long Context", "status": "proposed", "source": "a chat",
            "raw": "idea", "hook": "h"}))
        self.assertEqual(r.returncode, 0, r.stdout)
        p = self.f.cm / "plans" / "ask" / "inbox" / "Try_Long_Context.md"
        self.assertIn("Trust: `proposal`", p.read_text())
        p.write_text(p.read_text().replace("`proposal`", "`untested idea`"))
        self.assertIn("a plan note is `proposal` unless", self.f.zettel("check").stdout)
        p.write_text(p.read_text().replace("Source: a chat",
                                           'Source: a chat. Ana\'s decision: "yes, use long context"'))
        self.assertEqual(self.f.zettel("check").returncode, 0)

    def test_no_network_imports(self):
        for f in SCRIPTS.glob("*.py"):
            text = f.read_text()
            for word in ("urllib", "http.client", "socket", "requests"):
                self.assertNotIn("import %s" % word, text, f.name)


if __name__ == "__main__":
    unittest.main()
