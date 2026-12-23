# Plan: <the feature, in plain words>

Status: PLAN for <their name>'s yes (<date>). Nothing is built.
Governing map: <the map in context-management/moc/ this plan follows>.
Verification level: minimum
Maximum trigger: first-real-user (only when <their name> says go: before the first real user signs in)
Board card: <CARD-n, or none>
Safety tests: `<the command that runs this plan's safety tests>`
Touched by: <clients, or team only: see rule A of the check rules>

<!-- The house shape: ten parts in this order, and no other "## " part: Bottom line, Context, The flow,
Strategic assumptions, Process assumptions, Input contract, Must-hold rules (with the answer key),
How it is checked (with the size record), Acceptance criteria (exactly 5), Questions for <their name>.
Use "###" for anything inside a part. A plan that builds nothing writes "Kind: research" (or decision,
report) on its own line and leaves out the input contract and the must-hold rules.
Make the page with: python3 tools/plan_page.py plans/<plan>.md --name "<their name>" -->

<!-- Waves: a person's FIRST build with this kit has two waves at most. Plan wave 1 in detail and
wave 2 in outline; plan wave 2 in detail after wave 1 teaches you. -->

## Bottom line

- <What the person can do when this is built, and who notices. 3 to 6 bullets.>
- <Which wave this is. A first build has two waves at most.>
- <What I need from <their name>.>

## Context

- <Their words, the facts from the code and the data, what was ruled out.>

## The flow

How the finished feature works when it runs, step by step: from the person's first action to what they see at the end. Not the team's next steps, builds or checks (those go in "How it is checked"). Each row is one step. "Code" means a script does it the same way every time. "LLM" means a model decides. "HITL" means it waits for a person.

| # | Step | Kind | Where |
|---|---|---|---|
| 1 | <the person does X (for example: presses Invite)> | HITL | <the screen, and who waits> |
| 2 | <the server checks or saves Y> | Code | <the .py file or route that does it> |
| 3 | <a model reads or judges Z> | LLM | <the model, and where the call runs> |
| 4 | <the person sees the result> | Code | <the file that draws the screen> |

## Strategic assumptions

- <What> comes from <source>, joined by <how the parts join>, because <reason>.

## Process assumptions

- IF <event> → THEN <what the code does>.

## Input contract

What can really reach this feature. A checker finding that needs input outside this list is a note, unless it touches a must-hold rule; then the lead decides.

- **Who sends it:** <a signed-in person through the app; another system's JSON; a server key; a webhook>.
- **Values that CAN arrive:** <any JSON string, wrong case, missing fields, extra fields, two requests at once, up to N entries>.
- **Values that CANNOT arrive (notes only):** <program objects, a changed runtime, hand-edited files, a forged token, direct database-owner SQL>.

## Must-hold rules

Phase: EARLY MVP. The default must-hold list is safety and who can see what. Each rule below has a named test seen to fail first, and a fixed set of planted faults caught at 9 of 10 or better. Everything else gets notes only.

| # | Must-hold rule | Named tests (fixed planted-fault set: at least one per rule) |
|---|---|---|
| M1 | Safety: never <their name>'s running copy, never real keys outside the deploy step, no live database writes from tests, no secret in saved records. | <tests> |
| M2 | Who can see what: <the access rule this feature touches>. | <tests> |

Notes only (not must-hold): <the rest: wording, explanation text, lists>.

### The answer key (written before the code)

| # | Case | Expected | Source |
|---|---|---|---|

## How it is checked

- <The checks at this plan's verification level, and the outside judge for each. Never grade your own work.>

### Board checks (only if you keep a board; else leave this part out)

| Stage | Check | At this level | When |
|---|---|---|---|
| <stage> | <check> | <runs: what / waived: why> | <now, after each card, wave end> |

### The size record (filled after each card)

| Card | Files changed | Lines changed | Rounds to green | Bugs found later | Note |
|---|---|---|---|---|---|

## Acceptance criteria (definition of done)

Exactly five. Each one is a thing <their name> can run or click, with what they should see.

1. <command or click> → <what they see>
2. <command or click> → <what they see>
3. <command or click> → <what they see>
4. <command or click> → <what they see>
5. <command or click> → <what they see>

<!-- The page shows the questions as plain text with the recommended option marked, then one big
notes box (saved in the browser) and two buttons: "Run the plan" and "Changes". -->

## Questions for <their name>

### 1. Approve the plan, with its input contract and must-hold rules?
Why: no build starts without them.
Pick one:
- [x] Yes
- [ ] Yes, with changes (say which in the notes)
- [ ] No
