#!/usr/bin/env python3
"""Run every test and check in the kit, one step at a time.

    python3 tools/run_all_checks.py          # on your computer
    python3 tools/run_all_checks.py --ci     # in CI: a missing pytest is a fail

Each step prints PASS or FAIL. The exit code is 1 when one step fails.
Plain `pytest` at the root does not find every test (it skips .agents/ and the
script tests), so this file names each step. Add a step here when you add a test.
Only the handoff tests need pytest. Everything else uses the standard library.
"""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

STEPS = [
    ("contrast check", [PY, "tools/contrast_check.py", "design"]),
    ("parts check", [PY, "tools/parts_check.py", "design"]),
    ("export check", [PY, "tools/design_export.py", "design", "--check"]),
    ("notes check", [PY, ".agents/skills/zettel/scripts/check.py", "--cm", "context-management"]),
    ("pointer check", [PY, "tools/pointer_skills.py", "check"]),
    ("tools tests", [PY, "-m", "unittest", "discover", "-s", "tools/tests"]),
    ("plan checks tests", [PY, "-m", "unittest", "discover", "-s", "tools/plan_checks"]),
    ("plan page tests", [PY, "tools/test_plan_page.py"]),
    ("plan window guard tests", [PY, "tools/hooks/test_plan_window_guard.py"]),
    ("maximum round guard tests", [PY, "tools/hooks/test_max_round_guard.py"]),
    ("delete guard tests", [PY, "tools/hooks/test_delete_guard.py"]),
    ("zettel skill tests", [PY, "-m", "unittest", "discover", "-s", ".agents/skills/zettel/tests"]),
    ("ideation skill tests", [PY, "-m", "unittest", "discover", "-s", ".agents/skills/ideation/tests"]),
    ("agent-team skill tests", [PY, "-m", "unittest", "discover", "-s", ".agents/skills/agent-team/tests"]),
    ("wave-report skill self-test", [PY, ".agents/skills/wave-report/scripts/self_test.py"]),
    ("wave-report phone check tests (need Chrome)", [PY, ".agents/skills/wave-report/scripts/test_phone_check.py"]),
    ("handoff skill tests", [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", ".agents/skills/handoff/tests"]),
]


def main(argv):
    ci = "--ci" in argv
    has_pytest = importlib.util.find_spec("pytest") is not None
    bad = 0
    for name, cmd in STEPS:
        if "pytest" in cmd and not has_pytest:
            if ci:
                print("FAIL  %s: pytest is not installed" % name)
                bad += 1
            else:
                print("skip  %s: pytest is not installed (pip install pytest)" % name)
            continue
        p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True)
        if p.returncode == 0:
            skipped = [l for l in p.stdout.splitlines() if l.startswith("skip")]
            print("PASS  %s%s" % (name, "  (" + skipped[0] + ")" if skipped else ""))
        else:
            bad += 1
            print("FAIL  %s (exit %d)" % (name, p.returncode))
            print("\n".join("      " + line for line in p.stdout.strip().splitlines()[-40:]))
    total = len(STEPS)
    print("%d of %d steps pass" % (total - bad, total))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
