#!/usr/bin/env python3
"""Export DESIGN.md to the token files every part reads.

Usage:
  python3 tools/design_export.py [design folder]           (default: design/)
  python3 tools/design_export.py [design folder] --check   (FAIL when a file is out of date)

Writes, next to DESIGN.md:
  tokens.json  the W3C Design Tokens format 2025.10, the same tokens and shape as the
               format's own exporter (npx @google/design.md@0.5.0 export --format dtcg)
  tokens.css   CSS variables: --color-<role> for light and dark, --space-*, --radius-*,
               --text-<level>-*, --motion-*
and refreshes the token block inside gallery.html (between "tokens:start" and
"tokens:end"), so the gallery shows the new colours with no rebuild.

Dark mode: [data-theme="dark"] on the html element, or the system's dark setting when
no data-theme is set. [data-theme="light"] forces light.

Python 3.9, standard library only, no network.
"""

import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_md  # noqa: E402

DTCG_SCHEMA = "https://www.designtokens.org/schemas/2025.10/format.json"
DIM_RE = re.compile(r"^(-?\d*\.?\d+)(px|rem|em)?$")
BLOCK_RE = re.compile(r"(/\* tokens:start \*/)(.*?)(/\* tokens:end \*/)", re.S)
HEADER = "/* Made from DESIGN.md by tools/design_export.py. Do not edit: change DESIGN.md and run the export. */\n"


def js_round3(n):
    """Math.round(n * 1000) / 1000, as the format's own exporter rounds."""
    return math.floor(n * 1000 + 0.5) / 1000


def num(text):
    v = float(text)
    return int(v) if v.is_integer() else v


def dim(text):
    m = DIM_RE.match(str(text).strip())
    if not m:
        raise design_md.DesignFileError("%r is not a dimension such as 16px" % text)
    return {"value": num(m.group(1)), "unit": m.group(2) or ""}


def hex6(value):
    h = value.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.match(r"^[0-9a-fA-F]{6}$", h):
        raise design_md.DesignFileError("%r is not a 6-digit hex colour" % value)
    return "#" + h.lower()


def to_dtcg(tokens):
    out = {"$schema": DTCG_SCHEMA}
    if tokens.get("description") or tokens.get("name"):
        out["$description"] = tokens.get("description") or tokens.get("name")
    modes = design_md.color_modes(tokens)
    color = {"$type": "color"}
    for mode in ("light", "dark"):
        group = {}
        for role, value in modes[mode].items():
            h = hex6(value)
            rgb = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
            group[role] = {"$value": {"colorSpace": "srgb",
                                      "components": [js_round3(c / 255) for c in rgb],
                                      "hex": h}}
        color[mode] = group
    out["color"] = color
    for cat in ("spacing", "rounded"):
        if tokens.get(cat):
            g = {"$type": "dimension"}
            for k, v in tokens[cat].items():
                g[k] = {"$value": dim(v)}
            out[cat] = g
    if tokens.get("typography"):
        g = {}
        for name, t in tokens["typography"].items():
            v = {}
            if t.get("fontFamily"):
                v["fontFamily"] = t["fontFamily"]
            if t.get("fontSize"):
                v["fontSize"] = dim(t["fontSize"])
            if t.get("fontWeight"):
                v["fontWeight"] = num(t["fontWeight"])
            v["letterSpacing"] = dim(t["letterSpacing"]) if t.get("letterSpacing") else {"value": 0, "unit": "px"}
            if t.get("lineHeight"):
                lh = dim(t["lineHeight"])
                if lh["unit"] in ("", "em"):
                    v["lineHeight"] = lh["value"]
                elif lh["unit"] == "px" and v.get("fontSize", {}).get("unit") == "px":
                    v["lineHeight"] = js_round3(lh["value"] / v["fontSize"]["value"])
            g[name] = {"$type": "typography", "$value": v}
        out["typography"] = g
    return out


def css_dim(d):
    return "%s%s" % (d["value"], d["unit"])


def to_css(tokens):
    modes = design_md.color_modes(tokens)
    lines = [HEADER]

    def colour_lines(mode):
        return ["  --color-%s: %s;" % (role, hex6(v)) for role, v in modes[mode].items()]

    base = []
    for k, v in (tokens.get("spacing") or {}).items():
        base.append("  --space-%s: %s;" % (k, css_dim(dim(v))))
    for k, v in (tokens.get("rounded") or {}).items():
        base.append("  --radius-%s: %s;" % (k, css_dim(dim(v))))
    for name, t in (tokens.get("typography") or {}).items():
        if t.get("fontFamily"):
            base.append("  --text-%s-family: %s;" % (name, t["fontFamily"]))
        if t.get("fontSize"):
            base.append("  --text-%s-size: %s;" % (name, t["fontSize"]))
        if t.get("fontWeight"):
            base.append("  --text-%s-weight: %s;" % (name, t["fontWeight"]))
        if t.get("lineHeight"):
            base.append("  --text-%s-line: %s;" % (name, t["lineHeight"]))
        base.append("  --text-%s-tracking: %s;" % (name, t.get("letterSpacing") or "0"))
        if t.get("fontFeature"):
            base.append('  --text-%s-feature: "%s";' % (name, t["fontFeature"]))
    for name, m in (tokens.get("motion") or {}).items():
        base.append("  --motion-%s: %s %s;" % (name, m.get("duration", "0ms"), m.get("timingFunction", "ease")))

    lines.append(":root,\n[data-theme=\"light\"] {\n  color-scheme: light;\n" + "\n".join(colour_lines("light") + base) + "\n}\n")
    lines.append("[data-theme=\"dark\"] {\n  color-scheme: dark;\n" + "\n".join(colour_lines("dark")) + "\n}\n")
    lines.append("@media (prefers-color-scheme: dark) {\n  :root:not([data-theme=\"light\"]) {\n    color-scheme: dark;\n"
                 + "\n".join("  " + x for x in colour_lines("dark")) + "\n  }\n}\n")
    return "\n".join(lines)


def outputs(design_dir):
    design_dir = Path(design_dir)
    tokens = design_md.load(design_dir / "DESIGN.md")["tokens"]
    files = {
        design_dir / "tokens.json": json.dumps(to_dtcg(tokens), indent=2) + "\n",
        design_dir / "tokens.css": to_css(tokens),
    }
    gallery = design_dir / "gallery.html"
    if gallery.exists():
        html = gallery.read_text(encoding="utf-8")
        if BLOCK_RE.search(html):
            css = files[design_dir / "tokens.css"]
            files[gallery] = BLOCK_RE.sub(lambda m: m.group(1) + "\n" + css + m.group(3), html, count=1)
    return files


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    design_dir = Path(args[0] if args else "design")
    if design_dir.name == "DESIGN.md":
        design_dir = design_dir.parent
    try:
        files = outputs(design_dir)
    except design_md.DesignFileError as e:
        print("FAIL: %s" % e)
        return 1
    if "--check" in argv:
        stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in stale:
            print("FAIL %s is out of date: run python3 tools/design_export.py" % p.name)
        print("PASS: the token files match DESIGN.md" if not stale else "FAIL: %d files out of date" % len(stale))
        return 0 if not stale else 1
    for p, text in files.items():
        p.write_text(text, encoding="utf-8")
        print("wrote %s" % p.name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
