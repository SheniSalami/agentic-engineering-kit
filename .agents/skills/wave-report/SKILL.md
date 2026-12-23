---
name: wave-report
description: "Makes the one private page that closes every wave of a plan: '<plan name> - Wave <n>: What went down', with four coloured sections (Bottom line, What is done, What comes next, What I need from you) in ASD-STE100. Copies the template, fills it from the wave's proof, runs the page check and the phone check, and publishes it. Use when a wave of a plan closes, or for \"wave report\", \"what went down\", \"close the wave\", \"report on wave N\"."
user-invocable: true
---

# wave-report

After EVERY wave of a plan closes, the Lead makes one private page for the person. The title is exactly `<plan name> - Wave <n>: What went down`. The person reads it on a phone. The page tells the person what happened, what comes next, and what the person must do.

This is a rule, not an option. Make the page as the last step of each wave, and send the person the link.

## During the wave (before the page)

1. Keep a decisions file from the first step of the wave. Write each decision that you make without the person in it, at the time you make it, with one line of why.
2. Do not ask the person to sign in or click anything while the wave's own work is still running. Collect every sign-in, click and paste for section 4.
3. Ask the person only when the work is done. The one page holds every ask.

## The page shape (the check enforces each point it can)

1. **Four sections, in this order, each with its own background colour.** Bottom line; What is done; What comes next; What I need from you. No two sections share a background, in light mode or in dark mode. The text in each section must be easy to read in both modes.
2. **Every section heading is a full sentence.** It gives the whole point of the section, so the person can stop after the heading. "What is done" is a label, not a heading.
3. **What is done: one short line per item.** Each item is a row that the person can tap to open. The line is one sentence of 12 words or fewer. The row holds the proof and the context inside. Each row has one status word: Done, Waiting, Not tested or Failed. Nothing else sits in this section: no loose paragraphs. Put an outside check or a decisions count in a row too.
4. **What I need from you: one numbered box per action.** Each box has what to do, the exact text or command to paste in its own block, and what the person should see. Sign-ins and clicks go only here.
5. **ASD-STE100 (Simplified Technical English) everywhere.** One fact per sentence. An instruction sentence has 20 words or fewer. A description sentence has 25 words or fewer. Use common words. No file paths, IDs or code names in the prose. Name a thing the way a person would.
6. **Receipts.** File paths, IDs, versions and the decisions file go in one closed "Receipts" row at the very end. The decisions file is always in Receipts.
7. **Phone first.** It works at 390 px wide with no sideways scroll. The full paste text shows at that width (it wraps; it does not scroll).
8. **Only what is proven.** Report only what a test, a scan or a screenshot proved. Write "a guess" or "not tested" on anything else. A failed item stays on the page with the status Failed.

When a wave needs nothing from the person, section 4 still has one box: "1. Read this page and reply". Its paste block is a short reply, for example "Wave 2 report read. No changes." Its "you should see" says what happens next.

## Steps

1. **Collect the proof first.** Read the wave's test output, scan output, screenshots and the decisions file. Use the raw output, not a summary of it.
2. **Copy the template.** `template.html` in this skill is a full example (wave 1 of a real plan). Keep the markup. Replace every word.
3. **Write the four sections.** Bottom line: 2 to 4 short paragraphs. What is done: one row per job. What comes next: a numbered list of what you do next. What I need from you: one box per action, then Receipts.
4. **Run the page check** until it prints PASS:
   ```
   python3 <this skill>/scripts/check_wave_report.py <page.html> --plan "<plan name>" --wave <n>
   ```
5. **Run the phone check** and read the four screenshots yourself:
   ```
   python3 <this skill>/scripts/phone_check.py <page.html>
   ```
   It opens the page at 390 px and 1280 px, in light and dark mode. It fails when the page is wider than the screen or when any part sticks out past the edge. It needs Chrome.
6. **Publish it as a private page** with the exact title, as a private artifact when your agent can make one. Republish the same page for a new version. Never make a second page for the same wave. With no artifacts, keep the HTML file in `plans/` and tell the person where it is.
7. **Send the person the link** with one line: the bottom-line heading.

## The markup the check reads

Copy it from the template. The check fails closed: anything it cannot read is a FAIL.

| Part | Markup |
|---|---|
| Title | `<title>` and the one `<h1>` (in Bottom line) are the same text: `<plan name> - Wave <n>: What went down` |
| Sections | `<section id="bluf">`, `id="done"`, `id="next"`, `id="need"`, in this order; each has one `<h2>` (the full-sentence heading) |
| Colours | one top-level CSS rule per section, `#<id>{background:…;color:…}`; colours are hex or `var(--x)` from `:root`; `light-dark(<light>,<dark>)` gives the two modes; no section colour inside `@media` |
| Done rows | `<details>` (closed) with a `<summary>` first: `<span>the line</span><span class="status">Done</span>`, then the proof |
| Action boxes | `<div class="ask">` with `<h3>1. …</h3>`, `<p class="do">`, `<pre class="paste">`, `<p class="see">` |
| Receipts | one `<details class="receipts">` (closed), `<summary>Receipts</summary>`, the last thing on the page |
| Outside files | none: no web fonts, no outside scripts or images (the page loads nothing from other sites) |

How the check counts words: it splits each paragraph, list item, row line and heading into sentences. A sentence in an action box, or a sentence that starts with a command word (open, click, paste, run, send, sign, and so on), is an instruction: 20 words at most. Every other sentence is a description: 25 words at most. Paste blocks and Receipts are not counted, and they may hold paths. A sentence that starts with a command word outside section 4 fails as "an ask outside What I need from you".

## Files

| File | What it does |
|---|---|
| `template.html` | The page shape with real example words. Copy it for each wave. |
| `scripts/check_wave_report.py` | The page check. Python 3.9, standard library, no network. PASS or FAIL with one line per problem. |
| `scripts/self_test.py` | Proves the check: the template must PASS, and each broken copy (one or more per rule) must FAIL with its own reason. Add `--example <old page>` to also prove that a page in the old shape (rows that do not open) fails. |
| `scripts/phone_check.py` | Opens the page in Chrome at 390 px and 1280 px, light and dark; fails on sideways scroll; saves screenshots. |

## Do not

- Do not put long text on the row lines in What is done. The person taps a row for the context.
- Do not ask for a sign-in or a click before the wave's own work is done, or anywhere outside section 4.
- Do not grade the page yourself. The page check, the phone check and your own look at the screenshots are the judges.
- Do not report a thing as done when no test, scan or screenshot proved it.
