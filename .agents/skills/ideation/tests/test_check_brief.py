"""Tests for the brief check.

    python3 -m unittest discover -s .agents/skills/ideation/tests -v

Standard library only, no network.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "check_brief.py"
TEMPLATE = (SKILL / "templates" / "brief.md").read_text(encoding="utf-8")

GOOD = """# Brief: Lift Log

Status: BRIEF for Ana (2026-12-24). Day 1 of the build.
Made from: the interview, and two screenshots of a paper notebook

## The idea in one line

People who lift weights log each set on a phone in five seconds and see their progress.

## Who it is for

- Gym regulars who log sets in a paper notebook today.

## The main job

The path a user must finish for the app to be worth using:

1. The user signs in.
2. The user picks an exercise and logs a set.
3. The user sees the week's progress for that exercise.

## The screens

- Sign in: the user signs in with email.
- Log: the user logs a set.
- Progress: the user sees a chart per exercise.

## What it is not

- No social feed in the first build.

## Done means

- The app is live on the internet, and a real person can sign in.
- That person can finish the main job.

## Look and feel

- Dark, calm, big buttons for sweaty hands.

## Questions for Ana

### 1. Does a set need a weight, or only reps?
Best assumption: weight and reps, both required.
Why it matters: it changes the log screen.
"""


def run(text, name="Ana"):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "brief.md"
        p.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(p), "--name", name], capture_output=True, text=True)


class CheckBriefTests(unittest.TestCase):
    def test_a_good_brief_passes(self):
        r = run(GOOD)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS", r.stdout)

    def test_names_with_spaces_accents_or_one_letter_pass(self):
        for name in ("Ana María de la Cruz", "Zoë", "J"):
            with self.subTest(name=name):
                r = run(GOOD.replace("Ana", name), name)
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_the_wrong_name_fails(self):
        r = run(GOOD, "Ben")
        self.assertEqual(r.returncode, 1)
        self.assertIn('"## Questions for Ben" is missing', r.stdout)

    def test_the_unfilled_template_fails(self):
        r = run(TEMPLATE.replace("<their name>", "Ana"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("template blank <app name>", r.stdout)

    def test_a_gap_with_no_best_assumption_fails(self):
        r = run(GOOD.replace("Best assumption: weight and reps, both required.\n", ""))
        self.assertIn('question 1 has no "Best assumption:" line', r.stdout)

    def test_no_gaps_needs_none(self):
        head = GOOD.split("### 1.")[0]
        self.assertEqual(run(head + "None.\n").returncode, 0)
        self.assertIn('has no "### 1. ..." question', run(head).stdout)

    def test_a_missing_part_fails(self):
        r = run(GOOD.replace("## The screens", "## Screens"))
        self.assertIn('"## The screens" is missing', r.stdout)
        self.assertIn('"## Screens" is not a part', r.stdout)

    def test_parts_out_of_order_fail(self):
        a, b = "## What it is not\n\n- No social feed in the first build.\n\n", "## The screens\n"
        moved = GOOD.replace(a, "").replace(b, a + b)
        self.assertIn("out of order", run(moved).stdout)

    def test_main_job_needs_3_to_9_steps(self):
        r = run(GOOD.replace("3. The user sees the week's progress for that exercise.\n", ""))
        self.assertIn("has 2 numbered steps", r.stdout)

    def test_more_than_one_page_fails(self):
        r = run(GOOD + "\n".join("- more" for _ in range(40)))
        self.assertIn("one page is 80 lines at most", r.stdout)

    def test_questions_numbered_in_order(self):
        r = run(GOOD + "\n### 3. Another?\nBest assumption: no.\n")
        self.assertIn("numbered 1, 2, 3", r.stdout)

    def test_windows_line_endings_pass(self):
        self.assertEqual(run(GOOD.replace("\n", "\r\n")).returncode, 0)


if __name__ == "__main__":
    unittest.main()
