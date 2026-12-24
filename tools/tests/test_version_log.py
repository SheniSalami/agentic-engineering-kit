"""Tests for the version log check (tools/check_version_log.py)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "tools"))

import check_version_log as cvl  # noqa: E402

GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="test@example.com",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="test@example.com")


def readme(*versions):
    lines = ["# Kit", "", "## Version log", ""]
    lines += ["- **v%s** (24 Dec 2026): a change." % v for v in versions]
    return "\n".join(lines) + "\n"


class VersionLog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.git("init", "-q")
        self.write("0.1.1\n", readme("0.1.1", "0.1.0"))
        self.git("add", "-A")
        self.git("commit", "-qm", "base", "--no-verify")
        self.base = self.git("rev-parse", "HEAD").strip()

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-c", "core.hooksPath=/dev/null"] + list(args), cwd=self.root,
                              env=GIT_ENV, check=True, stdout=subprocess.PIPE,
                              universal_newlines=True).stdout

    def write(self, version, text):
        Path(self.root, "VERSION").write_text(version, encoding="utf-8")
        Path(self.root, "README.md").write_text(text, encoding="utf-8")

    def test_bump_with_log_line_passes(self):
        self.write("0.1.2\n", readme("0.1.2", "0.1.1", "0.1.0"))
        self.assertEqual(cvl.check(self.root, self.base), [])

    def test_no_bump_fails(self):
        self.write("0.1.1\n", readme("0.1.1", "0.1.0"))
        problems = cvl.check(self.root, self.base)
        self.assertTrue(any("must be higher" in p for p in problems), problems)

    def test_lower_version_fails(self):
        self.write("0.1.0\n", readme("0.1.1", "0.1.0"))
        self.assertTrue(cvl.check(self.root, self.base))

    def test_bump_without_log_line_fails(self):
        self.write("0.1.2\n", readme("0.1.1", "0.1.0"))
        problems = cvl.check(self.root, self.base)
        self.assertTrue(any("no line" in p for p in problems), problems)

    def test_log_line_outside_the_log_part_fails(self):
        text = "# Kit\n\n- **v0.1.2** here.\n\n## Version log\n\n- **v0.1.1** (24 Dec 2026): a change.\n"
        self.write("0.1.2\n", text)
        self.assertTrue(cvl.check(self.root, self.base))

    def test_bad_version_text_fails(self):
        self.write("v0.1.2\n", readme("0.1.2"))
        self.assertTrue(cvl.check(self.root, self.base))

    def test_missing_log_part_fails(self):
        self.write("0.1.2\n", "# Kit\n")
        problems = cvl.check(self.root, self.base)
        self.assertTrue(any("no \"## Version log\"" in p for p in problems), problems)

    def test_zero_base_checks_only_the_log_line(self):
        self.write("0.1.1\n", readme("0.1.1"))
        self.assertEqual(cvl.check(self.root, "0" * 40), [])

    def test_base_without_version_file_passes_with_log_line(self):
        self.git("rm", "-q", "VERSION")
        self.git("commit", "-qm", "no version", "--no-verify")
        old = self.git("rev-parse", "HEAD").strip()
        self.write("0.1.2\n", readme("0.1.2"))
        self.assertEqual(cvl.check(self.root, old), [])

    def test_command_exit_codes(self):
        script = str(KIT / "tools" / "check_version_log.py")
        tools = Path(self.root, "tools")
        tools.mkdir()
        Path(tools, "check_version_log.py").write_text(Path(script).read_text(encoding="utf-8"))
        run = lambda: subprocess.run([sys.executable, "tools/check_version_log.py", "--base", self.base],
                                     cwd=self.root, stdout=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(run().returncode, 1)
        self.write("0.1.2\n", readme("0.1.2", "0.1.1"))
        p = run()
        self.assertEqual(p.returncode, 0, p.stdout)


if __name__ == "__main__":
    unittest.main()
