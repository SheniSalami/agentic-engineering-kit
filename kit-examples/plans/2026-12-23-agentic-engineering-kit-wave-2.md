# Plan: Agentic Engineering Kit, wave 2: the parts (rules, skills, hooks, plan builder, checks, notes, design kit)

> Kit copy: private names in the author's original are replaced with plain descriptions. The plan is otherwise unchanged.

Status: APPROVED by Sheni (23 December 2026): RUN THE PLAN, every recommended answer, no notes. Also on 23 Dec: pointer skills in place of full copies. Wave 2 was built on 23 December 2026; all five acceptance criteria pass (see the size record).
Governing map: planning_moc (the plan's shape) and verification_moc (rules A to J, made general for the kit).
Verification level: minimum
Maximum trigger: never (team only: the kit is a tool; no pilot user's request or data goes through it)
Board card: none
Safety tests: `python3 scan_private.py KIT_FOLDER --all-history && gitleaks detect`
Touched by: team only

## Bottom line

- After wave 2, the kit holds your working system: the shared rules file, eight skills (two are new: handoff, and wave-report), the key guard, the plan builder, the check rules A to J and 66 seeded notes. The installer and the starter app come in wave 3.
- A person who opens the kit in Claude Code or Codex sees the same rules and the same eight skills. Wave 1 proved how each tool reads them.
- The agent team gets one mode per app, from the wave 1 proof. In the Claude app, the lead suggests tasks and the person clicks to start them. In Codex, the lead starts its own helpers. On the $18 plan, one agent works alone.
- Two parts are not yours to copy as they are. The design kit you have is your private client kit. The verification skill was written by another person under an open licence. Questions 2 and 3 decide what to do.
- What I need from you: a yes, and answers to questions 2 to 5. Each one has my recommended answer marked.

## Context

Your words:
- "My current version of a plan is the go-to version of a plan, and I've iterated on it for the past 12 months, so we are not leaving its shape." (18 Dec)
- "As long as everything is geared towards agents.md as opposed to Claude.md, or agents files as opposed to Claude files, that's what's ideal." (18 Dec)
- "We will not have any data that links back to what we're doing with [the client app] at all." (18 Dec)
- On 23 Dec you dropped Grok, Pi and Hermes from testing for now.
- On the design kit (23 Dec): "all of these things ARE the components, and brought together, the AI should be able to put together whatever app they'd want." A kanban is only "a table with cards for columns" (the Generic Parts Technique). The parts map to the primary, secondary and accent colours in a page like your BRAND.md.
- Research on expert practice (23 Dec, primary sources: Atomic Design, Adobe Spectrum, shadcn/ui, Material and Android colour roles, GitHub Primer, the W3C token format, Google's DESIGN.md, Storybook, Figma). Experts do the same: small parts, colours named by role, parts that use only role tokens, one design file for agents. They also do six things more. Every colour is a pair: a background and the text on it, and a script checks each pair for contrast (WCAG 2.2 AA: 4.5 to 1 for normal text, 3 to 1 for large text and control edges). The values sit in a data block, with the advice in prose under it. One part has variants, not many parts. Each recipe has one small working example. Parts have focus, error and disabled states and a dark value. The judge compares a run with the design file against a run without it. You said on 23 Dec that all six are worth doing, and that the contrast check matters most.
- On 23 Dec you asked for a handoff skill and the trigger that starts it (reported by the window that builds it in the brain repo). That window delivers it tested; this team scans it before it goes in.
- On 23 Dec you asked that a "What went down" page closes every wave, as a rule in the client app, the brain repo and the kit. A team member built it as the wave-report skill: a template, a page check (self-test: 34 broken copies each fail), and a phone check at 390 px and 1280 px. The private-data scan has 0 hits.

Wave 1 results (from tests, 22 and 23 Dec):
- Claude Code reads AGENTS.md. It does not see the shared skills folder. It sees a skill once a copy is in its own skills folder. The same result came 3 times out of 3.
- Codex reads AGENTS.md and the shared skills folder directly, 3 times out of 3.
- In the Claude app, the lead suggested two tasks, the person started each one, each session named its lead, and the lead got both answers back.
- In the ChatGPT app, Codex started two helpers itself and reported both answers.
- Grok's docs say it reads AGENTS.md, and its project skills sit in its own skills folder. This is not tested yet.
- The private-data scan has 512 names, built from the raw sources. It passes on the kit, and it failed on every fault that was planted in a test copy.

Facts from the raw sources (counted on 23 Dec):
- The parts to carry over from the client app's main branch: the zettel skill (4 files, 896 lines), the agent-team skill (5 files, 365 lines), the verification skill (6 files, 207 lines), write-plan (1 file, 49 lines), the maximum-round guard hook (3 files, 195 lines), the plan tools (5 files, 1,122 lines) and the rules A to J (28 lines). That is 24 files and 2,862 lines.
- be-ambitious is your own skill (2 files, 72 lines in the skill file).
- The 66 picked notes are listed in our 18 Dec talk (a copy of the list is kept with the private sources). By file name, 57 of the 66 match a note in your brain or the client app. A person must find the other 9 by hand, because their titles were written shorter.
- The verification skill was written by Lauren Tan (MIT licence, 4 Dec 2026 version). Its source file says so.
- Your design kit (your private client kit) is your company's own work. Its notice says the client agreements cover each copy. Its own extraction brief says it "stays private".
- Your tools guide is on a public page, with a version for agents.

Ruled out:
- A copy of the client app repo, or of its history.
- Skills that you did not write and do not use.
- Copies of the raw source files (your answer 3 on 22 Dec: "source kept by the author, not public").

## The flow

How the finished parts work for a person after the install (wave 3 adds the installer in front of step 1).

| # | Step | Kind | Where |
|---|---|---|---|
| 1 | The person opens the kit folder in Claude Code or Codex | HITL | their agent, on their computer |
| 2 | The agent loads the shared rules file, and Claude loads it through the one-line CLAUDE.md | Code | the agent's own start-up code reads AGENTS.md and CLAUDE.md (no kit script) |
| 3 | The agent lists the eight skills: from the shared skills folder (Codex), or from a small pointer skill in its own folder that names the skill, gives its description and says "read the shared file and follow it" (Claude; Grok's docs say it reads Claude's folder too, not tested) | Code | tools/pointer_skills.py makes and checks the pointers; .agents/skills/, .claude/skills/ |
| 4 | The person asks for a plan, and the agent follows the write-plan skill: the 10 parts, five acceptance criteria, "Questions for <their name>" | LLM | the person's model (Claude or GPT) in their own agent, on their computer, following write-plan |
| 5 | The page builder checks the plan's shape and makes the plan page, or refuses a plan with a missing or extra part | Code | tools/plan_page.py |
| 6 | The person says yes, and the agent writes the handoff note and asks for a fresh window | HITL | the write-plan skill |
| 7 | The agent team opens in the mode for this app: suggested tasks that the person starts (Claude app), helpers that the lead starts (Codex), or one agent ($18 plan) | LLM | the person's model (Claude or GPT) in their own agent, on their computer, following the agent-team skill |
| 8 | Before each commit, the key guard reads the staged changes and refuses a commit that holds a key | Code | tools/hooks/key_guard.py, run by the git pre-commit hook |
| 9 | Before a maximum round, the guard refuses a card that has no "Touched by" line | Code | tools/hooks/max_round_guard.py, run by the Claude hook or as a plain script |
| 10 | A fresh window checks each card at the minimum level, following the check rules A to J and the verification skill | LLM | the person's model (Claude or GPT) in a fresh window of the same agent, on their computer |
| 11 | At the end of a turn that changed work, the handoff check looks at the window's handoff note: if it is old, it asks once for an update. It never loops, and it does nothing in a headless run | Code | the handoff skill's scripts/handoff_nudge.py, run by the Claude end-of-turn hook |
| 12 | When a wave of a plan closes, the agent makes one page "<plan name> - Wave <n>: What went down" with four coloured sections, and the page check refuses one that breaks the shape | Code | the wave-report skill's scripts/check_wave_report.py and scripts/phone_check.py |
| 13 | Each lesson goes into the notes folder as a new note, and the zettel checker refuses a note without its trust mark | Code | the zettel skill's zettel.py checker |

## Strategic assumptions

- The skill folders for each tool come from the shared skills folder, joined by one small pointer skill per skill in Claude's folder (its name, its description, and "read the shared file and follow it"), because wave 1 showed that Claude needs a file in its own folder, and a test on 23 Dec showed that a pointer skill works and an @ line in a skill file does not. You picked pointer skills on 23 Dec; this replaces full copies (your answer 7 of 22 Dec). Pointers are plain text, so they work on Windows too.
- The agent team modes come from the coding plan answer and the app, joined by what each app proved in wave 1, because the Claude app needs a person's click and Codex does not.
- The seeded notes come from the 66 picked notes, joined by the trust marks and a credit line, because 5 of the 19 notes read so far credit outside work.
- The design kit's parts come from the Generic Parts Technique (no part's name implies a use), joined by one colour role per part in the kit's BRAND.md, because big parts like a kanban fit only one kind of app, and small parts fit any app.
- The kit's colours come from one design file in Google's DESIGN.md format (a data block of colour pairs, type and spacing at the top; your "when to use what" advice and the parts map in prose below), joined by its own checker and export to the W3C token format, because agents may already know the format and its checker already catches low contrast, broken names and unused colours.
- Each colour role comes as a pair (the background and the text on it: primary and on-primary, surface and on-surface, and the rest), joined by a contrast check on every pair, because a role with no text colour cannot be checked, and experts check every pair on every change.
- The key guard comes from git itself, joined by the Claude hook, because a git hook works in every agent and in a plain terminal (your answer 8 on 22 Dec).

## Process assumptions

- IF a shared skill's name or description changes, or a shared skill has no pointer → THEN the pointer check fails until the pointers are made again.
- IF a note names a client, a partner, a pilot user or the client app → THEN the private-data scan fails and names the file and the line.
- IF a note credits outside work → THEN it ships only as a summary in your words with a credit line, and the audit table names the source.
- IF a note has no raw source that can be shown → THEN it carries the mark "source kept by the author, not public", or "untested idea" when no raw source exists.
- IF a commit holds something that looks like a key → THEN the pre-commit hook refuses it and names the file and the line.
- IF the agent has no artifacts → THEN the plan page is saved as a file, and the agent says where.
- IF a note title from the list matches no file → THEN a person finds it by hand, and the audit table says how it was found.
- IF a part holds a colour that is not one of the role tokens from the design file → THEN the parts check fails and names the file and the line.
- IF a colour pair is below 4.5 to 1 (or 3 to 1 for large text and control edges), in light or in dark → THEN the contrast check fails and names the pair and its ratio.
- IF a role has no dark value, or a part has no focus state → THEN the parts check fails.
- IF a screen needs something that no part covers → THEN the agent adds one new generic part with its row in the BRAND.md map, and never a one-off part for that screen.
- IF the person changes a colour in the design file → THEN the export remakes the token file, the contrast check runs again, and every part changes with it.

## Input contract

What can really reach these parts in wave 2.

- **Who sends it:** the person through their agent (a plan, a note, a commit); the Lead copying parts from the client app's main branch and from the brain.
- **Values that CAN arrive:** a plan with nine or eleven parts; a plan with four or six acceptance criteria; a person's name with spaces, accents or one letter; a note with no trust mark; a note that names a client; a commit with a key in any text file; a skill copy that was changed by hand; Windows line endings.
- **Values that CANNOT arrive (notes only):** a changed copy of git itself; a key hidden inside a picture; a forged commit author.

## Must-hold rules

Phase: EARLY MVP. Each rule has a named test that is seen to fail first.

| # | Must-hold rule | Named tests |
|---|---|---|
| M1 | Safety: no client-app data, no client, partner or pilot user names, no keys, no Mac paths, no private ports or links, in the files or in the history. The repo stays local and private. | the private-data scan (outside the kit) and gitleaks on the full history after each card; planted faults in a scratch copy fail both |
| M2 | Who sees what: no part sends anything off the computer. The plan builder, the hooks and the checkers make no network calls. | a search of the kit's tools for network calls finds none; each tool's test runs with the network locked |
| M3 | The plan shape is yours, unchanged: ten parts in one order, exactly five acceptance criteria, the questions block. The only change is the person's name. | the page builder's own tests, ported, all pass; a nine-part plan is refused; "Ana" gives "Questions for Ana" |
| M4 | The key guard works for every agent. | the pre-commit hook refuses a test key in a plain terminal with no agent |
| M5 | Every shared skill has a pointer skill in Claude's folder, with the same name and description. | the pointer check passes, and fails when a description changes or a pointer is missing |

Notes only (not must-hold): wording, the order of notes in the maps, the design kit's colours.

### The answer key (written before the code)

| # | Case | Expected | Source |
|---|---|---|---|
| 1 | A note that names a client is added | The private-data scan fails and names the file and line | M1, your words of 18 Dec |
| 2 | A plan with nine parts | The page builder refuses it | M3 |
| 3 | A plan with the name "Ana" | The heading reads "Questions for Ana" | your words of 18 Dec |
| 4 | A commit holds a test key, in a plain terminal | The pre-commit hook refuses it | M4, your answer 8 of 22 Dec |
| 5 | A shared skill's description changes, and its pointer does not | The pointer check fails | M5, your pointer-skill choice of 23 Dec |
| 6 | A note with no trust mark | The zettel checker refuses it | the trust rule in your brain |
| 7 | The plan builder runs with the network locked | It still makes the page | M2 |
| 8 | A turn changes work, and the handoff note is old | The hook asks once for an update; the next turn end does not ask again for the same change | your 23 Dec ask |
| 9 | A headless run ends | The handoff hook does nothing | your 23 Dec ask |
| 10 | A part holds a raw colour such as #FF4F00 | The parts check fails and names the line | your 23 Dec ask |
| 11 | A part is named "kanban-card" | The parts check fails: the name implies a use | the Generic Parts Technique |
| 12 | A part has no row in the design file's parts map | The parts check fails | your 23 Dec ask |
| 13 | A colour pair is 3.9 to 1 for normal text | The contrast check fails and names the pair and the ratio | WCAG 2.2 AA; your 23 Dec word: the check matters most |
| 14 | A role has no dark value | The parts check fails | expert practice (shadcn/ui theming) |

## How it is checked

Minimum level. Each card gets a grader in a fresh window, the tests, and pass, fail or could not check. The outside judges are named here.

| Card | What is built | Outside judge |
|---|---|---|
| A | The shared rules file, the one-line CLAUDE.md, the pointer skills and the pointer check | the pointer check; the wave 1 rules test run on the kit itself (Claude and Codex) |
| B | The seven skills: write-plan (moved to the shared folder), zettel, agent-team with a mode per app, verification (question 3), be-ambitious, a new ideation interview, handoff (delivered tested by the other window, with its end-of-turn hook), and wave-report (delivered tested by a team member) | each skill's own checker; the rules test lists all eight in Claude and Codex; the wave-report self-test and phone check; the private-data scan on the handoff skill before it goes in; the handoff hook's own tests (asks once, no loop, silent when headless) |
| C | The hooks: the git pre-commit key guard, the Claude maximum-round guard, the "no build in the plan window" guard | the hook tests, run in a plain terminal |
| D | The plan builder and template, with the person's name in place of "Sheni" | the ported page builder tests |
| E | The check rules A to J, made general | the private-data scan; a read by the grader |
| F | The 66 notes, rewritten with names removed, the maps, and the audit table | the zettel checker; the audit table (one row per note, with its source and credit); the private-data scan |
| G | The design kit (question 2): one design file in the DESIGN.md format (colour pairs with light and dark values, focus, border and error roles, type, spacing, when to use what, and the parts map); about 15 small generic parts with variants (one button with style and size options, one dropdown, card, table row, heading rows, text field, side panel, badge, empty state, big number and the rest), each with focus, error and disabled states, and keyboard and screen-reader behaviour from a free unstyled library; the recipes as notes, each with one small working example; one gallery page | FIRST, the contrast check: every colour pair, light and dark, at 4.5 to 1 (3 to 1 for large text and control edges), seen to fail on a planted low-contrast pair; the design file's own checker; the parts check (no raw colours, every part in the map, no use word in a part's name, every part has its states); the gallery at 390 px and 1280 px, light and dark; the two-screen test run twice in fresh windows, once with the design file and once without, scored by the checks |
| H | The tools guide page with front matter (question 4) | the private-data scan; the link answers |

After each card: the private-data scan and gitleaks on the full history. No push to GitHub in wave 2. The kit gets a .gitignore for test caches and for the Claude app's own worktree folders (.claude/worktrees/), which the Claude app made inside the kit during the wave 1 test.

### The size record

| Card | Files changed | Lines changed | Rounds to green | Bugs found later | Note |
|---|---|---|---|---|---|
| A | 8 | 645 | 1 (grader found 3 bugs + gaps; fixed once; 25 tests) | 3 (by the grader) | Plus the cleaned wave 2 plan and the two-wave change in the first plan |
| B | 53 | 4,457 | 1 (grader: PASS, 0 faults) | 0 | Eight skills + pointers + Stop hook |
| C | 6 (+ settings) | in C/D/H total | 1 (PASS; live hooks proven) | 0 | Two guards |
| D | 11 | C+D+H: 2,064 | 1 (PASS) | 0 | Plan page + checks |
| E | 6 (CHECK_RULES, 4 rule notes, 1 map) | in F's total | 2 (grader: 1 fault, fixed) | 1 | Committed with F |
| F | 83 (with E), +4 in fixes | 1,330 | 2 (grader: 2 faults, fixed) | 2 | 70 notes, 9 maps, INDEX, AUDIT (66 rows) |
| G | 92 + 6 in fixes | 7,647 + fixes | 2 (grader: 1 fault, licence list; fixed with a build check) | 1 | 15 parts, DESIGN.md, contrast + parts checks, gallery |
| H | 1 | in C/D/H total | 1 (PASS; one credit line moved) | 0 | Tools guide page |

## Acceptance criteria (definition of done)

1. Run the private-data scan and `gitleaks detect` on the kit and its full history → both show zero hits, apart from your credited quotes.
2. Run the page builder on a nine-part plan and on a plan with the name "Ana" → the first is refused; the second gives a page with "Questions for Ana" and exactly five acceptance criteria.
3. In a plain terminal in the kit, commit a file that holds a test key → git refuses the commit and names the file.
4. Open the kit in a fresh Claude Code window and a fresh Codex window and ask "list your skills" → each shows the same eight skills and quotes the first rule of the shared rules file.
5. Run the contrast check, the zettel checker, the pointer check and the parts check → all PASS, and the contrast check fails on one planted low-contrast pair; the audit table has 66 rows, each with its source and credit; the pointer check fails after a description is changed.

## Questions for Sheni

### 1. Approve wave 2, with its input contract and must-hold rules?
Why: no build starts without them.
Pick one:
- [x] Yes
- [ ] Yes, with changes (say which in the notes)
- [ ] No

### 2. Your design kit is your private client kit. What does the public kit get?
Why: its notice says client agreements cover each copy, and its own brief says it stays private.
Pick one:
- [x] A new design kit made of about 15 small generic parts with variants, each mapped to a colour pair in one design file in Google's DESIGN.md format, with a contrast check on every pair. Big screens are recipes with one small example each. MIT. Your client kit stays private
- [ ] The same, but in your own BRAND.md shape (a table) and our own scripts, not the DESIGN.md format
- [ ] A copy of your client kit, made public under MIT
- [ ] No design kit in v0.1.0

### 3. The verification skill was written by Lauren Tan (MIT licence). Your rule is "only skills I wrote". What happens to it?
Why: MIT lets the kit ship it with her name and licence. Your 15 to 18 Dec lessons would sit in a separate part.
Pick one:
- [x] Ship it with her credit and licence, and put your lessons in a separate part that is clearly yours
- [ ] Write your own verification skill from rules A to J, and leave hers out
- [ ] Leave it out

### 4. May the public kit name your company?
Why: the scan blocks the name today. Your Skool link and your tools guide page both carry it.
Pick one:
- [x] Yes, in three places only: the Skool link, the tools guide link, and a credit line "made by Sheni Salami, <your company>"
- [ ] No. Copy the six-defaults part of the tools guide into the kit, with no link back
- [ ] Yes, anywhere

### 5. The agent team modes from wave 1. Use them?
Why: the Claude app needs your click to start each task; Codex starts its own helpers. Grok, Pi and Hermes are not tested.
Pick one:
- [x] Yes: the Claude app (suggest, then the person starts), Codex (the lead starts helpers), the $18 plan and Grok (one agent, marked "not tested")
- [ ] One agent everywhere in v0.1.0

### 6. Anything else to change?
Why: your notes go into the build team's handoff note as written.
