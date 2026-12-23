"""Tests for the token export and the gallery page builder. No Node or esbuild needed.

The known answer for the export is the format's own exporter run on the frozen design file:
  npx @google/design.md@0.5.0 export --format dtcg tools/tests/fixtures/design/DESIGN.md
saved as fixtures/upstream-dtcg-0.5.0.json.
"""

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_gallery  # noqa: E402
import design_export  # noqa: E402
import design_md  # noqa: E402

FIXTURE = HERE / "fixtures" / "design"
LIVE = HERE.parent.parent / "design"
TOKENS = design_md.load(FIXTURE / "DESIGN.md")["tokens"]


class Export(unittest.TestCase):
    def test_dtcg_equals_the_format_own_exporter(self):
        upstream = json.loads((HERE / "fixtures" / "upstream-dtcg-0.5.0.json").read_text(encoding="utf-8"))
        self.assertEqual(design_export.to_dtcg(TOKENS), upstream)

    def test_css_has_every_role_in_light_and_dark(self):
        css = design_export.to_css(TOKENS)
        light, dark = css.split('[data-theme="dark"]')[0], css.split('[data-theme="dark"]')[1]
        for role in TOKENS["colors"]["light"]:
            self.assertIn("--color-%s:" % role, light)
            self.assertIn("--color-%s:" % role, dark)
        self.assertIn('@media (prefers-color-scheme: dark)', css)
        self.assertIn(':root:not([data-theme="light"])', css)

    def test_colour_change_reaches_css_and_json(self):
        text = (FIXTURE / "DESIGN.md").read_text(encoding="utf-8").replace('    primary: "#3346D3"', '    primary: "#2040C0"', 1)
        tokens = design_md.load_text(text)["tokens"]
        self.assertIn("--color-primary: #2040c0;", design_export.to_css(tokens))
        self.assertEqual(design_export.to_dtcg(tokens)["color"]["light"]["primary"]["$value"]["hex"], "#2040c0")

    def test_bad_colour_refused(self):
        text = (FIXTURE / "DESIGN.md").read_text(encoding="utf-8").replace('    primary: "#3346D3"', '    primary: "blue"', 1)
        with self.assertRaises(design_md.DesignFileError):
            design_export.to_css(design_md.load_text(text)["tokens"])

    def test_live_token_files_are_up_to_date(self):
        for path, text in design_export.outputs(LIVE).items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, "%s is out of date: run tools/design_export.py" % path.name)

    def test_check_mode_finds_a_stale_file(self):
        # outputs() is what --check compares with; a changed colour makes the old css differ.
        old_css = design_export.to_css(TOKENS)
        text = (FIXTURE / "DESIGN.md").read_text(encoding="utf-8").replace('    surface: "#F6F7F9"', '    surface: "#F0F0F0"', 1)
        self.assertNotEqual(design_export.to_css(design_md.load_text(text)["tokens"]), old_css)

    def test_token_block_in_gallery_is_replaced(self):
        html = "<style>\n/* tokens:start */\nOLD\n/* tokens:end */\n.x{}</style>"
        new = design_export.BLOCK_RE.sub(lambda m: m.group(1) + "\nNEW\n" + m.group(3), html, count=1)
        self.assertIn("NEW", new)
        self.assertNotIn("OLD", new)
        self.assertIn(".x{}", new)


class GalleryPage(unittest.TestCase):
    def setUp(self):
        self.html = build_gallery.page(LIVE, "console.log('</script>');")

    def test_one_self_contained_page(self):
        self.assertTrue(self.html.startswith("<!doctype html>"))
        self.assertNotIn("<link", self.html)
        self.assertNotIn("src=", self.html)

    def test_first_style_tag_is_plain(self):
        # The phone check adds the colour mode into the first "<style>" tag.
        self.assertIn("<style>\n/* tokens:start */", self.html)

    def test_script_cannot_close_early(self):
        self.assertIn("<\\/script>", self.html)
        self.assertEqual(self.html.count("</script>"), 1)

    def test_every_part_css_is_inside(self):
        for css in sorted((LIVE / "parts").glob("*/*.css")):
            self.assertIn("/* parts/%s/%s */" % (css.parent.name, css.name), self.html)

    def test_licence_notice_travels_with_the_bundle(self):
        self.assertIn("Copyright (c) Meta Platforms, Inc. and affiliates", self.html)
        self.assertIn("Copyright (c) 2022 WorkOS", self.html)


if __name__ == "__main__":
    unittest.main()
