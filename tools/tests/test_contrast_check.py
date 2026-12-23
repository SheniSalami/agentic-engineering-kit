"""Tests for the contrast check. Run: python3 -m unittest discover -s tools/tests

Every planted fault is a changed copy of the real DESIGN.md, held in memory only.
"""

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
KIT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import contrast_check  # noqa: E402
import design_md  # noqa: E402

# Planted faults go into a frozen copy, so the tests survive the person's own colour changes.
REAL = (Path(__file__).resolve().parent / "fixtures" / "design" / "DESIGN.md").read_text(encoding="utf-8")
LIVE = KIT / "design" / "DESIGN.md"


def plant(old, new, text=REAL):
    assert old in text, "the planted fault's target is not in DESIGN.md: %r" % old
    return text.replace(old, new, 1)


def fails(text):
    lines, bad = contrast_check.check_text(text)
    return bad, [x for x in lines if x.startswith("FAIL")]


class Maths(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(contrast_check.ratio((0, 0, 0), (255, 255, 255)), 21.0, places=6)

    def test_same_colour_is_1(self):
        self.assertAlmostEqual(contrast_check.ratio((120, 30, 200), (120, 30, 200)), 1.0, places=6)

    def test_known_value(self):
        # #767676 on white is the well-known 4.54:1 grey.
        r = contrast_check.ratio(contrast_check.to_rgb("#767676"), contrast_check.to_rgb("#FFFFFF"))
        self.assertAlmostEqual(r, 4.54, places=2)

    def test_short_hex(self):
        self.assertEqual(contrast_check.to_rgb("#fff"), (255, 255, 255))

    def test_alpha_and_other_forms_refused(self):
        for v in ("#FFFFFF80", "#FFF8", "rgb(0,0,0)", "red", ""):
            self.assertIsNone(contrast_check.to_rgb(v), v)


class RealFile(unittest.TestCase):
    def test_frozen_copy_passes(self):
        bad, failed = fails(REAL)
        self.assertEqual(bad, 0, failed)

    def test_live_design_file_passes(self):
        lines, bad = contrast_check.check(LIVE)
        self.assertEqual(bad, 0, [x for x in lines if x.startswith("FAIL")])

    def test_every_pair_checked_in_both_modes(self):
        lines, _ = contrast_check.check_text(REAL)
        light = [x for x in lines if x.startswith("ok   light ")]
        dark = [x for x in lines if x.startswith("ok   dark ")]
        self.assertEqual(len(light), len(dark))
        self.assertGreaterEqual(len(light), 20)


class PlantedFaults(unittest.TestCase):
    def test_planted_3_9_text_pair_fails_with_name_and_ratio(self):
        text = plant('    on-surface-muted: "#545A68"', '    on-surface-muted: "#7B7B83"')
        bad, failed = fails(text)
        self.assertGreater(bad, 0)
        self.assertTrue(any("light muted-text " in x and "3.916:1" in x and "needs 4.5:1" in x for x in failed), failed)

    def test_dark_mode_fault_fails(self):
        text = plant('    on-surface-muted: "#A3A9B6"', '    on-surface-muted: "#5A5F6A"')
        bad, failed = fails(text)
        self.assertTrue(any(x.startswith("FAIL dark muted-text") for x in failed), failed)

    def test_edge_below_3_fails(self):
        text = plant('    border: "#7C8292"', '    border: "#C4C8D0"')
        bad, failed = fails(text)
        self.assertTrue(any("control-edge" in x and "needs 3.0:1" in x for x in failed), failed)

    def test_ratio_is_not_rounded_up(self):
        # #557970 on #F6F7F9 is 4.498:1: it rounds to 4.50 but must still fail.
        text = plant('    on-surface-muted: "#545A68"', '    on-surface-muted: "#557970"')
        bad, failed = fails(text)
        self.assertTrue(any("light muted-text " in x and "4.498:1" in x for x in failed), failed)

    def test_role_with_no_dark_value_fails(self):
        text = plant('    on-warning: "#2E1A00"\n', '')
        bad, failed = fails(text)
        self.assertTrue(any("on-warning has no dark value" in x for x in failed), failed)

    def test_exempt_role_with_no_dark_value_fails(self):
        text = plant('    scrim: "#000000"\n', '')
        bad, failed = fails(text)
        self.assertTrue(any(x == "FAIL dark scrim-layer: the role scrim has no dark value" for x in failed), failed)

    def test_role_in_no_pair_fails(self):
        text = plant('    scrim: "#0B0D12"\n', '    scrim: "#0B0D12"\n    highlight: "#FFEE00"\n')
        text = plant('    scrim: "#000000"\n', '    scrim: "#000000"\n    highlight: "#665500"\n', text)
        bad, failed = fails(text)
        self.assertTrue(any("role highlight is in no contrast pair" in x for x in failed), failed)

    def test_alpha_value_fails(self):
        text = plant('    primary: "#3346D3"', '    primary: "#3346D380"')
        bad, failed = fails(text)
        self.assertTrue(any("primary" in x and "no alpha" in x for x in failed), failed)

    def test_exempt_pair_needs_reason(self):
        text = plant('exempt: a decorative line; nothing needs it to be found or used (WCAG 1.4.11)"', 'exempt"')
        bad, failed = fails(text)
        self.assertTrue(any("divider-line" in x for x in failed), failed)

    def test_pair_naming_unknown_role_fails(self):
        text = plant('  body-text: "on-surface on surface, text"', '  body-text: "on-surface on surfase, text"')
        bad, failed = fails(text)
        self.assertTrue(any("surfase" in x for x in failed), failed)

    def test_flat_colour_role_refused(self):
        text = plant("colors:\n  light:\n", 'colors:\n  brand: "#FF4F00"\n  light:\n')
        with self.assertRaises(design_md.DesignFileError):
            contrast_check.check_text(text)


class Reader(unittest.TestCase):
    def test_tab_indent_refused(self):
        with self.assertRaises(design_md.DesignFileError):
            design_md.load_text("---\ncolors:\n\tlight: x\n---\n")

    def test_list_refused(self):
        with self.assertRaises(design_md.DesignFileError):
            design_md.load_text("---\nitems:\n  a: - one\n---\n")

    def test_duplicate_key_refused(self):
        with self.assertRaises(design_md.DesignFileError):
            design_md.load_text("---\na: 1\na: 2\n---\n")

    def test_windows_line_endings_read(self):
        d = design_md.load_text(REAL.replace("\n", "\r\n"))
        self.assertEqual(d["tokens"]["colors"]["light"]["primary"], "#3346D3")

    def test_negative_value_read(self):
        d = design_md.load_text("---\nt:\n  letterSpacing: -0.01em\n---\n")
        self.assertEqual(d["tokens"]["t"]["letterSpacing"], "-0.01em")


if __name__ == "__main__":
    unittest.main()
