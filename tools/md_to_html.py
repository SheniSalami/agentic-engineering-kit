#!/usr/bin/env python3
"""
md_to_html.py: render a plan or doc in Markdown as one standalone HTML page.

    python3 tools/md_to_html.py PLAN.md              # -> PLAN.html next to it
    python3 tools/md_to_html.py PLAN.md -o out.html

The .md stays the hand-editable source of truth; the HTML is always made again from it,
never edited by hand. plan_page.py imports render_page from this file.

Standard library only (Python 3.9), no install step, no network: the page uses the
system fonts and loads nothing from outside. It reads the Markdown that plans use:
ATX headings, paragraphs, pipe tables, fenced code, blockquote callouts, ordered and
unordered lists, "- [ ]" checkboxes, horizontal rules, and inline code, bold, italic
and links.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
from typing import List, Optional, Tuple

# ---------------------------------------------------------------------------
# Inline rendering
# ---------------------------------------------------------------------------

_CODE_SLOT = "\x00CODE%d\x00"


def _inline(text: str) -> str:
    """Escape, then apply inline markup. Code spans are extracted FIRST and put
    back LAST so their contents are never re-processed as markup."""
    spans: List[str] = []

    def stash(match: "re.Match") -> str:
        spans.append(html.escape(match.group(1)))
        return _CODE_SLOT % (len(spans) - 1)

    text = re.sub(r"`([^`]+)`", stash, text)
    text = html.escape(text)

    # [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)),
        text,
    )
    # bold before italic, or **x** eats the single-asterisk rule
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)

    for i, span in enumerate(spans):
        text = text.replace(_CODE_SLOT % i, "<code>%s</code>" % span)
    return text


def _slugify(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    clean = re.sub(r"[^a-zA-Z0-9\s-]", "", clean).strip().lower()
    return re.sub(r"[\s-]+", "-", clean) or "section"


# ---------------------------------------------------------------------------
# Block rendering
# ---------------------------------------------------------------------------


def _table(rows: List[str]) -> str:
    """GFM pipe table. rows[1] is the alignment row and is consumed, not rendered."""

    def cells(line: str) -> List[str]:
        line = line.strip()
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        return [c.strip() for c in line.split("|")]

    head = cells(rows[0])
    body = [cells(r) for r in rows[2:]]
    out = ['<div class="tablewrap"><table>', "<thead><tr>"]
    out += ["<th>%s</th>" % _inline(c) for c in head]
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>")
        # pad/trim so a ragged row cannot break the column count
        row = (row + [""] * len(head))[: len(head)]
        out += ["<td>%s</td>" % _inline(c) for c in row]
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def _is_table_start(lines: List[str], i: int) -> bool:
    return (
        "|" in lines[i]
        and i + 1 < len(lines)
        and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1] or "") is not None
        and "-" in lines[i + 1]
    )


def render_body(md: str) -> Tuple[str, List[Tuple[int, str, str]]]:
    """Return (html, toc) where toc is [(level, anchor, text)]."""
    lines = md.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    toc: List[Tuple[int, str, str]] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # fenced code
        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(buf)))
            continue

        if not stripped:
            i += 1
            continue

        # horizontal rule
        if re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", line):
            out.append("<hr>")
            i += 1
            continue

        # heading
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            text = _inline(m.group(2).rstrip("#").strip())
            anchor = _slugify(m.group(2))
            if level <= 3:
                toc.append((level, anchor, re.sub(r"<[^>]+>", "", text)))
            out.append('<h%d id="%s">%s</h%d>' % (level, anchor, text, level))
            i += 1
            continue

        # table
        if _is_table_start(lines, i):
            block = []
            while i < n and "|" in lines[i] and lines[i].strip():
                block.append(lines[i])
                i += 1
            out.append(_table(block))
            continue

        # blockquote / callout
        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            inner = " ".join(x.strip() for x in buf if x.strip())
            warn = " callout-warn" if re.search(r"⚠|WARN|Never|NON-VIOLABLE", inner) else ""
            out.append('<blockquote class="callout%s">%s</blockquote>' % (warn, _inline(inner)))
            continue

        # lists (unordered / ordered / checkbox), nested by indent, continuation-aware
        m_ul = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        m_ol = re.match(r"^(\s*)\d+[.)]\s+(.*)$", line)
        if m_ul or m_ol:
            ordered = m_ol is not None
            base = len((m_ol or m_ul).group(1).expandtabs(4))
            # Accumulate each item's RAW text (including wrapped continuation lines)
            # and run _inline once at the end. Rendering fragment-by-fragment breaks
            # any span that crosses a line break — "**bold\n  continued**" would leave
            # literal asterisks on the page.
            raw_items: List[List[str]] = []
            checks: List[Optional[bool]] = []
            levels: List[Tuple[int, str]] = []  # (indent, "ul"/"ol") per item
            while i < n:
                cur = lines[i]
                mm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", cur)
                indent = len(mm.group(1).expandtabs(4)) if mm else 0
                item_ol = bool(mm) and mm.group(2)[0].isdigit()
                # At the list's own indent only its own marker type continues it;
                # a deeper marker of either type is a nested item.
                if mm and (indent > base or (indent == base and item_ol == ordered)):
                    content = mm.group(3)
                    box = re.match(r"^\[([ xX])\]\s*(.*)$", content)
                    if box:
                        checks.append(box.group(1).lower() == "x")
                        content = box.group(2)
                    else:
                        checks.append(None)
                    raw_items.append([content])
                    levels.append((indent, "ol" if item_ol else "ul"))
                    i += 1
                elif cur.strip() and cur.startswith((" ", "\t")) and not mm and raw_items:
                    raw_items[-1].append(cur.strip())  # wrapped continuation
                    i += 1
                else:
                    break

            cls = ' class="checklist"' if any(c is not None for c in checks) else ""
            parts_out: List[str] = []
            stack: List[Tuple[int, str]] = []
            for (indent, tag), parts, checked in zip(levels, raw_items, checks):
                if not stack:
                    parts_out.append("<%s%s>" % (tag, cls))
                    stack.append((indent, tag))
                elif indent > stack[-1][0]:
                    parts_out[-1] = parts_out[-1][: -len("</li>")]  # open inside the parent item
                    parts_out.append("<%s>" % tag)
                    stack.append((indent, tag))
                else:
                    while len(stack) > 1 and indent < stack[-1][0]:
                        parts_out.append("</%s></li>" % stack.pop()[1])
                body_html = _inline(" ".join(parts))
                if checked is None:
                    parts_out.append("<li>%s</li>" % body_html)
                else:
                    parts_out.append('<li><span class="box%s"></span>%s</li>' % (" done" if checked else "", body_html))
            while stack:
                tag = stack.pop()[1]
                parts_out.append("</%s>%s" % (tag, "</li>" if stack else ""))
            out.append("".join(parts_out))
            continue

        # paragraph
        buf = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not re.match(r"^\s*(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|```|(-{3,}|\*{3,}|_{3,})\s*$)", lines[i])
            and not _is_table_start(lines, i)
        ):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(buf)))

    return "\n".join(out), toc


# ---------------------------------------------------------------------------
# Page shell: a light page, system fonts, nothing loaded from outside
# ---------------------------------------------------------------------------

CSS = """
:root{
  --bg:#F8F8F8; --panel:#FFFFFF; --panel2:#F3F3F5;
  --ink:#14151C; --ink2:#3A3B42; --mute:#5F6068; --mute2:#6E6F77;
  --line:#E2E2E6;
  --hl:#1D4ED8; --accent:#6D28D9; --orange:#B45309;
  --tint-hl:rgba(29,78,216,.07); --tint-accent:rgba(109,40,217,.05);
  --tint-orange:rgba(180,83,9,.06);
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
*{box-sizing:border-box;}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);
  font-size:19px;line-height:1.65;-webkit-font-smoothing:antialiased;}
.shell{display:grid;grid-template-columns:250px minmax(0,1fr);gap:56px;
  max-width:1180px;margin:0 auto;padding:56px 30px 110px;align-items:start;}

/* table of contents */
.toc{position:sticky;top:40px;font-size:.82rem;line-height:1.5;
  max-height:calc(100vh - 90px);overflow:auto;}
.toc .tt{font-family:var(--mono);font-size:.62rem;font-weight:700;letter-spacing:.16em;
  text-transform:uppercase;color:var(--mute2);margin:0 0 14px;
  padding-bottom:10px;border-bottom:1px solid var(--line);}
.toc a{display:block;color:var(--mute);text-decoration:none;padding:4px 0 4px 10px;
  border-left:2px solid transparent;}
.toc a:hover{color:var(--hl);border-left-color:var(--line);}
.toc a.l3{padding-left:22px;font-size:.95em;color:var(--mute2);}

main{min-width:0;}
h1{font-size:clamp(2rem,4.6vw,2.9rem);line-height:1.08;font-weight:800;
  letter-spacing:-.032em;margin:0 0 26px;text-wrap:balance;}
h2{font-size:1.6rem;line-height:1.22;font-weight:800;letter-spacing:-.02em;
  margin:60px 0 16px;padding-top:22px;border-top:1px solid var(--line);text-wrap:balance;}
h3{font-size:1.14rem;font-weight:700;margin:34px 0 10px;letter-spacing:-.008em;}
h4{font-size:1rem;font-weight:700;margin:24px 0 8px;color:var(--ink2);}
p{margin:0 0 17px;max-width:74ch;}
strong{font-weight:700;}
em{font-style:italic;}
a{color:var(--hl);text-decoration:none;border-bottom:1px solid rgba(29,78,216,.34);}
a:hover{border-bottom-color:var(--hl);}
a:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:2px;}
hr{border:0;border-top:1px solid var(--line);margin:34px 0;}

code{font-family:var(--mono);font-size:.82em;background:var(--panel2);
  padding:.13em .38em;border-radius:4px;color:var(--ink2);
  word-break:break-word;}
pre{background:var(--panel);border:1px solid var(--line);border-radius:10px;
  padding:18px 20px;overflow-x:auto;margin:0 0 20px;}
pre code{background:none;padding:0;font-size:.78rem;line-height:1.62;color:var(--ink2);}

ul,ol{margin:0 0 18px;padding-left:1.35em;max-width:74ch;}
li{margin-bottom:8px;}
li::marker{color:var(--mute2);}

/* checkboxes */
ul.checklist{list-style:none;padding-left:0;}
ul.checklist li{position:relative;padding-left:32px;}
.box{position:absolute;left:0;top:.32em;width:17px;height:17px;
  border:2px solid var(--mute2);border-radius:4px;display:block;}
.box.done{background:var(--hl);border-color:var(--hl);}
.box.done::after{content:"";position:absolute;left:4px;top:0px;width:5px;height:10px;
  border:solid #fff;border-width:0 2px 2px 0;transform:rotate(42deg);}

/* callouts */
blockquote.callout{margin:0 0 22px;padding:14px 20px;border-left:3px solid var(--accent);
  background:var(--tint-accent);border-radius:0 8px 8px 0;color:var(--ink2);
  font-size:.97rem;max-width:74ch;}
blockquote.callout-warn{border-left-color:var(--orange);background:var(--tint-orange);}

/* tables */
.tablewrap{overflow-x:auto;margin:0 0 24px;border:1px solid var(--line);
  border-radius:10px;background:var(--panel);}
table{border-collapse:collapse;width:100%;font-size:.9rem;}
th,td{text-align:left;padding:11px 15px;border-bottom:1px solid var(--line);
  vertical-align:top;overflow-wrap:anywhere;}
th{font-family:var(--mono);font-size:.64rem;font-weight:700;letter-spacing:.11em;
  text-transform:uppercase;color:var(--mute2);white-space:nowrap;
  background:var(--panel2);}
tbody tr:last-child td{border-bottom:0;}
td code{font-size:.78em;}

footer{margin-top:70px;padding-top:20px;border-top:1px solid var(--line);
  font-family:var(--mono);font-size:.68rem;letter-spacing:.05em;color:var(--mute2);
  display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;}

@media(max-width:900px){
  .shell{grid-template-columns:1fr;gap:0;padding:36px 22px 80px;}
  .toc{position:static;max-height:none;margin-bottom:36px;}
}
@media print{
  .toc{display:none;} .shell{grid-template-columns:1fr;} body{font-size:11pt;}
  h2{page-break-after:avoid;} pre,table{page-break-inside:avoid;}
}
"""

SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>%(css)s</style>
</head>
<body>
<div class="shell">
  <nav class="toc"><p class="tt">Contents</p>%(toc)s</nav>
  <main>%(body)s
    <footer><span>%(source)s</span><span>%(stamp)s</span></footer>
  </main>
</div>
</body>
</html>
"""


def render_page(md: str, title: Optional[str], source: str, stamp: str) -> str:
    body, toc = render_body(md)
    if not title:
        m = re.search(r"^#\s+(.*)$", md, re.MULTILINE)
        title = re.sub(r"[*`]", "", m.group(1)).strip() if m else os.path.basename(source)
    links = "".join(
        '<a href="#%s"%s>%s</a>' % (a, ' class="l3"' if lv >= 3 else "", html.escape(t)) for lv, a, t in toc if lv >= 2
    )
    return SHELL % {
        "title": html.escape(title),
        "css": CSS,
        "toc": links or "<p style='color:var(--mute2)'>—</p>",
        "body": body,
        "source": html.escape(source),
        "stamp": html.escape(stamp),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a Markdown doc as a standalone HTML page.")
    ap.add_argument("markdown", help="path to the .md source of truth")
    ap.add_argument("-o", "--output", default=None, help="output .html (default: next to the .md)")
    ap.add_argument("--title", default=None, help="page title (default: the first H1)")
    args = ap.parse_args()

    src = os.path.abspath(args.markdown)
    if not os.path.isfile(src):
        print("not found: %s" % args.markdown, file=sys.stderr)
        return 1
    with open(src, "r", encoding="utf-8") as fh:
        md = fh.read()

    out = os.path.abspath(args.output) if args.output else os.path.splitext(src)[0] + ".html"
    stamp = "made from %s; do not edit by hand" % os.path.basename(src)
    page = render_page(md, args.title, os.path.basename(src), stamp)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)

    print("%s -> %s (%d KB)" % (args.markdown, os.path.basename(out), len(page) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
