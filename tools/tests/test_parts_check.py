"""Tests for the parts check. Run: python3 -m unittest discover -s tools/tests

Each planted fault is a changed copy of a real file, held in memory (the check's overlay),
so no test writes into the design folder.
"""

import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
LIVE = TOOLS.parent / "design"
# Planted faults go into a frozen copy, so the tests survive the person's own changes.
DESIGN = Path(__file__).resolve().parent / "fixtures" / "design"
sys.path.insert(0, str(TOOLS))
import parts_check  # noqa: E402

DESIGN_MD = (DESIGN / "DESIGN.md").read_text(encoding="utf-8")


def real(rel):
    return (DESIGN / rel).read_text(encoding="utf-8")


def run(overlay):
    return parts_check.check(DESIGN, overlay)


def swap(rel, old, new):
    text = real(rel)
    assert old in text, "planted target not found in %s: %r" % (rel, old)
    return {rel: text.replace(old, new, 1)}


class RealKit(unittest.TestCase):
    def test_frozen_copy_passes(self):
        self.assertEqual(run({}), [])

    def test_live_design_folder_passes(self):
        self.assertEqual(parts_check.check(LIVE), [])

    def test_about_fifteen_parts(self):
        parts = [p for p in (DESIGN / "parts").iterdir() if p.is_dir()]
        self.assertGreaterEqual(len(parts), 15)


class RawColour(unittest.TestCase):
    def test_hex_in_css_fails_and_names_the_line(self):
        rel = "parts/button/button.css"
        o = swap(rel, "  background: var(--color-primary);\n  color: var(--color-on-primary);\n}",
                 "  background: #FF4F00;\n  color: var(--color-on-primary);\n}")
        line = real(rel).split("\n").index("  background: var(--color-primary);") + 1
        probs = run(o)
        self.assertTrue(any(p.startswith("%s:%d: raw colour" % (rel, line)) and "#FF4F00" in p for p in probs), probs)

    def test_named_colour_fails(self):
        o = swap("parts/badge/badge.css", "color: var(--color-on-accent); }", "color: red; }")
        probs = run(o)
        self.assertTrue(any("'red' in color is not a colour role" in p for p in probs), probs)

    def test_rgb_function_fails(self):
        o = swap("parts/card/card.css", "background: var(--color-surface-sunken);", "background: rgb(10, 10, 10);")
        self.assertTrue(any("raw colour" in p for p in run(o)))

    def test_var_fallback_hex_fails(self):
        o = swap("parts/card/card.css", "background: var(--color-surface-sunken);", "background: var(--color-surface-sunken, #eee);")
        self.assertTrue(any("raw colour" in p for p in run(o)))

    def test_unknown_role_fails(self):
        o = swap("parts/card/card.css", "var(--color-surface-sunken)", "var(--color-brand-orange)")
        self.assertTrue(any("brand-orange" in p and "does not define" in p for p in run(o)))

    def test_hex_in_tsx_fails(self):
        o = swap("parts/badge/badge.tsx", 'variant = "neutral"', 'variant = "neutral" /* #FF4F00 */')
        self.assertTrue(any(p.startswith("parts/badge/badge.tsx:") and "raw colour" in p for p in run(o)))

    def test_style_attribute_fails(self):
        o = swap("parts/badge/badge.tsx", "return <span {...shared} {...props} />;",
                 "return <span style={{ color: 'tomato' }} {...shared} {...props} />;")
        self.assertTrue(any("style= attribute" in p for p in run(o)))

    def test_raw_colour_in_local_variable_fails(self):
        o = swap("parts/card/card.css", "  background: var(--color-surface-raised);\n  color: var(--color-on-surface);\n  font: inherit;",
                 "  --x: #FF4F00;\n  background: var(--x);\n  color: var(--color-on-surface);\n  font: inherit;")
        probs = run(o)
        self.assertTrue(any("raw colour in '#FF4F00'" in p for p in probs), probs)
        self.assertTrue(any("not a colour role; use var(--color-<role>) only" in p for p in probs), probs)

    def test_variable_name_with_digit_fails(self):
        o = swap("parts/card/card.css", "  font: inherit;\n  text-align: start;", "  --c1: rgb(1, 2, 3);\n  font: inherit;\n  text-align: start;")
        self.assertTrue(any("raw colour" in p for p in run(o)))

    def test_any_dash_color_property_counts(self):
        o = swap("parts/card/card.css", "  text-align: start;", "  text-align: start;\n  border-inline-start-color: red;")
        self.assertTrue(any("'red' in border-inline-start-color" in p for p in run(o)))

    def test_svg_fill_colour_fails(self):
        o = swap("parts/checkbox/checkbox.tsx", 'stroke="currentColor"', 'stroke="orange"')
        self.assertTrue(any("stroke=orange" in p for p in run(o)))


class Names(unittest.TestCase):
    def test_use_word_in_name_fails(self):
        o = {"parts/kanban-card/kanban-card.css": real("parts/card/card.css"),
             "parts/kanban-card/kanban-card.tsx": real("parts/card/card.tsx")}
        probs = run(o)
        self.assertTrue(any("'kanban' is not a shape word" in p for p in probs), probs)

    def test_other_use_words_fail(self):
        for word in ("deal-row", "invoice-table", "login-button", "dashboard-panel"):
            self.assertTrue(parts_check.name_problems(word), word)

    def test_shape_names_pass(self):
        for name in ("button", "table-row", "side-panel", "big-number", "empty-state"):
            self.assertEqual(parts_check.name_problems(name), [], name)


class PartsMap(unittest.TestCase):
    def test_part_with_no_map_row_fails(self):
        o = {"parts/chip/chip.css": real("parts/badge/badge.css"),
             "parts/chip/chip.tsx": real("parts/badge/badge.tsx")}
        probs = run(o)
        self.assertTrue(any(p == "parts/chip: no row in the parts map in DESIGN.md" for p in probs), probs)

    def test_map_row_with_no_part_fails(self):
        o = {"parts/tooltip/tooltip.css": None, "parts/tooltip/tooltip.tsx": None}
        probs = run(o)
        self.assertTrue(any("the row tooltip has no folder" in p for p in probs), probs)

    def test_map_roles_drift_fails(self):
        o = swap("parts/badge/badge.css", "background: var(--color-warning);", "background: var(--color-accent);")
        probs = run(o)
        self.assertTrue(any(p.startswith("parts/badge: the parts map row and the .css disagree") for p in probs), probs)

    def test_part_with_no_components_entry_fails(self):
        o = {"DESIGN.md": DESIGN_MD.replace("  tooltip:\n", "  tooltip-base:\n", 1)}
        probs = run(o)
        self.assertTrue(any("no entry named tooltip under components" in p for p in probs), probs)


class States(unittest.TestCase):
    def test_no_focus_state_fails(self):
        css = real("parts/badge/badge.css").replace(".part-badge:focus-visible", ".part-badge:hover")
        probs = run({"parts/badge/badge.css": css})
        self.assertIn("parts/badge/badge.css: no focus state", probs)

    def test_no_error_state_fails(self):
        css = real("parts/badge/badge.css").replace('.part-badge[data-variant="error"],\n.part-badge[data-error]', '.part-badge[data-variant="error"]')
        probs = run({"parts/badge/badge.css": css})
        self.assertIn("parts/badge/badge.css: no error state", probs)

    def test_no_disabled_state_fails(self):
        css = real("parts/badge/badge.css").replace(".part-badge:disabled,\n.part-badge[data-disabled]", ".part-badge[data-off]")
        probs = run({"parts/badge/badge.css": css})
        self.assertIn("parts/badge/badge.css: no disabled state", probs)

    def test_state_in_a_comment_does_not_count(self):
        css = real("parts/badge/badge.css").replace(".part-badge:focus-visible", "/* :focus-visible */ .part-badge:hover")
        self.assertIn("parts/badge/badge.css: no focus state", run({"parts/badge/badge.css": css}))


class DarkValues(unittest.TestCase):
    def test_role_with_no_dark_value_fails(self):
        o = {"DESIGN.md": DESIGN_MD.replace('    on-warning: "#2E1A00"\n', "", 1)}
        self.assertIn("DESIGN.md: the role on-warning has no dark value (add it under colors.dark)", run(o))

    def test_flat_role_with_no_mode_fails(self):
        o = {"DESIGN.md": DESIGN_MD.replace("colors:\n  light:\n", 'colors:\n  brand: "#FF4F00"\n  light:\n', 1)}
        self.assertTrue(any("brand" in p for p in run(o)))


class Recipes(unittest.TestCase):
    def test_raw_colour_in_recipe_example_fails(self):
        o = {"recipes/examples/planted.tsx": 'export const X = () => <div className="x">#FF4F00</div>;\n'}
        self.assertTrue(any(p.startswith("recipes/examples/planted.tsx:1: raw colour") for p in run(o)))


if __name__ == "__main__":
    unittest.main()
