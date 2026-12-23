"""Shared readers for the plan checks: headings, sections and markdown tables. Python 3.9."""

import re
from typing import Dict, List, Optional, Tuple

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def sections(text: str) -> List[Tuple[int, str, str]]:
    """(line number, heading text, body up to the next heading) for each heading."""
    lines = text.splitlines()
    heads = [(i, HEADING.match(line)) for i, line in enumerate(lines)]
    heads = [(i, m.group(2)) for i, m in heads if m]
    out = []
    for n, (i, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.append((i, title, "\n".join(lines[i + 1 : end])))
    return out


def find_section(text: str, pattern: str) -> Optional[Tuple[int, str, str]]:
    rx = re.compile(pattern, re.I)
    for sec in sections(text):
        if rx.search(sec[1]):
            return sec
    return None


def _cells(line: str) -> List[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def tables(text: str) -> List[List[Dict[str, str]]]:
    """Every markdown table as a list of rows; each row maps the lower-case header to its cell."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines) - 1:
        if "|" in lines[i] and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]) and "|" in lines[i + 1]:
            header = [h.lower() for h in _cells(lines[i])]
            rows = []
            j = i + 2
            while j < len(lines) and "|" in lines[j] and lines[j].strip():
                cells = _cells(lines[j])
                cells += [""] * (len(header) - len(cells))
                rows.append(dict(zip(header, cells)))
                j += 1
            out.append(rows)
            i = j
        else:
            i += 1
    return out
