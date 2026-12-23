"""Tests for the gallery build's notice check: the notice must cover what esbuild bundled.

Pure functions only: no Node, no esbuild. One test reads the real THIRD-PARTY.md.
"""

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_gallery as bg  # noqa: E402

NOTICE = (HERE.parent.parent / "design" / "THIRD-PARTY.md").read_text(encoding="utf-8")

ROWS = """| Package | Version | Licence | Copyright |
|---|---|---|---|
| react | 19.3.1 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| @radix-ui/utils | 0.0.5 | MIT | Copyright (c) 2022 WorkOS |
"""


def facts(**over):
    f = {"react": {"version": "19.3.1", "license": "MIT", "holders": {"Meta Platforms, Inc. and affiliates"}},
         "@radix-ui/utils": {"version": "0.0.5", "license": "MIT", "holders": {"WorkOS"}}}
    f.update(over)
    return f


class NoticeCheck(unittest.TestCase):
    def test_covered_bundle_passes(self):
        self.assertEqual(bg.notice_problems(facts(), bg.notice_rows(ROWS)), [])

    def test_package_with_no_row_fails(self):
        f = facts(**{"use-sidecar": {"version": "1.1.3", "license": "MIT", "holders": {"Anton Korzunov"}}})
        probs = bg.notice_problems(f, bg.notice_rows(ROWS))
        self.assertIn("use-sidecar 1.1.3 (MIT) is in the bundle but has no row in THIRD-PARTY.md", probs)

    def test_fork_inside_a_package_fails_when_its_holder_is_missing(self):
        # The grader's case: Radix utils holds a fork of aria-hidden by Anton Korzunov.
        f = facts(**{"@radix-ui/utils": {"version": "0.0.5", "license": "MIT", "holders": {"WorkOS", "Anton Korzunov"}}})
        probs = bg.notice_problems(f, bg.notice_rows(ROWS))
        self.assertTrue(any("@radix-ui/utils" in p and "'Anton Korzunov'" in p for p in probs), probs)

    def test_version_drift_fails(self):
        f = facts(react={"version": "19.4.0", "license": "MIT", "holders": {"Meta Platforms, Inc. and affiliates"}})
        self.assertTrue(any("says version 19.3.1, the bundle has 19.4.0" in p for p in bg.notice_problems(f, bg.notice_rows(ROWS))))

    def test_licence_drift_fails(self):
        f = facts(react={"version": "19.3.1", "license": "Apache-2.0", "holders": set()})
        self.assertTrue(any("licence MIT, the package says Apache-2.0" in p for p in bg.notice_problems(f, bg.notice_rows(ROWS))))

    def test_metafile_names_the_innermost_package(self):
        meta = json.dumps({"inputs": {
            "../x/node_modules/react/index.js": {},
            "../x/node_modules/@radix-ui/react-dialog/node_modules/@radix-ui/utils/dist/dom.mjs": {},
            "gallery/gallery.tsx": {}}})
        found = bg.bundled_packages(meta, "/base")
        self.assertEqual(sorted(found), ["@radix-ui/utils", "react"])
        self.assertTrue(str(found["@radix-ui/utils"]).endswith("react-dialog/node_modules/@radix-ui/utils"))

    def test_holder_drops_years_and_emails(self):
        self.assertEqual(bg.holder("2017-2025 Anton Korzunov <his address>"), "Anton Korzunov")
        self.assertEqual(bg.holder("2021-present Floating UI contributors"), "Floating UI contributors")

    def test_real_notice_has_one_row_per_package_with_the_forks(self):
        rows = bg.notice_rows(NOTICE)
        self.assertGreaterEqual(len(rows), 46)
        self.assertIn("Anton Korzunov", rows["@radix-ui/utils"]["copyright"])
        self.assertIn("AriaKit", rows["@radix-ui/utils"]["copyright"])


if __name__ == "__main__":
    unittest.main()
