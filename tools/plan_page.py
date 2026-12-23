#!/usr/bin/env python3
"""plan_page.py: check a plan .md for the house shape and make its HTML plan page.

    python3 tools/plan_page.py plans/<plan>.md --name "<their name>"            # -> plans/<plan>.html
    python3 tools/plan_page.py plans/<plan>.md --name "<their name>" --out page.html
    python3 tools/plan_page.py plans/<plan>.md --name "<their name>" --check    # check only, write nothing

Exit 0: the page is made (or the check passed); warnings go to stderr. Exit 2: refused, with the
reason on stderr in one line that starts "plan_page: ". Standard library only, Python 3.9, no network.

The house shape (start from tools/plan_template.md): ten "## " parts in one order, and nothing else at
that level:
  Bottom line, Context, The flow, Strategic assumptions, Process assumptions, Input contract,
  Must-hold rules, How it is checked, Acceptance criteria (exactly five numbered points),
  Questions for <their name>.
A plan that builds nothing says "Kind: research" (or decision, report) on its own line and leaves out
the input contract and the must-hold rules. The shape is refused on a plan that waits for a yes
(a line "Status: PLAN ...", or no Status line at all); an approved or built plan (any other Status
line) keeps its old shape, with a warning.

The questions sit under one heading, "## Questions for <their name>", written like this:

    ### 1. Approve the plan?
    Why: one line on why it matters.
    Pick one:            (or "Pick any:"; leave it out for a free-text question)
    - [x] Recommended option (shown as recommended)
    - [ ] Other option

The page shows the questions as plain text with the recommended option marked, then ONE big notes
box (saved in the browser) and two buttons, "Run the plan" and "Changes", that copy the notes with
the matching message. The "Run the plan" message starts with the fixed prefix "RUN THE PLAN:"; the
plan-window guard (tools/hooks/plan_window_guard.py) reads that prefix. The .md stays the source of
truth; never edit the .html by hand.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import md_to_html  # noqa: E402

RUN_PREFIX = "RUN THE PLAN:"
CHANGE_PREFIX = "CHANGE THE PLAN:"
TEMPLATE = "tools/plan_template.md"
ACCEPTANCE_COUNT = 5
NOT_A_BUILD = re.compile(r"^Kind: (research|decision|report)\b", re.M)
BUILD_SECTIONS = ("Input contract", "Must-hold rules")


class Refused(Exception):
    pass


def fail(msg):
    raise Refused(msg)


def shape(name):
    """The ten parts, in order: (label, heading pattern, build plans only)."""
    return (
        ("Bottom line", r"Bottom line\b", False),
        ("Context", r"Context\b", False),
        ("The flow", r"The flow\b", False),
        ("Strategic assumptions", r"Strategic assumptions\b", False),
        ("Process assumptions", r"Process assumptions\b", False),
        ("Input contract", r"Input contract\b", True),
        ("Must-hold rules", r"Must-hold rules\b", True),
        ("How it is checked", r"How it is checked\b", False),
        ("Acceptance criteria", r"Acceptance criteria\b", False),
        ("Questions for " + name, r"Questions for .+", False),
    )


def section_body(md, head_pattern):
    m = re.search(r"^## " + head_pattern + r".*$", md, re.M)
    if not m:
        return None
    nxt = re.search(r"^## ", md[m.end():], re.M)
    return md[m.end(): m.end() + nxt.start() if nxt else len(md)]


def check_build_sections(md):
    """A build plan without an input contract and must-hold rules is not ready for a yes."""
    if NOT_A_BUILD.search(md):
        return
    for h in BUILD_SECTIONS:
        body = section_body(md, re.escape(h) + r"\b")
        if body is None:
            fail('a build plan needs the part "## %s" before it can be approved (copy it from %s; a plan '
                 'that builds nothing says "Kind: research" on its own line)' % (h, TEMPLATE))
        if not re.search(r"\w", re.sub(r"<!--.*?-->", "", body, flags=re.S)):
            fail('the part "## %s" is empty' % h)
    check_level_lines(md)


# Every build plan names its verification level, its maximum trigger, its board card, its safety tests
# and who touches it (rule A of the check rules: no "Touched by" line, no maximum check). A plan with
# no level line is refused; it is never read as "minimum" by default.
LEVEL_LINES = (
    ("Verification level", r"(minimum|maximum)"),
    ("Maximum trigger", r"[a-z0-9][a-z0-9-]* \(.+\)"),
    ("Board card", r"([A-Za-z][A-Za-z0-9]*-\d+[a-z]?|none)"),  # a split card keeps its number and gets a letter
    ("Safety tests", r"(`[^`<]+`|none \(.+\))"),  # "<" = an unfilled template
    ("Touched by", r"(clients|team only)"),
)


def check_level_lines(md):
    for name, value in LEVEL_LINES:
        lines = re.findall("^" + re.escape(name) + r":[ \t]*(.*?)[ \t]*$", md, re.M)
        if len(lines) != 1:
            fail('a build plan needs exactly one line "%s: ..." (found %d; copy it from %s)' % (name, len(lines), TEMPLATE))
        if not re.fullmatch(value, lines[0]):
            fail('the line "%s: %s" is not valid (wanted %s)' % (name, lines[0], value))


def shape_problems(md, name):
    heads = re.findall(r"^## (.+?)[ \t]*$", md, re.M)
    build = not NOT_A_BUILD.search(md)
    parts = [p for p in shape(name) if build or not p[2]]
    order = ", ".join(p[0] for p in parts)
    probs, last, known = [], -1, set()
    for label, pat, _ in parts:
        at = [i for i, h in enumerate(heads) if re.match(pat, h)]
        known.update(at)
        if not at:
            probs.append('no "## %s" part' % label)
            continue
        if len(at) > 1:
            probs.append('"## %s" appears %d times' % (label, len(at)))
        if at[0] < last:
            probs.append('"## %s" is out of order (the order is: %s)' % (label, order))
        last = max(last, at[0])
    if not build:  # a research plan may still carry the two build parts
        known.update(i for i, h in enumerate(heads) if re.match(r"(Input contract|Must-hold rules)\b", h))
    for i, h in enumerate(heads):
        if i not in known:
            probs.append('"## %s" is an extra part (a plan has exactly these parts: %s; use "###" inside a part)' % (h, order))
    body = section_body(md, r"Acceptance criteria\b")
    if body is not None:
        n = len(re.findall(r"^\d+\.\s+\S", body, re.M))
        if n != ACCEPTANCE_COUNT:
            probs.append("the acceptance criteria have %d numbered points; they need exactly %d" % (n, ACCEPTANCE_COUNT))
    return probs


def check_shape(md, name):
    probs = shape_problems(md, name)
    if not probs:
        return []
    if re.search(r"^Status:", md, re.M) and not re.search(r"^Status: PLAN\b", md, re.M):
        return ["warning (not waiting for a yes, so not refused): " + "; ".join(probs)]
    fail("the plan does not have the house shape: " + "; ".join(probs) + " (start from %s)" % TEMPLATE)


def questions_heading(md, name):
    """The one "## Questions for <name>" heading; refuse any other name or more than one."""
    found = re.findall(r"^## Questions for (.+?)[ \t]*$", md, re.M)
    if not found:
        fail('no "## Questions for %s" part; every plan needs one (write "### 1. Nothing is open." if so)' % name)
    if len(found) > 1:
        fail('"## Questions for ..." appears %d times; a plan has one' % len(found))
    if found[0] != name:
        fail('the questions heading names "%s", but --name is "%s"; they must be the same' % (found[0], name))
    return re.compile(r"^## Questions for " + re.escape(name) + r"[ \t]*$", re.M)


def parse_questions(md, name):
    m = questions_heading(md, name).search(md)
    nxt = re.search(r"^## ", md[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(md)
    qs, cur = [], None
    for line in md[m.end():end].splitlines():
        h = re.match(r"^###\s+(\d+)\.\s+(.+)$", line)
        if h:
            cur = {"id": "q" + h.group(1), "n": int(h.group(1)), "t": h.group(2).strip(), "why": "", "type": "text", "o": []}
            qs.append(cur)
            continue
        if cur is None or not line.strip():
            continue
        if line.startswith("Why:"):
            cur["why"] = line[4:].strip()
        elif line.strip() == "Pick one:":
            cur["type"] = "radio"
        elif line.strip() == "Pick any:":
            cur["type"] = "check"
        else:
            o = re.match(r"^- \[( |x|X)\]\s+(.+)$", line)
            if not o:
                fail("question %d: line not understood: %r" % (cur["n"], line))
            cur["o"].append({"v": "o%d" % (len(cur["o"]) + 1), "label": o.group(2).strip(), "rec": o.group(1) != " "})
    if not qs:
        fail("the questions part has no '### N. question' lines")
    for i, q in enumerate(qs, 1):
        if q["n"] != i:
            fail("questions must be numbered 1, 2, 3 in order (found %d at place %d)" % (q["n"], i))
        if q["type"] == "text" and q["o"]:
            fail('question %d has options but no "Pick one:" or "Pick any:" line' % q["n"])
        if q["type"] != "text" and len(q["o"]) < 2:
            fail("question %d needs at least two options" % q["n"])
        if q["type"] == "radio" and sum(o["rec"] for o in q["o"]) > 1:
            fail("question %d is pick one but has more than one [x]" % q["n"])
    return md[: m.start()] + md[end:], qs


CSS = """
.qs-intro{color:var(--mute);font-size:.9rem}
.q{border:1px solid var(--line);background:var(--panel);padding:14px 16px;margin:12px 0}
.q h3{margin:0 0 4px;font-size:1.05rem}
.q .why{color:var(--mute);font-size:.88rem;margin:0 0 8px}
.q ul{margin:0;padding-left:20px}
.q li{margin:3px 0}
.q li.is-rec{font-weight:600}
.rec{font-size:.75rem;color:var(--hl);font-weight:700;margin-left:6px;text-transform:uppercase;letter-spacing:.04em}
.q .free{color:var(--mute);font-size:.9rem;margin:0}
.pp-final{margin-top:26px;padding:18px;border:2px solid var(--ink);background:var(--panel)}
#pp-notes,#pp-out{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:10px 12px;border:1px solid var(--line);background:var(--bg);color:var(--ink);resize:vertical}
#pp-notes{min-height:420px;line-height:1.5;margin-top:10px}
#pp-out{min-height:120px;font:13px/1.5 var(--mono);margin-top:10px}
.pp button{font:inherit;font-weight:600;min-height:56px;padding:8px 14px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;font-size:1rem}
.pp button:hover{border-color:var(--hl)}
.pp button:focus-visible,.pp textarea:focus-visible{outline:2px solid var(--hl);outline-offset:2px}
.pp-btns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0 0}
.pp-btns button.run{background:var(--hl);border-color:var(--hl);color:#fff}
.pp-status{font-size:.9rem;min-height:1.4em;margin-top:8px}
.pp-saved{font-size:.85rem;color:var(--mute);margin-top:6px}
.pp-out-label{font-size:.85rem;color:var(--mute);margin:14px 0 0}
@media(max-width:640px){.pp-btns{grid-template-columns:minmax(0,1fr)}}
"""

BLOCK = """<h2 id="questions">%(heading)s</h2>
<div class="pp">
<p class="qs-intro">Read the questions, then write all your notes in the one box below. Refer to a question by its number. Where you write nothing, the recommended answer stands.</p>
<div id="pp-qs"></div>
<div class="pp-final">
<h3 style="margin:0">Your notes</h3>
<p style="margin:6px 0 0">The notes save in this browser as you type. Each button copies your notes with the matching message. Paste it into the chat where your agent wrote this plan.</p>
<textarea id="pp-notes" aria-label="Your notes on this plan" placeholder="For example:&#10;1. Yes.&#10;3. M4 yes. M5 yes, but also ...&#10;6. Keep both for now, because ..."></textarea>
<div class="pp-saved" id="pp-saved"></div>
<div class="pp-btns"><button type="button" class="run" id="pp-run">Run the plan</button><button type="button" id="pp-change">Changes</button></div>
<div class="pp-status" id="pp-status" role="status"></div>
<p class="pp-out-label">The copied message also shows here, so you can copy it by hand:</p>
<textarea id="pp-out" readonly aria-label="Copied message"></textarea>
</div>
</div>
<script type="application/json" id="pp-data">%(data)s</script>
<script>
{
const D=JSON.parse(document.getElementById('pp-data').textContent);const QS=D.questions;const KEY='plan-notes:'+D.plan;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
document.getElementById('pp-qs').innerHTML=QS.map(q=>`<div class="q"><h3>${q.n}. ${esc(q.t)}</h3>${q.why?`<p class="why">${esc(q.why)}</p>`:''}${q.o.length?`<ul>${q.o.map(o=>`<li${o.rec?' class="is-rec"':''}>${esc(o.label)}${o.rec?'<span class="rec">recommended</span>':''}</li>`).join('')}</ul>`:'<p class="free">Free text: write it in the notes box.</p>'}</div>`).join('');
const notes=document.getElementById('pp-notes');const saved=document.getElementById('pp-saved');
const load=()=>{try{return localStorage.getItem(KEY)}catch(e){return null}};
const store=v=>{try{localStorage.setItem(KEY,v);return true}catch(e){return false}};
notes.value=load()||'';
const stamp=()=>{const d=new Date();saved.textContent=store(notes.value)?'Saved '+d.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):'Not saved: this browser blocks storage. Copy your notes before you close the page.'};
if(notes.value)saved.textContent='Your saved notes are loaded.';
notes.addEventListener('input',stamp);
const recs=()=>QS.map(q=>{const r=q.o.filter(o=>o.rec).map(o=>o.label);return `${q.n}. ${q.t}\\n   Recommended: ${r.length?r.join('; '):(q.o.length?'(no recommendation)':'(free text)')}`}).join('\\n');
const body=()=>`MY NOTES:\\n${notes.value.trim()||'(no notes: take the recommended answers)'}\\n\\nTHE QUESTIONS AND THE RECOMMENDED ANSWERS:\\n${recs()}`;
const status=m=>{document.getElementById('pp-status').textContent=m};
const copy=async(text,label)=>{const out=document.getElementById('pp-out');out.value=text;let ok=false;try{await navigator.clipboard.writeText(text);ok=true}catch(e){try{out.removeAttribute('readonly');out.select();ok=document.execCommand('copy');out.setAttribute('readonly','')}catch(e2){ok=false}}status(ok?label+' copied. Paste it into the chat where your agent wrote this plan.':'Could not copy. Select the text in the lower box and copy it by hand.')};
document.getElementById('pp-run').addEventListener('click',()=>copy(`%(run)s ${D.plan}\\nRun the plan. On each question, take the recommended answer unless my notes say otherwise.\\n\\n${body()}`,'"Run the plan"'));
document.getElementById('pp-change').addEventListener('click',()=>copy(`%(change)s ${D.plan}\\nDo not run it. Change the plan to match my notes, then show me the new version.\\n\\n${body()}`,'"Changes"'));
}
</script>
"""


def read_plan(path):
    with open(path, encoding="utf-8") as fh:
        md = fh.read()
    md = md.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")  # Windows line endings
    return unicodedata.normalize("NFC", md)


def build(src, name, out=None, check_only=False):
    """Check the plan and make its page. Returns (out path or None, number of questions, warnings, size)."""
    name = unicodedata.normalize("NFC", (name or "").strip())
    if not name:
        fail('--name is empty; give the person\'s name as in "## Questions for <name>"')
    if not os.path.isfile(src):
        fail("not found: " + src)
    md = read_plan(src)
    check_build_sections(md)
    warnings = check_shape(md, name)
    body_md, qs = parse_questions(md, name)
    if check_only:
        return None, len(qs), warnings, 0
    base = os.path.basename(src)
    plan_id = os.path.splitext(base)[0] + ".html"
    stamp = "made from %s by tools/plan_page.py; do not edit by hand" % base
    page = md_to_html.render_page(body_md, None, base, stamp)
    heading = md_to_html.html.escape("Questions for " + name)
    data = json.dumps({"plan": plan_id, "questions": qs}, ensure_ascii=False).replace("</", "<\\/")
    block = BLOCK % {"data": data, "heading": heading, "run": RUN_PREFIX, "change": CHANGE_PREFIX}
    if page.count("<footer>") != 1 or page.count("</nav>") != 1 or page.count("</style>") != 1:
        fail("the HTML shell changed; update plan_page.py")
    page = page.replace("</style>", CSS + "</style>", 1)
    page = page.replace("</nav>", '<a href="#questions">%s</a></nav>' % heading, 1)
    page = page.replace("<footer>", block + "\n    <footer>", 1)
    out = out or os.path.splitext(src)[0] + ".html"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out, len(qs), warnings, len(page)


class _Args(argparse.ArgumentParser):
    def error(self, message):  # bad usage is a refusal too: exit 2, one line
        fail("usage: plan_page.py <plan.md> --name \"<their name>\" [--out <page.html>] [--check] (%s)" % message)


def main(argv=None):
    ap = _Args(prog="plan_page.py", description="Check a plan's house shape and make its HTML plan page.")
    ap.add_argument("plan", help="the plan .md (the source of truth)")
    ap.add_argument("--name", required=True, help='the person\'s name, exactly as in "## Questions for <name>"')
    ap.add_argument("--out", default=None, help="the HTML page to write (default: next to the .md)")
    ap.add_argument("--check", action="store_true", help="check only; write nothing")
    try:
        args = ap.parse_args(argv)
        out, n, warnings, size = build(args.plan, args.name, args.out, args.check)
    except Refused as e:
        print("plan_page: " + str(e), file=sys.stderr)
        return 2
    for w in warnings:
        print("plan_page: " + w, file=sys.stderr)
    if out is None:
        print("%s: the shape is right (%d questions); nothing written (--check)" % (args.plan, n))
    else:
        print("%s -> %s (%d questions, %d KB)" % (args.plan, out, n, size // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
