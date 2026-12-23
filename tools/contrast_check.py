#!/usr/bin/env python3
"""Contrast check: every colour pair in DESIGN.md, in light and in dark (WCAG 2.2 AA).

Usage:
  python3 tools/contrast_check.py [design folder or DESIGN.md]   (default: design/)

The pairs are declared once, in the data block of DESIGN.md, under "contrast-pairs":

  contrast-pairs:
    body-text: "on-surface on surface, text"     # text colour, "on", background, kind
    control-edge: "border on surface-raised, edge"
    disabled-text: "on-disabled on disabled, exempt: inactive controls (WCAG 1.4.3)"

Kinds and their minimum ratio (WCAG 2.2 AA, success criteria 1.4.3 and 1.4.11):
  text  4.5:1   normal text
  large 3:1     large text (24 px, or 18.66 px bold, and up)
  edge  3:1     control edges, focus rings and other parts you must see to use the page
  exempt        not checked; the reason after the colon is required

It FAILS, naming the pair, the mode and the ratio, when:
  - a pair is below its minimum, in light or in dark (the exact ratio is compared, never a
    rounded one);
  - a role in a pair has no value in light or in dark (an exempt pair too);
  - a colour role is in no pair (so a new role can not slip past the check);
  - a value is not a 6-digit or 3-digit hex colour (no alpha: a see-through colour has no
    fixed contrast).

Python 3.9, standard library only, no network.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_md  # noqa: E402

MINIMUM = {"text": 4.5, "large": 3.0, "edge": 3.0}
HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
PAIR_RE = re.compile(r"^\s*([a-z0-9-]+)\s+on\s+([a-z0-9-]+)\s*,\s*(text|large|edge|exempt)\s*(?::\s*(.*))?$")


def to_rgb(value):
    m = HEX_RE.match(value or "")
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    """Relative luminance, as WCAG 2.2 defines it (sRGB)."""
    out = []
    for c in rgb:
        s = c / 255.0
        out.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    r, g, b = out
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def find_design_file(arg):
    p = Path(arg)
    return p / "DESIGN.md" if p.is_dir() else p


def check(design_path):
    """Return (lines of report, number of failures)."""
    return check_text(Path(design_path).read_text(encoding="utf-8"))


def check_text(text):
    """Same as check(), from the design file's text."""
    out, bad = [], 0
    data = design_md.load_text(text)
    modes = design_md.color_modes(data["tokens"])
    pairs = data["tokens"].get("contrast-pairs")
    if not isinstance(pairs, dict) or not pairs:
        return ["FAIL: DESIGN.md has no contrast-pairs map in its data block"], 1

    roles = set(modes["light"]) | set(modes["dark"])
    for mode in ("light", "dark"):
        for role, value in sorted(modes[mode].items()):
            if to_rgb(value) is None:
                out.append("FAIL %s %s = %r: not a 6-digit or 3-digit hex colour (no alpha)" % (mode, role, value))
                bad += 1

    covered = set()
    for name, spec in pairs.items():
        m = PAIR_RE.match(spec if isinstance(spec, str) else "")
        if not m:
            out.append("FAIL pair %s: write it as '<text role> on <background role>, <text|large|edge|exempt>'" % name)
            bad += 1
            continue
        fg_role, bg_role, kind, reason = m.groups()
        covered.update([fg_role, bg_role])
        if kind == "exempt":
            # Exempt from the ratio only: its roles still need a light and a dark value.
            for mode in ("light", "dark"):
                for role in (fg_role, bg_role):
                    if modes[mode].get(role) is None:
                        out.append("FAIL %s %s: the role %s has no %s value" % (mode, name, role, mode))
                        bad += 1
            if not (reason or "").strip():
                out.append("FAIL pair %s: an exempt pair needs its reason after a colon" % name)
                bad += 1
            else:
                out.append("skip %s (%s on %s): exempt, %s" % (name, fg_role, bg_role, reason.strip()))
            continue
        need = MINIMUM[kind]
        for mode in ("light", "dark"):
            fg_v, bg_v = modes[mode].get(fg_role), modes[mode].get(bg_role)
            if fg_v is None or bg_v is None:
                missing = fg_role if fg_v is None else bg_role
                out.append("FAIL %s %s: the role %s has no %s value" % (mode, name, missing, mode))
                bad += 1
                continue
            fg, bg = to_rgb(fg_v), to_rgb(bg_v)
            if fg is None or bg is None:
                continue  # already reported above
            r = ratio(fg, bg)
            ok = r >= need
            out.append("%s %s %s (%s %s on %s %s): %.3f:1, needs %.1f:1 (%s)" % (
                "ok  " if ok else "FAIL", mode, name, fg_role, fg_v, bg_role, bg_v, r, need, kind))
            bad += 0 if ok else 1

    for role in sorted(roles - covered):
        out.append("FAIL role %s is in no contrast pair: add a pair for it, or an exempt pair with the reason" % role)
        bad += 1
    for role in sorted(covered - roles):
        out.append("FAIL a pair names the role %s, which DESIGN.md does not define" % role)
        bad += 1
    return out, bad


def main(argv):
    target = find_design_file(argv[1] if len(argv) > 1 else "design")
    if not target.exists():
        print("FAIL: no design file at %s" % target)
        return 1
    try:
        lines, bad = check(target)
    except design_md.DesignFileError as e:
        print("FAIL: %s" % e)
        return 1
    for line in lines:
        print(line)
    print("PASS: every pair meets WCAG 2.2 AA in light and dark" if not bad else "FAIL: %d problems" % bad)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
