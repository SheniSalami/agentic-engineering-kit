#!/usr/bin/env python3
"""Parts check: the design kit's parts use only the roles in DESIGN.md, and stay generic.

Usage:
  python3 tools/parts_check.py [design folder]     (default: design/)

Reads <design>/DESIGN.md, every part in <design>/parts/<name>/ (a .tsx and a .css file)
and every file in <design>/recipes/ and <design>/gallery/. It FAILS, naming the file and the line, when:

  1. A colour is not a role. In a colour property of a .css file (color, background,
     border, outline, box-shadow, fill, stroke and the rest) only these may appear:
     var(--color-<role>), color-mix() of roles, and plain keywords such as transparent,
     currentColor, none, solid or a length. Anything else fails: #FF4F00, rgb(), red, or
     any other variable. Any property whose name ends in -color counts as a colour
     property. No declaration anywhere, a custom property included, may hold a raw colour.
     A .tsx file may hold no colour value at all, no style= attribute (style lives in
     the .css file, where this check reads it), and fill/stroke only as currentColor or
     none. Every var(--color-<role>) must name a role that DESIGN.md defines.
  2. A part's name implies a use. A name is made of words from SHAPE_WORDS only (what a
     part looks like, never what it is for). "kanban-card" fails on "kanban".
  3. A part has no row in the parts map (the table under "## Components" in DESIGN.md),
     a row has no part, the row's colour roles differ from the roles the part's .css
     uses, or the part has no entry in the data block's components.
  4. A part has no focus, error or disabled state in its .css (:focus-visible; an
     [aria-invalid="true"] or [data-error] rule; a :disabled, [data-disabled] or
     [aria-disabled="true"] rule).
  5. A colour role has no dark value (or no light value).

Python 3.9, standard library only, no network.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_md  # noqa: E402

# Words a part name may use: each says a shape or a layout, never a use. To add a new
# generic part with a new word, add the word here on purpose, with the part's map row.
SHAPE_WORDS = {
    "button", "text", "field", "dropdown", "select", "checkbox", "switch", "tabs", "tab",
    "card", "table", "row", "column", "heading", "side", "panel", "badge", "empty", "state",
    "big", "number", "tooltip", "list", "item", "icon", "menu", "dialog", "avatar", "progress",
    "bar", "toast", "stack", "grid", "divider", "radio", "group", "slider", "chip", "banner",
    "toolbar", "breadcrumb", "pagination", "skeleton", "spinner", "image", "link", "label",
    "area", "box", "split", "sheet", "popover", "accordion", "tree", "step", "steps", "rail",
}

COLOUR_PROPS = {
    "color", "background", "background-color", "background-image", "border", "border-color",
    "border-top", "border-right", "border-bottom", "border-left", "border-block",
    "border-inline", "border-block-start", "border-block-end", "border-inline-start",
    "border-inline-end", "border-top-color", "border-right-color", "border-bottom-color",
    "border-left-color", "outline", "outline-color", "box-shadow", "text-shadow", "fill",
    "stroke", "caret-color", "accent-color", "text-decoration", "text-decoration-color",
    "column-rule", "column-rule-color", "scrollbar-color", "-webkit-text-fill-color",
    "stop-color", "flood-color", "lighting-color",
}
# Plain words a colour property may hold besides roles. Anything else is refused.
KEYWORDS = {
    "transparent", "currentcolor", "inherit", "initial", "unset", "revert", "none", "solid",
    "dashed", "dotted", "double", "inset", "thin", "medium", "thick", "auto", "underline",
    "color-mix", "in", "srgb", "oklab", "hidden",
}
COLOUR_FUNCS = re.compile(r"\b(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(", re.I)
HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
ROLE_VAR = re.compile(r"var\(\s*--color-([a-z0-9-]+)\s*\)")
LENGTH = re.compile(r"^-?\d*\.?\d+(px|rem|em|%|ch|vh|vw|ms|s)?$")
STATES = {
    "focus": re.compile(r":focus-visible|:focus-within"),
    "error": re.compile(r"\[aria-invalid=\"true\"\]|\[data-error\]"),
    "disabled": re.compile(r":disabled|\[data-disabled\]|\[aria-disabled=\"true\"\]"),
}


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)


def is_colour_prop(prop):
    return prop in COLOUR_PROPS or prop.endswith("-color")


def css_problems(path, text, roles):
    """Return (problems, roles used)."""
    probs, used = [], set()
    clean = strip_comments(text)
    for n, line in enumerate(clean.split("\n"), 1):
        for m in re.finditer(r"(--?[a-zA-Z0-9_-]+|[a-zA-Z][a-zA-Z0-9_-]*)\s*:\s*([^;{}]+)", line):
            prop, value = m.group(1).lower(), m.group(2).strip()
            # Every declaration, a custom property too, is refused when it holds a colour value.
            if HEX.search(value) or COLOUR_FUNCS.search(value):
                probs.append("%s:%d: raw colour in %r; use var(--color-<role>)" % (path, n, value))
                continue
            for r in ROLE_VAR.findall(value):
                used.add(r)
                if r not in roles:
                    probs.append("%s:%d: var(--color-%s) names a role DESIGN.md does not define" % (path, n, r))
            if not is_colour_prop(prop):
                continue
            # In a colour property the only variable allowed is a role: var(--color-<role>).
            rest = ROLE_VAR.sub(" ", value)
            if "var(" in rest:
                probs.append("%s:%d: %s uses a variable that is not a colour role; use var(--color-<role>) only" % (path, n, prop))
                continue
            for word in re.split(r"[\s,()]+", rest):
                if not word or LENGTH.match(word) or word.lower() in KEYWORDS:
                    continue
                probs.append("%s:%d: %r in %s is not a colour role; use var(--color-<role>)" % (path, n, word, prop))
    return probs, used


def tsx_problems(path, text):
    probs = []
    for n, line in enumerate(text.split("\n"), 1):
        if HEX.search(line) or COLOUR_FUNCS.search(line):
            probs.append("%s:%d: raw colour; parts take colour from their .css file through roles" % (path, n))
        if re.search(r"\bstyle\s*=\s*\{", line):
            probs.append("%s:%d: style= attribute; put the style in the part's .css file" % (path, n))
        for m in re.finditer(r"\b(fill|stroke|color|stopColor|floodColor)\s*=\s*[\"{]\s*[\"']?([^\"'}\s]+)", line):
            if m.group(2) not in ("currentColor", "none"):
                probs.append("%s:%d: %s=%s; use currentColor or none" % (path, n, m.group(1), m.group(2)))
    return probs


def name_problems(name):
    bad = [w for w in name.split("-") if w not in SHAPE_WORDS]
    return ["part name %r: %s not a shape word; a part's name says what it looks like, "
            "never what it is for (see SHAPE_WORDS)" % (name, ", ".join(repr(w) for w in bad) + (" is" if len(bad) == 1 else " are"))] if bad else []


def split_roles(cell):
    return {r.strip() for r in re.split(r"[,\s]+", cell or "") if r.strip()}


class Tree:
    """The design folder, with optional in-memory changes (used by the tests to plant faults).

    overlay maps a path inside the design folder ("parts/button/button.css") to new text,
    or to None for a file that is gone."""

    def __init__(self, root, overlay=None):
        self.root = Path(root)
        self.overlay = dict(overlay or {})

    def files(self):
        found = {p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()}
        found |= {k for k, v in self.overlay.items() if v is not None}
        return sorted(f for f in found if self.overlay.get(f, "") is not None)

    def read(self, rel):
        if rel in self.overlay:
            return self.overlay[rel]
        p = self.root / rel
        return p.read_text(encoding="utf-8") if p.is_file() else None


def check(design_dir, overlay=None):
    tree = Tree(design_dir, overlay)
    out = []
    text = tree.read("DESIGN.md")
    if text is None:
        return ["no DESIGN.md"]
    data = design_md.load_text(text)
    colors = data["tokens"].get("colors")
    if not isinstance(colors, dict):
        return ["DESIGN.md: no colors map"]
    try:
        modes = design_md.color_modes(data["tokens"])
    except design_md.DesignFileError as e:
        return ["DESIGN.md: %s" % e]
    light, dark = set(modes["light"]), set(modes["dark"])
    for r in sorted(light - dark):
        out.append("DESIGN.md: the role %s has no dark value (add it under colors.dark)" % r)
    for r in sorted(dark - light):
        out.append("DESIGN.md: the role %s has no light value (add it under colors.light)" % r)
    roles = light | dark

    rows = data["parts_map"] or []
    if not rows:
        out.append("DESIGN.md: no parts map (a table under '## Components')")
    by_part = {}
    for row in rows:
        name = (row.get("part") or "").strip().strip("`")
        if name in by_part:
            out.append("DESIGN.md parts map: the part %s has two rows" % name)
        by_part[name] = row
        unknown = split_roles(row.get("colour roles")) - roles
        if unknown:
            out.append("DESIGN.md parts map: the row %s names roles DESIGN.md does not define: %s" % (name, ", ".join(sorted(unknown))))

    comps = data["tokens"].get("components") or {}
    files = tree.files()
    parts = sorted({f.split("/")[1] for f in files if f.startswith("parts/") and f.count("/") >= 2})
    if not parts:
        out.append("no parts in parts/")
    for name in parts:
        rel = "parts/%s" % name
        out.extend(name_problems(name))
        css = tree.read("%s/%s.css" % (rel, name))
        tsx = tree.read("%s/%s.tsx" % (rel, name))
        if css is None or tsx is None:
            out.append("%s: needs %s.tsx and %s.css" % (rel, name, name))
            continue
        probs, used = css_problems("%s/%s.css" % (rel, name), css, roles)
        out.extend(probs)
        out.extend(tsx_problems("%s/%s.tsx" % (rel, name), tsx))
        clean = strip_comments(css)
        for state, rx in STATES.items():
            if not rx.search(clean):
                out.append("%s/%s.css: no %s state" % (rel, name, state))
        if name not in by_part:
            out.append("%s: no row in the parts map in DESIGN.md" % rel)
        else:
            listed = split_roles(by_part[name].get("colour roles"))
            if listed != used:
                missing, extra = sorted(used - listed), sorted(listed - used)
                out.append("%s: the parts map row and the .css disagree on colour roles (in the .css only: %s; in the row only: %s)"
                           % (rel, ", ".join(missing) or "none", ", ".join(extra) or "none"))
        if name not in comps:
            out.append("%s: no entry named %s under components in the data block" % (rel, name))
    for name in sorted(set(by_part) - set(parts)):
        out.append("DESIGN.md parts map: the row %s has no folder parts/%s" % (name, name))
    for comp in sorted(comps):
        if not any(comp == p or comp.startswith(p + "-") for p in parts):
            out.append("DESIGN.md components: %s belongs to no part" % comp)

    for f in files:
        if not f.startswith(("recipes/", "gallery/")):
            continue
        if f.endswith((".tsx", ".ts")):
            out.extend(tsx_problems(f, tree.read(f)))
        elif f.endswith(".css"):
            out.extend(css_problems(f, tree.read(f), roles)[0])
    return out


def main(argv):
    design_dir = Path(argv[1] if len(argv) > 1 else "design")
    if design_dir.name == "DESIGN.md":
        design_dir = design_dir.parent
    if not (design_dir / "DESIGN.md").exists():
        print("FAIL: no DESIGN.md in %s" % design_dir)
        return 1
    try:
        problems = check(design_dir)
    except design_md.DesignFileError as e:
        print("FAIL: DESIGN.md: %s" % e)
        return 1
    for p in problems:
        print("FAIL " + p)
    n = len([p for p in (design_dir / "parts").iterdir() if p.is_dir()]) if (design_dir / "parts").is_dir() else 0
    print("PASS: %d parts, every colour a role, every part in the map with its states" % n if not problems
          else "FAIL: %d problems" % len(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
