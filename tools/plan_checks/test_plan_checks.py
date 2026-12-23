#!/usr/bin/env python3
"""Tests for check_assumptions.py, check_step_kinds.py and run_checks.py.

    python3 tools/plan_checks/test_plan_checks.py

Ported from the author's plan checks. The tests of the author's plan-write hook are left out: that
hook is not in the kit. No network; files only in a temporary folder.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_assumptions as ca  # noqa: E402
import check_step_kinds as cs  # noqa: E402

ASSUME = """
## Strategic assumptions
- The correction rate comes from typed messages and labels, joined by session id, because the logs hold both.

## Process assumptions
- IF a session has fewer than 3 typed messages -> THEN it is left out.
- IF a note already exists → THEN the note is moved, not rewritten.
"""
FLOW = """
## The flow
| # | Step | Kind | Where |
|---|------|------|-------|
| 1 | Read the day's sessions | Code | `scripts/session_reader.py` |
| 2 | Label each correction | LLM | Claude Sonnet, in a `claude -p` session on the person's computer |
| 3 | Tick the morning page | HITL | the person; the apply step waits for their ticks |
"""


class Assumptions(unittest.TestCase):
    def test_good_plan_passes(self):
        self.assertTrue(ca.check("# Plan: a skill\n" + ASSUME).startswith("PASS"))

    def test_no_assumptions_warns(self):
        self.assertTrue(ca.check("# Plan\nWe build a thing.").startswith("WARN"))

    def test_one_set_missing_warns(self):
        self.assertIn("Process", ca.check("## Strategic assumptions\n- X comes from Y because of Z, joined by id.\n"))
        self.assertIn("Strategic", ca.check("## Process assumptions\n- IF a -> THEN b\n"))

    def test_wrong_order_warns(self):
        text = "## Process assumptions\n- IF a -> THEN b\n## Strategic assumptions\n- X comes from Y because of Z, joined.\n"
        self.assertIn("before", ca.check(text))

    def test_process_without_if_then_warns(self):
        text = "## Strategic assumptions\n- X comes from Y because of Z, joined by id.\n## Process assumptions\n- We do the work.\n"
        self.assertIn("IF", ca.check(text))

    def test_empty_strategic_warns(self):
        self.assertIn("empty", ca.check("## Strategic assumptions\n\n## Process assumptions\n- IF a -> THEN b\n"))


class StepKinds(unittest.TestCase):
    def test_good_flow_passes_with_counts(self):
        self.assertEqual(cs.check("# Plan: a skill\n" + FLOW), "PASS  check_step_kinds  1 Code, 1 LLM, 1 HITL steps")

    def test_workflow_plan_without_table_warns(self):
        self.assertTrue(cs.check("# Plan\nWe build a nightly pipeline as a skill.").startswith("WARN"))

    def test_the_word_llm_in_prose_is_not_enough(self):
        self.assertTrue(
            cs.check("# Plan\nA skill. Step 2 is an LLM step, step 1 is a code step, no HITL.").startswith("WARN")
        )

    def test_plan_with_no_workflow_is_skipped(self):
        self.assertTrue(cs.check("# Plan\nMove the pricing page copy to the new layout.").startswith("PASS"))

    def test_stated_opt_out_is_skipped(self):
        self.assertTrue(cs.check("# Plan for a skill rename\nNot a stepped workflow: one rename.").startswith("PASS"))

    def test_blank_kind_warns(self):
        self.assertIn("row 2", cs.check(FLOW.replace("| LLM |", "|  |")))

    def test_two_kinds_in_one_row_warns(self):
        self.assertIn("exactly one", cs.check(FLOW.replace("| LLM |", "| Code + LLM |")))

    def test_code_row_without_script_warns(self):
        self.assertIn(".py", cs.check(FLOW.replace("`scripts/session_reader.py`", "a script")))

    def test_code_row_with_another_code_file_passes(self):
        self.assertTrue(cs.check(FLOW.replace("`scripts/session_reader.py`", "app/routes/save.ts")).startswith("PASS"))

    def test_code_row_with_a_route_passes(self):
        self.assertTrue(cs.check(FLOW.replace("`scripts/session_reader.py`", "the route /api/save")).startswith("PASS"))

    def test_code_row_with_e_g_only_warns(self):
        self.assertTrue(cs.check(FLOW.replace("`scripts/session_reader.py`", "a script, e.g. later")).startswith("WARN"))

    def test_llm_row_without_model_warns(self):
        self.assertIn("model", cs.check(FLOW.replace("Claude Sonnet, in a `claude -p` session on the person's computer", "the AI")))

    def test_hitl_row_without_who_warns(self):
        self.assertIn("HITL", cs.check(FLOW.replace("the person; the apply step waits for their ticks", "yes")))

    def test_table_without_where_column_warns(self):
        text = "| Step | Kind |\n|---|---|\n| Read | Code |\n"
        self.assertIn("Where", cs.check(text))

    def test_bold_kind_is_read(self):
        self.assertTrue(cs.check(FLOW.replace("| Code |", "| **Code** |")).startswith("PASS"))


class Runner(unittest.TestCase):
    def run_on(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "plan.md"
            p.write_text(text, encoding="utf-8")
            return subprocess.run([sys.executable, str(HERE / "run_checks.py"), str(p)], capture_output=True, text=True)

    def test_good_plan_exits_0(self):
        r = self.run_on("# Plan: a skill\n" + ASSUME + FLOW)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(r.stdout.count("PASS"), 2)

    def test_bad_plan_exits_1_and_names_the_check(self):
        r = self.run_on("# Plan\nWe build a nightly pipeline as a skill.")
        self.assertEqual(r.returncode, 1)
        self.assertIn("check_step_kinds", r.stdout)
        self.assertIn("check_assumptions", r.stdout)

    def test_the_sample_plan_passes(self):
        r = subprocess.run([sys.executable, str(HERE / "run_checks.py"), str(HERE.parent / "sample-plan-for-tests.md")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_bad_usage_exits_2(self):
        r = subprocess.run([sys.executable, str(HERE / "run_checks.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
