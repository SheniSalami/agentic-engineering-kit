#!/usr/bin/env python3
"""Read a DESIGN.md file (Google Labs DESIGN.md format, version "alpha").

The data block is the YAML front matter between the first two lines that are
exactly "---". Python 3.9 has no YAML reader, so this file reads a small, fixed
part of YAML and refuses anything else, naming the line:

  - maps only, nested by exactly 2 spaces;
  - "key: value" or "key:" (a value on the next, deeper lines);
  - a value is a bare word, a number, or a "double" or 'single' quoted string;
  - "#" starts a comment only at the start of a line or after a space.

No lists, no flow maps, no multi-line strings, no anchors. Keep DESIGN.md in
this shape and both checks can read it with the standard library alone.

Also reads the parts map: the first markdown table under "## Components".
Python 3.9, standard library only, no network.
"""

import re
from pathlib import Path

KEY_RE = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_.\-]*):(?:\s+(.*))?$")


class DesignFileError(ValueError):
    """The file is not in the shape this reader accepts."""


def split_front_matter(text):
    """Return (front matter lines with their line numbers, body text, body start line)."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        raise DesignFileError("line 1: the file must start with a line that is exactly ---")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm = [(n + 1, lines[n]) for n in range(1, i)]
            return fm, "\n".join(lines[i + 1:]), i + 2
    raise DesignFileError("the data block has no closing --- line")


def _scalar(raw, lineno):
    raw = raw.strip()
    if not raw:
        return ""
    if raw[0] in "\"'":
        q = raw[0]
        end = raw.find(q, 1)
        if end == -1:
            raise DesignFileError("line %d: a quoted value has no closing %s" % (lineno, q))
        rest = raw[end + 1:].strip()
        if rest and not rest.startswith("#"):
            raise DesignFileError("line %d: text after the closing quote" % lineno)
        return raw[1:end]
    if raw[0] in "[{|>&*!" or raw == "-" or raw.startswith("- "):
        raise DesignFileError("line %d: lists, flow maps, blocks and anchors are not read here; "
                              "write one plain value per key" % lineno)
    value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
    return value


def parse_front_matter(fm_lines):
    """Parse the fixed YAML subset into nested dicts. Values stay strings."""
    root = {}
    stack = [(-1, root)]  # (indent, dict)
    pending = None  # (indent, key, parent dict, lineno) for a "key:" with no value yet
    for lineno, line in fm_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            raise DesignFileError("line %d: use spaces, not tabs" % lineno)
        indent = len(line) - len(line.lstrip(" "))
        if indent % 2:
            raise DesignFileError("line %d: indent by 2 spaces at a time" % lineno)
        m = KEY_RE.match(stripped)
        if not m:
            raise DesignFileError("line %d: expected 'key: value', got %r" % (lineno, stripped))
        key, raw = m.group(1), m.group(2)
        if pending is not None:
            p_indent, p_key, p_parent, p_line = pending
            if indent > p_indent:
                child = {}
                p_parent[p_key] = child
                stack.append((p_indent, child))
            else:
                p_parent[p_key] = ""
            pending = None
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if not stack:
            raise DesignFileError("line %d: indent does not match any open map" % lineno)
        parent = stack[-1][1]
        if indent != stack[-1][0] + 2 and stack[-1][0] != -1:
            raise DesignFileError("line %d: indent jumps by more than 2 spaces" % lineno)
        if stack[-1][0] == -1 and indent != 0:
            raise DesignFileError("line %d: a top-level key must not be indented" % lineno)
        if key in parent:
            raise DesignFileError("line %d: the key %r is given twice" % (lineno, key))
        if raw is None or raw.strip() == "" or raw.strip().startswith("#"):
            pending = (indent, key, parent, lineno)
            parent[key] = {}
        else:
            parent[key] = _scalar(raw, lineno)
    if pending is not None:
        pending[2][pending[1]] = ""
    return root


def parse_table(body, heading="Components"):
    """Return the rows (list of dicts by header) of the first table under '## <heading>'."""
    lines = body.split("\n")
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^##\s+%s\s*$" % re.escape(heading), line.strip()):
            start = i + 1
            break
    if start is None:
        return None
    rows, header = [], None
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("## "):
            break
        if not s.startswith("|"):
            if header is not None:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.match(r"^:?-+:?$", c) for c in cells if c):
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def load(path):
    """Return a dict: tokens (parsed data block), body (markdown), parts_map (rows)."""
    return load_text(Path(path).read_text(encoding="utf-8"))


def load_text(text):
    """Same as load(), from the file's text."""
    fm, body, _ = split_front_matter(text)
    tokens = parse_front_matter(fm)
    return {"tokens": tokens, "body": body, "parts_map": parse_table(body)}


def color_modes(tokens):
    """Return {'light': {role: value}, 'dark': {role: value}} from colors.light and colors.dark."""
    colors = tokens.get("colors")
    if not isinstance(colors, dict):
        raise DesignFileError("the data block has no colors map")
    out = {}
    for mode in ("light", "dark"):
        group = colors.get(mode, {})
        if not isinstance(group, dict):
            raise DesignFileError("colors.%s must be a map of role: colour" % mode)
        out[mode] = group
    flat = [k for k, v in colors.items() if k not in ("light", "dark")]
    if flat:
        raise DesignFileError("colour roles must sit under colors.light and colors.dark, "
                              "so each one has a dark value: %s" % ", ".join(flat))
    return out
