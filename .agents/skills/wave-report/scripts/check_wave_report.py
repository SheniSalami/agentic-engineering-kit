#!/usr/bin/env python3
"""Check a wave report page against the wave-report page shape.

Usage:
  python3 check_wave_report.py <page.html> [--plan "<plan name>"] [--wave <n>]

Python 3.9, standard library only, no network. It reads one HTML file.
It prints one line per problem, "FAIL [code] where: what", then a last line:
"PASS" (exit 0) or "FAIL: <n> problems" (exit 1). A page it cannot read is a FAIL.

The markup contract it checks (the skill's SKILL.md explains each rule):
  - four <section> elements with the ids bluf, done, next, need, in this order;
  - one top-level CSS rule per section, "#<id>{background:...;color:...}",
    with colours as hex or var(--x) from :root, light-dark(<light>,<dark>) for the two modes;
  - <title> equal to the h1 in #bluf: "<plan name> - Wave <n>: What went down";
  - one h2 per section: a full sentence (6 to 25 words, no end colon);
  - #done holds only <details> rows; each <summary> is one short line with one
    <span class="status"> (Done, Waiting, Not tested or Failed);
  - #need holds numbered boxes (class "ask"), each with p.do, pre.paste and p.see;
  - one closed <details class="receipts"> at the very end; it names the decisions file;
  - sentences: at most 20 words in an instruction, 25 in a description;
  - no file path or ID outside the Receipts row and the paste blocks.
"""

import re
import sys
from html.parser import HTMLParser
from typing import Dict, List, Optional, Tuple

SECTION_IDS = ["bluf", "done", "next", "need"]
SECTION_NAMES = {"bluf": "Bottom line", "done": "What is done",
                 "next": "What comes next", "need": "What I need from you"}
STATUS_WORDS = {"Done", "Waiting", "Not tested", "Failed"}
MAX_INSTRUCTION = 20
MAX_DESCRIPTION = 25
MAX_DONE_LINE = 12
MIN_HEADING = 6
MIN_CONTRAST = 4.5
TITLE_RE = re.compile(r"^(?P<plan>\S.*?) - Wave (?P<n>\d+): What went down$")

# A sentence that starts with one of these words is an instruction (20-word limit).
# Outside "What I need from you" it is an ask in the wrong place.
IMPERATIVE = {
    "add", "approve", "check", "choose", "click", "close", "copy", "delete", "download",
    "drag", "enter", "find", "give", "go", "install", "keep", "log", "look", "make", "open",
    "paste", "pick", "press", "put", "read", "remove", "reply", "run", "save", "scroll",
    "select", "send", "sign", "start", "stop", "take", "tap", "tell", "type", "upload",
    "use", "visit", "wait", "write",
}

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
BLOCK = {"address", "article", "aside", "blockquote", "dd", "details", "div", "dl", "dt",
         "figcaption", "figure", "footer", "h1", "h2", "h3", "h4", "h5", "h6", "header",
         "li", "main", "nav", "ol", "p", "pre", "section", "summary", "table", "td", "th",
         "tr", "ul", "body", "html", "head"}
SKIP_TEXT = {"style", "script", "title", "head"}

# File paths and IDs that must stay in Receipts or in a paste block.
PATH_RES = [
    re.compile(r"(?:~|\$HOME|\$\{HOME\})/\S*"),
    re.compile(r"(?<![\w.])/(?:Users|home|private|tmp|var|opt|etc|usr|Applications|Volumes)/\S*"),
    re.compile(r"(?<![\w/])\.{1,2}/[\w.-]+"),
    re.compile(r"\b[\w.-]+/[\w.-]+(?:/[\w.-]+)*\.[A-Za-z0-9]{1,5}\b"),
    re.compile(r"\b[\w-]+\.(?:py|md|html|json|sh|ts|tsx|jsx|toml|ya?ml|txt|csv|sql|png|jpe?g|css|env)\b"),
]
ID_RES = [
    re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    re.compile(r"\b(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b"),
]
NAMED_COLOURS = {"white": "#ffffff", "black": "#000000"}


# ---------------------------------------------------------------- a small DOM

class Node:
    def __init__(self, tag: str, attrs: Dict[str, Optional[str]], parent: Optional["Node"]):
        self.tag = tag
        self.attrs = attrs
        self.parent = parent
        self.children: List[object] = []

    def classes(self) -> List[str]:
        return (self.attrs.get("class") or "").split()

    def has_class(self, name: str) -> bool:
        return name in self.classes()

    def elements(self) -> List["Node"]:
        return [c for c in self.children if isinstance(c, Node)]

    def walk(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                for n in c.walk():
                    yield n

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    def text(self, skip=None) -> str:
        out: List[str] = []
        for c in self.children:
            if isinstance(c, Node):
                if c.tag in SKIP_TEXT or (skip is not None and skip(c)):
                    continue
                out.append(c.text(skip))
                if c.tag in BLOCK or c.tag == "br":
                    out.append(" ")
            else:
                out.append(c)
        return norm("".join(out))


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root
        self.style_text: List[str] = []
        self.errors: List[str] = []

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, dict(attrs), self.cur))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is None:
            self.errors.append(f"a closing </{tag}> with no opening tag")
            return
        self.cur = n.parent if n.parent is not None else self.root

    def handle_data(self, data):
        self.cur.children.append(data)
        if self.cur.tag == "style":
            self.style_text.append(data)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def words(s: str) -> List[str]:
    return [t for t in s.split() if re.search(r"[A-Za-z0-9]", t)]


def sentences(s: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[\"“‘(]?[A-Z0-9])", s)
    return [p.strip() for p in parts if words(p)]


def first_word(s: str) -> str:
    w = words(s)
    return re.sub(r"[^A-Za-z]", "", w[0]).lower() if w else ""


# ---------------------------------------------------------------- CSS

def css_rules(css: str) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """Return (top-level rules, rules inside an at-rule) as (selector, body) pairs."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    top: List[Tuple[str, str]] = []
    nested: List[Tuple[str, str]] = []
    i, n, depth_at = 0, len(css), 0
    buf = ""
    stack: List[str] = []
    while i < n:
        ch = css[i]
        if ch == "{":
            sel = buf.strip()
            buf = ""
            if sel.startswith("@"):
                stack.append("@")
                depth_at += 1
            else:
                j = css.find("}", i)
                if j < 0:
                    raise ValueError("a CSS rule has no closing brace")
                (nested if depth_at else top).append((sel, css[i + 1:j]))
                i = j
        elif ch == "}":
            if stack:
                stack.pop()
                depth_at -= 1
            buf = ""
        else:
            buf += ch
        i += 1
    return top, nested


def decls(body: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    depth, cur = 0, ""
    parts: List[str] = []
    for ch in body:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    for p in parts:
        if ":" in p:
            k, v = p.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def split_top(s: str) -> List[str]:
    depth, cur, out = 0, "", []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def resolve(value: str, root_vars: Dict[str, str], depth: int = 0) -> str:
    if depth > 10:
        raise ValueError("a CSS variable refers to itself")

    def sub(m):
        inner = split_top(m.group(1))
        name = inner[0]
        if name in root_vars:
            return resolve(root_vars[name], root_vars, depth + 1)
        if len(inner) > 1:
            return resolve(",".join(inner[1:]), root_vars, depth + 1)
        raise ValueError(f"the CSS variable {name} is not set in :root")

    prev = None
    while prev != value:
        prev = value
        value = re.sub(r"var\(((?:[^()]|\([^()]*\))*)\)", sub, value)
    return value.strip()


def hex_colour(v: str) -> str:
    v = v.strip().lower()
    v = NAMED_COLOURS.get(v, v)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if not m:
        raise ValueError(f"'{v}' is not a hex colour")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h


def light_dark(v: str) -> Tuple[str, str]:
    v = v.strip()
    m = re.fullmatch(r"light-dark\((.*)\)", v, flags=re.S)
    if m:
        parts = split_top(m.group(1))
        if len(parts) != 2:
            raise ValueError(f"light-dark() needs two colours: {v}")
        return hex_colour(parts[0]), hex_colour(parts[1])
    c = hex_colour(v)
    return c, c


def luminance(h: str) -> float:
    def ch(x: int) -> float:
        c = x / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- the check

class Report:
    def __init__(self):
        self.problems: List[str] = []

    def fail(self, code: str, where: str, what: str):
        self.problems.append(f"FAIL [{code}] {where}: {what}")


def clip(s: str, n: int = 90) -> str:
    return s if len(s) <= n else s[: n - 3] + "..."


def check(html: str, plan: Optional[str] = None, wave: Optional[int] = None) -> List[str]:
    rep = Report()
    b = Builder()
    try:
        b.feed(html)
        b.close()
    except Exception as e:  # a page that cannot be read fails
        rep.fail("parse", "page", f"cannot read the HTML ({e})")
        return rep.problems
    for e in b.errors:
        rep.fail("parse", "page", e)
    root = b.root
    allnodes = list(root.walk())

    # Sections: present, in order, no extra ones.
    secs = [n for n in allnodes if n.tag == "section"]
    ids = [n.attrs.get("id") for n in secs]
    by_id: Dict[str, Node] = {}
    for sid in SECTION_IDS:
        found = [n for n in secs if n.attrs.get("id") == sid]
        if not found:
            rep.fail("section-missing", sid, f"no <section id=\"{sid}\"> ({SECTION_NAMES[sid]})")
        elif len(found) > 1:
            rep.fail("section-missing", sid, "the section is on the page more than once")
        else:
            by_id[sid] = found[0]
    known = [i for i in ids if i in SECTION_IDS]
    if len(by_id) == 4 and known != SECTION_IDS:
        rep.fail("section-order", "page", f"sections are {known}; the order must be {SECTION_IDS}")
    extra = [i for i in ids if i not in SECTION_IDS]
    if extra:
        rep.fail("section-extra", "page", f"sections that are not in the shape: {extra}")

    # Title and h1.
    titles = [n for n in allnodes if n.tag == "title"]
    title = norm(titles[0].text()) if titles else ""
    m = TITLE_RE.match(title)
    if not m:
        rep.fail("title", "title", f"'{title}' does not match '<plan name> - Wave <n>: What went down'")
    else:
        if plan is not None and m.group("plan") != plan:
            rep.fail("title", "title", f"plan name is '{m.group('plan')}', expected '{plan}'")
        if wave is not None and int(m.group("n")) != wave:
            rep.fail("title", "title", f"wave is {m.group('n')}, expected {wave}")
    h1s = [n for n in allnodes if n.tag == "h1"]
    if len(h1s) != 1:
        rep.fail("title", "h1", f"the page needs exactly one h1 (it has {len(h1s)})")
    else:
        if norm(h1s[0].text()) != title:
            rep.fail("title", "h1", f"h1 '{norm(h1s[0].text())}' is not the same as the title")
        if "bluf" in by_id and by_id["bluf"] not in h1s[0].ancestors():
            rep.fail("title", "h1", "the h1 must be in the Bottom line section")

    # Headings: one full-sentence h2 per section.
    for sid, sec in by_id.items():
        h2s = [n for n in sec.walk() if n.tag == "h2"]
        if len(h2s) != 1:
            rep.fail("heading", sid, f"needs exactly one h2 heading (it has {len(h2s)})")
            continue
        t = norm(h2s[0].text())
        n_words = len(words(t))
        if n_words < MIN_HEADING or t.endswith(":") or t.lower() == SECTION_NAMES[sid].lower():
            rep.fail("heading", sid, f"the heading is not a full sentence: '{t}'")
        if n_words > MAX_DESCRIPTION:
            rep.fail("heading", sid, f"the heading has {n_words} words (most is {MAX_DESCRIPTION})")

    # External resources: the page must not call any other site.
    for n in allnodes:
        for attr in ("href", "src"):
            v = n.attrs.get(attr) or ""
            if n.tag in ("link", "script", "img", "iframe", "source", "video", "audio") and \
                    re.match(r"(?:https?:)?//", v):
                rep.fail("external", n.tag, f"the page loads {clip(v, 60)}; use no outside files")
    if re.search(r"@import|url\(\s*['\"]?(?:https?:)?//", "".join(b.style_text)):
        rep.fail("external", "style", "the CSS loads an outside file")

    # Backgrounds and text colours per section.
    try:
        top, nested = css_rules("".join(b.style_text))
    except ValueError as e:
        rep.fail("background", "style", str(e))
        top, nested = [], []
    root_vars: Dict[str, str] = {}
    for sel, body in top:
        if ":root" in [s.strip() for s in sel.split(",")]:
            for k, v in decls(body).items():
                if k.startswith("--"):
                    root_vars[k] = v
    for sel, body in nested:
        for s in sel.split(","):
            s = s.strip()
            if any(s in (f"#{i}", f"section#{i}") for i in SECTION_IDS):
                d = decls(body)
                if any(k in d for k in ("background", "background-color", "color")):
                    rep.fail("background", s, "a section colour is set inside an @-rule; set it once with light-dark()")
    colours: Dict[str, Dict[str, Tuple[str, str]]] = {}
    for sid, sec in by_id.items():
        d: Dict[str, str] = {}
        for sel, body in top:
            if any(s.strip() in (f"#{sid}", f"section#{sid}") for s in sel.split(",")):
                d.update(decls(body))
        d.update(decls(sec.attrs.get("style") or ""))
        bg = d.get("background-color") or d.get("background")
        fg = d.get("color")
        if not bg or not fg:
            rep.fail("background", sid, "needs its own background and text colour in a '#%s{...}' rule" % sid)
            continue
        try:
            colours[sid] = {"bg": light_dark(resolve(bg, root_vars)),
                            "fg": light_dark(resolve(fg, root_vars))}
        except ValueError as e:
            rep.fail("background", sid, f"cannot resolve the colour ({e})")
    for mode, k in (("light", 0), ("dark", 1)):
        seen: Dict[str, str] = {}
        for sid in SECTION_IDS:
            if sid not in colours:
                continue
            c = colours[sid]["bg"][k]
            if c in seen:
                rep.fail("background-shared", sid, f"has the same {mode} background ({c}) as '{seen[c]}'")
            else:
                seen[c] = sid
            ratio = contrast(colours[sid]["bg"][k], colours[sid]["fg"][k])
            if ratio < MIN_CONTRAST:
                rep.fail("contrast", sid, f"{mode} mode text contrast is {ratio:.1f}:1 (least is {MIN_CONTRAST}:1)")

    # Receipts: one closed row, at the very end, naming the decisions file.
    receipts = [n for n in allnodes if n.tag == "details" and n.has_class("receipts")]
    if len(receipts) != 1:
        rep.fail("receipts", "page", f"needs exactly one <details class=\"receipts\"> (it has {len(receipts)})")
    else:
        r = receipts[0]
        if "open" in r.attrs:
            rep.fail("receipts", "receipts", "the Receipts row must be closed (no 'open')")
        summ = [c for c in r.elements() if c.tag == "summary"]
        if not summ or norm(summ[0].text()) != "Receipts":
            rep.fail("receipts", "receipts", "its summary must say 'Receipts'")
        if "need" in by_id and by_id["need"] not in r.ancestors():
            rep.fail("receipts", "receipts", "the Receipts row must be in the last section")
        if "decision" not in r.text().lower():
            rep.fail("receipts", "receipts", "the Receipts row must point at the decisions file")
        # Nothing with text may come after it.
        after, past = [], False
        for n in allnodes:
            if n is r:
                past = True
                continue
            if past and r not in n.ancestors() and n.tag not in SKIP_TEXT:
                for c in n.children:
                    if isinstance(c, str) and c.strip():
                        after.append(c.strip())
        if after:
            rep.fail("receipts", "receipts", f"text comes after the Receipts row: '{clip(after[0], 40)}'")

    def in_receipts(n: Node) -> bool:
        return any(a.tag == "details" and a.has_class("receipts") for a in [n] + list(n.ancestors()))

    def in_paste(n: Node) -> bool:
        return any(a.tag == "pre" and a.has_class("paste") for a in [n] + list(n.ancestors()))

    # What is done: only click-to-open rows.
    if "done" in by_id:
        done = by_id["done"]
        rows = [n for n in done.walk() if n.tag == "details"]
        if not rows:
            rep.fail("done-row", "done", "has no click-to-open rows (<details>)")
        # Closed rule: every piece of text in this section sits in the h2, the label pill
        # or a <details> row. Anything else is a row that does not open (one report per block).
        def allowed(n: Node) -> bool:
            for a in [n] + list(n.ancestors()):
                if a is done:
                    return False
                if a.tag in ("details", "h2") or (a.tag == "span" and a.has_class("tag")):
                    return True
            return False

        reported: List[Node] = []
        for n in done.walk():
            if n.tag in SKIP_TEXT or allowed(n):
                continue
            if any(isinstance(c, str) and words(c) for c in n.children):
                block = n
                while block.tag not in BLOCK and block.parent is not None and block.parent is not done:
                    block = block.parent
                if block in reported:
                    continue
                reported.append(block)
                rep.fail("done-row", "done", f"text outside a click-to-open row: '{clip(block.text(), 60)}'")
        for row in rows:
            if any(a.tag == "details" for a in row.ancestors()):
                continue
            if "open" in row.attrs:
                rep.fail("done-row", "done", "a done row is open; rows start closed")
            els = row.elements()
            if not els or els[0].tag != "summary":
                rep.fail("done-row", "done", "a done row has no <summary> line first")
                continue
            summ = els[0]
            stats = [n for n in summ.walk() if n.tag == "span" and n.has_class("status")]
            line = summ.text(skip=lambda c: c.has_class("status"))
            if len(stats) != 1 or norm(stats[0].text()) not in STATUS_WORDS:
                rep.fail("done-row", "done", f"the row '{clip(line, 50)}' needs one status: {sorted(STATUS_WORDS)}")
            if len(words(line)) > MAX_DONE_LINE:
                rep.fail("done-row", "done", f"the row line has {len(words(line))} words (most is {MAX_DONE_LINE}): '{clip(line, 60)}'")
            if len(sentences(line)) > 1:
                rep.fail("done-row", "done", f"the row line is more than one sentence: '{clip(line, 60)}'")
            body = " ".join(c.text() if isinstance(c, Node) else c for c in row.children if c is not summ)
            if not words(body):
                rep.fail("done-row", "done", f"the row '{clip(line, 50)}' opens to nothing; put the proof inside")

    # What I need from you: one numbered box per action.
    boxes: List[Node] = []
    if "need" in by_id:
        need = by_id["need"]
        boxes = [n for n in need.walk() if n.has_class("ask")
                 and not any(a.has_class("ask") for a in n.ancestors())]
        if not boxes:
            rep.fail("need-box", "need", "has no action box (class \"ask\"); see the skill for a wave with no actions")
        for n in need.walk():
            if any(a.has_class("ask") for a in [n] + list(n.ancestors())) or in_receipts(n):
                continue
            if n.tag in ("li", "h3", "pre"):
                rep.fail("need-box", "need", f"an action outside a box: '{clip(n.text(), 60)}'")
        for i, box in enumerate(boxes, 1):
            h3 = [n for n in box.walk() if n.tag == "h3"]
            t = norm(h3[0].text()) if h3 else ""
            mm = re.match(r"^(\d+)\.\s+\S", t)
            if not mm or int(mm.group(1)) != i:
                rep.fail("need-box", f"box {i}", f"needs an h3 that starts '{i}. ' (it has '{clip(t, 40)}')")
            for tag, cls, what in (("p", "do", "what to do"), ("pre", "paste", "the text to paste"),
                                   ("p", "see", "what you should see")):
                part = [n for n in box.walk() if n.tag == tag and n.has_class(cls)]
                if not part or not words(" ".join(p.text() for p in part)):
                    rep.fail("need-box", f"box {i}", f"has no {what} (<{tag} class=\"{cls}\">)")

    # Sentences, paths and IDs in every block of prose.
    def own_text(n: Node) -> str:
        out = []
        for c in n.children:
            if isinstance(c, Node):
                if c.tag in BLOCK or c.tag in SKIP_TEXT:
                    continue
                if c.tag == "span" and c.has_class("status"):
                    continue
                out.append(own_text(c))
            else:
                out.append(c)
        return norm("".join(out))

    def section_of(n: Node) -> Optional[str]:
        for a in [n] + list(n.ancestors()):
            if a.tag == "section" and a.attrs.get("id") in SECTION_IDS:
                return a.attrs.get("id")
        return None

    for n in allnodes:
        if n.tag not in BLOCK or n.tag in SKIP_TEXT:
            continue
        if in_receipts(n) or in_paste(n) or any(a.tag in SKIP_TEXT for a in n.ancestors()):
            continue
        txt = own_text(n)
        if not words(txt):
            continue
        sid = section_of(n) or "page"
        in_box = any(a.has_class("ask") for a in [n] + list(n.ancestors()))
        spans: List[Tuple[int, int]] = []
        for code, pats, what in (("path", PATH_RES, "a file path"), ("id", ID_RES, "an ID")):
            for pat in pats:
                for mm in pat.finditer(txt):
                    if any(mm.start() < e and s0 < mm.end() for s0, e in spans):
                        continue  # one report per place in the text
                    spans.append((mm.start(), mm.end()))
                    rep.fail(code, sid, f"{what} outside Receipts: '{clip(mm.group(0), 60)}'")
        if n.tag == "h1":
            continue
        for s in sentences(txt):
            fw = first_word(s)
            instruction = in_box or fw in IMPERATIVE
            limit = MAX_INSTRUCTION if instruction else MAX_DESCRIPTION
            nw = len(words(s))
            if nw > limit:
                kind = "instruction" if instruction else "description"
                rep.fail("sentence", sid, f"{nw} words in an {kind} sentence (most is {limit}): '{clip(s, 70)}'")
            if fw in IMPERATIVE and sid in ("bluf", "done", "next"):
                rep.fail("ask-outside", sid, f"an ask outside 'What I need from you': '{clip(s, 70)}'")
            if fw in IMPERATIVE and sid == "need" and not in_box:
                rep.fail("need-box", "need", f"an action outside a box: '{clip(s, 70)}'")

    return rep.problems


def main(argv: List[str]) -> int:
    args = list(argv[1:])
    plan: Optional[str] = None
    wave: Optional[int] = None
    path: Optional[str] = None
    try:
        while args:
            a = args.pop(0)
            if a == "--plan":
                plan = args.pop(0)
            elif a == "--wave":
                wave = int(args.pop(0))
            elif a.startswith("-"):
                raise ValueError(a)
            else:
                path = a
    except (IndexError, ValueError):
        path = None
    if not path:
        print(__doc__.strip().splitlines()[2])
        print("FAIL: no page given")
        return 2
    try:
        with open(path, encoding="utf-8") as f:
            html = f.read()
    except OSError as e:
        print(f"FAIL [parse] page: cannot open the file ({e})")
        print("FAIL: 1 problems")
        return 1
    problems = check(html, plan, wave)
    for p in problems:
        print(p)
    if problems:
        print(f"FAIL: {len(problems)} problems")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
