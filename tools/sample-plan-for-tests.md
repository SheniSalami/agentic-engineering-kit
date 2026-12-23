# Plan: Save a link to the reading list (a made-up plan for the page builder's tests)

Status: PLAN for Ana's yes (1 January 2027). Nothing is built.
Governing map: planning_moc.
Verification level: minimum
Maximum trigger: first-real-user (only when Ana says go: before the first real user signs in)
Board card: none
Safety tests: `python3 tests/test_safety.py`
Touched by: clients

## Bottom line

- A signed-in person pastes a link, presses Save, and sees it at the top of their reading list.
- This is wave 1 of 2. A first build has two waves at most.
- What I need from Ana: a yes, and answers to questions 2 and 3.

## Context

- Ana's words: "I just want one place for the links I mean to read."
- The app has sign-in and an empty list screen. Nothing saves yet.
- Ruled out: tags, sharing and reminders (wave 2 at the earliest).

## The flow

| # | Step | Kind | Where |
|---|---|---|---|
| 1 | The person pastes a link and presses Save | HITL | the list screen; the save waits for the press |
| 2 | The server checks the link and saves it | Code | `app/save_link.py` |
| 3 | A model writes a one-line title when the page has none | LLM | Claude Haiku, called from the server |
| 4 | The person sees the link at the top of the list | Code | `app/list_page.py` |

## Strategic assumptions

- The title comes from the page's own title tag, joined by the link's address, because most pages have one.
- The list order comes from the save time, because people read the newest first.

## Process assumptions

- IF the link is not a web address → THEN the server refuses it and says why.
- IF the same link is saved twice → THEN the list keeps one copy and moves it to the top.

## Input contract

- **Who sends it:** a signed-in person through the app.
- **Values that CAN arrive:** any text up to 2,000 characters; an empty field; the same link twice; two saves at once.
- **Values that CANNOT arrive (notes only):** a forged sign-in token; a changed runtime.

## Must-hold rules

Phase: EARLY MVP.

| # | Must-hold rule | Named tests |
|---|---|---|
| M1 | Safety: no live database writes from tests; no secret in saved records. | `tests/test_safety.py` |
| M2 | Who can see what: a person sees only their own links. | `tests/test_own_links.py` |

Notes only (not must-hold): wording, the order of the buttons.

### The answer key (written before the code)

| # | Case | Expected | Source |
|---|---|---|---|
| 1 | A person opens another person's list | Refused | M2 |
| 2 | A link saved twice | One copy, at the top | process assumption 2 |

## How it is checked

- Minimum level: a fresh checker runs the tests and clicks the list screen at phone and desktop width.

### The size record (filled after each card)

| Card | Files changed | Lines changed | Rounds to green | Bugs found later | Note |
|---|---|---|---|---|---|
| 1 | | | | | |

## Acceptance criteria (definition of done)

1. Paste a link and press Save → the link shows at the top of the list.
2. Paste "not a link" and press Save → the screen says the link is not a web address.
3. Save the same link twice → the list shows it once, at the top.
4. Sign in as a second person → their list is empty.
5. Run `python3 tests/test_safety.py` → it prints PASS.

## Questions for Ana

### 1. Approve the plan, with its input contract and must-hold rules?
Why: no build starts without them.
Pick one:
- [x] Yes
- [ ] Yes, with changes (say which in the notes)
- [ ] No

### 2. Which links can be saved?
Why: the check in step 2 depends on it.
Pick any:
- [x] Web pages (http and https)
- [ ] PDF files on the web
- [ ] Links to videos

### 3. Anything else to change?
Why: your notes go into the build team's handoff note as written.
