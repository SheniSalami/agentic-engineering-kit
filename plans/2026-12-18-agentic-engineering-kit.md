# Plan: the Agentic Engineering Kit, a public kit that gets a person from idea to a live app in 72 hours

> Kit copy: private names in the author's original are replaced with plain descriptions. The plan is otherwise unchanged.

Status: APPROVED by Sheni (22 December 2026): RUN THE PLAN, every recommended answer, no notes. Wave 1 starts in a fresh window from the handoff note. Nothing is built yet.
Governing map: planning_moc (the plan's shape) and verification_moc (rules A to J, made general for the kit).
Verification level: minimum
Maximum trigger: never (team only: the kit is a tool; no pilot user's request or data goes through it)
Board card: none
Safety tests: the private-data scan (kept outside the kit, run on the full history) and `gitleaks detect`
Touched by: team only

## Bottom line

- A person pastes one GitHub link into Claude, Codex, Grok or an IDE. Their agent installs the kit, asks six short questions and then takes them from idea to a live app in 72 hours.
- The kit carries Sheni's working system, made general: the shared rules file, the skills, the hooks, the agent team, the 10-part plan, the minimum check, the local Verification Board and about 66 of Sheni's own notes, so the notes folder is not empty on day one.
- Minimum checks are the default. Maximum checks are optional and off. The agent offers them only when the person wants more checking, with Sheni's warning about cost.
- The repo is SheniSalami / agentic-engineering-kit, MIT licence, with a new git history and a link to the Skool group. It stays private until Sheni says it can go public.
- Sheni's own iOS fitness app is the first real test. The kit passes if he ships it in 72 hours or less.
- What I need from Sheni: a yes on the plan, answers to questions 2 to 8, and a few clicks in the Claude desktop app during wave 1 (the nesting test needs a person to start the suggested tasks).
- A yes covers wave 1 and the parts of wave 2 that do not depend on it. Wave 1's proofs decide how the agent team opens in each app, so waves 2 and 3 each get a short plan page of their own before they start.

## Context

Sheni's words, 18 December 2026:
- "The whole goal is to build your app in 72 hours. Day 1 is going to be ideation and design. Day 2 is going to be planning and building, and then Day 3 is going to be verification and iteration."
- "One-click just means they can drop the link to the GitHub repo into whatever coding system they have, and it installs absolutely everything."
- "As long as everything is geared towards agents.md as opposed to Claude.md, or agents files as opposed to Claude files, that's what's ideal."
- "My current version of a plan is the go-to version of a plan, and I've iterated on it for the past 12 months, so we are not leaving its shape."
- "A 72-hour build should have no more than three waves." (18 Dec). Changed on 23 Dec: a person's first build has two waves at most, because each wave took one full day.
- "Minimum is actually what I want as opposed to maximum."
- Done means "the app's live on the internet, a real person signs in, the person can do the main job of the app, and bugs that would crash the app or make the core functions of the app unusable beyond the first 5 to 10 users are completely eliminated, and edge cases have been tested."

Facts from the raw data:
- Sheni's brain in the author's notes repo has 1,110 notes. About 66 are picked for the kit (sales, offers, lead generation, content, voice and client builds are left out). 8 of these are untested ideas and ship with that mark. "The Three Test Self Fix Ceiling" is cut.
- I read the source line of 19 of the 66 picked notes, not their full text. At least 5 of the 19 credit outside work: two design blogs (Visual Hierarchy, the 60-30-10 Colour Rule), a Lenny's Newsletter guide (Vibe Checks Don't Scale) and a course called How to Become an Applied AI Engineer (two notes). The activity-type notes come from a raw transcript whose author I did not check. A full audit of all 66 is a wave 2 card: a note ships only as a summary in Sheni's own words with a credit line, never as copied text.
- Some note source lines link to private call recordings (Fathom, Loom) or name clients and courses. These links and names are removed.
- The author's client app today has 5 shared skills, 1 Claude-only skill (write-plan), 1 hook (the maximum-round guard), the verification rules A to J and 18 plans.
- The team folder (about 3,060 files) is not in git. A read-only copy of the parts the kit needs (the verification rules, the team file, the grader combiner, the level check, a handoff example: 416 KB) was taken on 18 December to a folder outside any repo.
- The Verification Board is in the author's notes repo, on a branch that is not merged. It runs on Cloudflare. For the kit it becomes a plain local page.
- On this Mac: Claude and Hermes are installed (app and command line). The Codex command line and the Codex app are not installed (Paradev has a launcher, but no program behind it; the ChatGPT app is installed). The Grok coding command line is not installed (an app called Grok Bot is, which is not the coding tool). Pi is not installed.
- Official docs (read 18 December): the Claude desktop app nests a session under its parent only when Claude suggests a task and the person starts it. No tool lets an agent start a nested session by itself. Codex shows child threads, but the docs do not say they nest. Claude Code reads AGENTS.md only when no CLAUDE.md is present, so the kit's CLAUDE.md is the one line `@AGENTS.md`. Grok and Hermes read AGENTS.md. Pi reads the shared skills folder; its rules file is not proven. Codex is not proven from its docs yet.

Ruled out:
- A copy of the client app repo. Its history holds client data, so the kit starts with a new `git init`.
- Skills that Sheni did not write and does not use (third-party skill packs).
- The live click-through as part of the minimum check. It is recommended, not required.
- A hard stop on Day 1 when the brief has a gap. Sheni's later answer was "just get started": the agent goes ahead on the best assumption and logs the gap as a question.

## The flow

How the finished kit works for a new person, from the first paste to a live app.

| # | Step | Kind | Where |
|---|---|---|---|
| 1 | The person pastes the kit's GitHub link into their agent and says "install this" | HITL | Claude, Codex, Grok or an IDE |
| 2 | The agent reads the install section of the shared rules file | LLM | the person's own model (Claude, GPT or Grok), running in their agent on their computer |
| 3 | The installer copies the kit into a new folder, or adds it to an existing repo without overwriting any file | Code | tools/install.py |
| 4 | The agent asks the six start questions: name, where they work, coding plan ($18, $90, or $200 or more than one agent), app name, web or phone, the idea in one line | HITL | the agent's pick-one question tool, or plain text |
| 5 | The installer sets up for the answers: the links for their agent, team or no team, web or phone folders, the starter app | Code | tools/install.py |
| 6 | Day 1: the person does the ideation interview, or pastes their notes, screenshots or a Lucid or Miro link | HITL | the ideation skill; the browser reads the board |
| 7 | The agent writes a one-page brief and logs each gap as a question | LLM | the person's model (Claude, GPT or Grok) in their own agent, on their computer, following the ideation skill |
| 8 | Day 2: the agent splits the build into two waves at most and writes the first plan in the 10-part shape, with "Questions for <their name>" | LLM | the person's model (Claude, GPT or Grok) in their own agent, on their computer, following the write-plan skill |
| 9 | The plan opens as an artifact, or as a Markdown file when the agent has no artifacts | Code | tools/plan_page.py |
| 10 | The person says yes. The agent writes the handoff note and tells them to open a fresh window | HITL | the write-plan skill |
| 11 | The builder builds the cards: one agent on the $18 plan, the agent team on $90 or more | LLM | the person's model (Claude, GPT or Grok) in their own agent, on their computer: the agent-team skill, or one window |
| 12 | The minimum check: a grader in a fresh window runs the tests and gives pass, fail or could not check. It writes the results to the results folder | LLM | the person's model (Claude, GPT or Grok) in their own agent, on their computer: a fresh window of the same tool |
| 13 | The local Verification Board shows each card move from column to column | Code | tools/board/serve.py (a local page) |
| 14 | The person clicks through the live app (recommended) | HITL | their browser or phone |
| 15 | Each lesson goes into the notes folder as a new note | LLM | the person's model (Claude, GPT or Grok) in their own agent, on their computer, following the zettel skill |

## Strategic assumptions

- The kit's rules come from AGENTS.md and the shared agents folder, joined by one thin link per tool, because Claude Code reads AGENTS.md through `@AGENTS.md`, the docs show Grok and Hermes read AGENTS.md, and wave 1 proves the rest (Codex, Pi) on a real run.
- The team layout comes from the answer to "where do you work", joined by what each app can really do, because the docs show nesting only for a Claude-suggested task the person starts.
- The check level comes from the coding plan answer and who touches the code, joined by rule B, because the $18 plan runs out of usage fast and maximum checks burn the 5-hour limit 2 to 3 times.
- The seeded notes come from Sheni's own brain and the client-app lessons, joined by the trust marks, because an empty notes folder stays empty for the first 72 hours.
- Day 1 output comes from what the person already made (paper, text, Lucid, Miro), joined by the browser reading the board, because ideation is 80 to 90% of the work and lives outside the repo.

## Process assumptions

- IF the person answers the six questions and then pastes context and says "just get started" → THEN the agent asks only the questions the first wave needs and sends the plan quickly.
- IF the person picks the $18 plan → THEN the kit runs one wave at a time with one agent and no team.
- IF the person's messages show that the minimum check does not feel like enough → THEN the agent explains the maximum check in Sheni's words: it needs a Max or Ultra plan ($90 and above), it uses the 5-hour limit 2 to 3 times, it covers only code that users touch, and nobody uses the app yet.
- IF the target folder already has AGENTS.md, CLAUDE.md or a skills folder → THEN the installer adds the kit's parts next to them, lists each clash and changes nothing without a yes.
- IF the agent's app cannot nest the team → THEN the team runs in the best way that app supports, and the setup guide says so plainly.
- IF a plan cannot open as an artifact → THEN it is saved as a Markdown file and the agent says where.
- IF a person does not understand an answer → THEN the agent explains it again with ELI5.
- IF the computer has no Python 3 → THEN the agent installs it first (the installer, the hooks and the plan builder need it) and says what it did.
- IF a new kit version is out → THEN one update command changes the rules, skills, hooks and notes, never the person's app, and shows the release notes first.
- IF the person says they are low on usage → THEN the agent gives shorter messages and scripts they run themselves.

## Input contract

What can really reach the kit.

- **Who sends it:** a person who pastes the repo link into their own agent; their six answers; their Day 1 material.
- **Values that CAN arrive:** empty or one-word answers; very long pasted notes; screenshots; a Lucid or Miro link that needs a sign-in; a repo that already has rules files; Windows paths; a computer with no Node, no git or no Python (the agent installs them first); an agent with no artifacts and no pick-one question tool.
- **Values that CANNOT arrive (notes only):** a changed copy of the kit's own scripts; a forged GitHub link; another person's private keys.

## Must-hold rules

Phase: EARLY MVP. Each rule has a named test that is seen to fail first.

| # | Must-hold rule | Named tests |
|---|---|---|
| M1 | Safety: the public kit holds no client-app data, no client, partner or pilot user names, no keys, no paths on Sheni's Mac, no ports or board addresses and no private recording links. Its git history is new. The repo stays private until Sheni's yes. | the private-data scan, kept OUTSIDE the kit so its word list never ships: it fails on any link, email, domain or home path that is not on an allow-list, and on a name list built from the raw sources (the client app repo's people and client names, the brain's client folders, Sheni's memory notes); zero hits apart from credited quotes. `gitleaks detect` on the full history. The repo's visibility read from GitHub before and after |
| M2 | Who sees what: the kit sends nothing of the person's anywhere. The board and the check results stay on the person's computer. The installer never pushes, publishes or deploys. | a host log of the install run: only GitHub and the package registries (npm, PyPI) are contacted; the board run with the network locked must still work; a search for push, publish and deploy calls in the installer |
| M3 | The plan shape is Sheni's, unchanged: ten parts in one order, exactly five acceptance criteria, the questions block. The only change is the person's name in place of "Sheni". | the page builder's own tests, unchanged apart from the name; a plan with nine parts must be refused |
| M4 | The installer never deletes or overwrites a person's file. | an install into a folder that already has AGENTS.md, CLAUDE.md and a skills folder: every old file is byte-for-byte the same after the run |
| M5 | The key guard works for every agent, not only Claude. | a git pre-commit hook that refuses a test key, run from a plain terminal with no agent |

Notes only (not must-hold): wording, the order of notes in the maps, the design kit's colours.

### The answer key (written before the code)

| # | Case | Expected | Source |
|---|---|---|---|
| 1 | A note that says a client-app name or a client name is added to the kit | The name scan fails and names the file and line | M1, Sheni: "We will not have any data that links back to what we're doing with [the client app] at all" |
| 2 | A commit holds a test key | The pre-commit hook refuses it in a plain terminal | M5, question 34 (yes) |
| 3 | The installer runs in a folder that has a CLAUDE.md | The old CLAUDE.md is unchanged; the clash is listed | M4 |
| 4 | The person picks $18 | The setup has no agent team, and the plan says one wave at a time | Sheni, 18 Dec |
| 5 | A plan has nine parts | The page builder refuses it | M3 |
| 6 | The person's name is "Ana" | The plan heading reads "Questions for Ana" | Sheni: "ask their name so that the plans actually reference them by name" |
| 7 | The agent has no artifacts | The plan is saved as Markdown and the agent says where | Sheni, 18 Dec |
| 8 | The install runs with a host log on | Only GitHub, npm and PyPI appear in the log | M2 |
| 9 | The board runs with the network locked | The board still shows the cards | M2 |

## How it is checked

The kit is built in three waves. A person's first build has two at most. Each card gets the minimum check: a grader in a fresh window, the tests, and pass, fail or could not check. The outside judge is named for each wave.

- **Wave 1: proofs and the empty repo.**
  - A new local repo with a new git history.
  - The private-data scan (kept outside the kit) and the secret scan.
  - A test in the Claude desktop app and in Codex: a lead opens two team members, and a screenshot of the sidebar is the judge.
  - A test that Claude Code, Codex, Grok, Hermes and Pi each read the shared rules and skills (each one prints a phrase that is only in the shared file).
  - Sheni starts the suggested tasks in the Claude desktop app when asked (a few clicks).
  - Judges: the screenshots and the printed phrase from each agent.
- **Wave 2: the parts.**
  - The shared rules file.
  - The skills: write-plan, moved into the shared skills folder; zettel; agent-team with a mode for each app; create-verification, updated with the 15 to 18 December lessons; be-ambitious; a new ideation interview.
  - The hooks as git hooks plus Claude hooks.
  - The plan page builder, with the person's name.
  - The verification rules A to J, made general.
  - The 66 seeded notes, rewritten with names removed.
  - A full audit of the 66 notes: outside work only as a summary with a credit line.
  - The ready-made design kit for web apps.
  - The tools guide page with front matter.
  - Judges: the page builder's tests, the zettel checker, the private-data scan, the verification level check, the audit table (one row per note with its source).
- **Wave 3: install and proof.**
  - The installer and the six start questions.
  - The starter app (question 2).
  - The local board.
  - The update command and numbered release notes (v0.1.0).
  - A timed install on a clean computer, run by a team member. "Clean computer" means a new macOS user account with no agent settings and no kit files. It needs Sheni's password once. A container is not used without asking first.
  - A private push to GitHub. Public only on Sheni's yes.
  - Judges: the timed install log (15 minutes or less), the network-locked run, GitHub's visibility setting.

### The size record

| Card | Files changed | Lines changed | Rounds to green | Bugs found later | Note |
|---|---|---|---|---|---|
| Wave 1 | | | | | |
| Wave 2 | | | | | |
| Wave 3 | | | | | |

## Acceptance criteria (definition of done)

1. In a clean user account, paste the kit's link into a fresh Claude Code window and say "install this" → the six start questions appear, the starter app runs, and the timed log shows 15 minutes or less. While the repo is private, the test account signs in to GitHub with a read-only token for this one repo.
2. Do the same in Codex and in Grok → each one asks the same six questions and prints the shared rules phrase. For an agent that fails, the setup guide says so.
3. Run the private-data scan (outside the kit) and `gitleaks detect` on the kit and its full history → both print zero hits, apart from Sheni's credited quotes.
4. Ask the agent for a plan with the name "Ana" → a 10-part plan opens as an artifact (or a Markdown file) with "Questions for Ana" and exactly five acceptance criteria.
5. Run a minimum check on the starter app's first card → the results land in the results folder, the local board shows the card move, and the sidebar screenshots from the Claude desktop app and Codex show how the team opens in each.

## Questions for Sheni

### 1. Approve the plan, with its input contract and must-hold rules?
Why: no build starts without them.
Pick one:
- [x] Yes
- [ ] Yes, with changes (say which in the notes)
- [ ] No

### 2. Should the kit ship a small starter app, or only empty folders?
Why: you did not answer this one. A starter app (sign-in, one table, one screen, for web and for phone with Expo) saves hours on Day 2 and proves the install works. It is also the biggest single piece of wave 3.
Pick one:
- [x] A starter app for web and phone
- [ ] A starter app for web only
- [ ] Empty folders only

### 3. Many seeded notes say "source kept: compare with the raw file". The raw files hold names. What happens to them?
Why: the trust marks are a rule. A note that points to a raw file that is not there breaks that rule.
Pick one:
- [x] A new mark: "source kept by the author, not public". The raw files stay private
- [ ] Ship cleaned copies of the raw files, with the names removed
- [ ] Drop the raw links and mark every note "untested idea"

### 4. The two Supabase skills: Supabase wrote them, and Supabase is one of your six default tools. Include them?
Why: your rule is no skills you did not write unless you use them. They were in the client app, but you have not said you use them.
Pick one:
- [x] Do not copy them. The installer offers Supabase's official skills when the person picks Supabase
- [ ] Copy them into the kit
- [ ] Leave them out

### 5. Where does the local Verification Board live?
Why: you said it may not belong in the repo, but a one-paste install needs it somewhere. It is a new small page, not a copy of the Cloudflare one.
Pick one:
- [x] Inside the kit's tools folder. The results folder sits in the person's home folder, and the kit tells them the path
- [ ] A separate repo that the installer fetches
- [ ] No board in v0.1.0

### 6. Codex, the Grok coding tool and Pi are not installed on this Mac. May a team member install them for the tests?
Why: acceptance criterion 2 and the wave 1 rules test need them. You would sign in to Codex and Grok once each.
Pick one:
- [x] Yes, install all three (the Codex app and command line, the Grok command line, Pi). I sign in when asked
- [ ] Install Codex only
- [ ] No. Test Claude and Hermes only, and mark the others "not tested"

### 7. The Claude skills folder uses links to the shared skills folder. Windows handles links badly. Links or copies?
Why: the kit must work on Windows later.
Pick one:
- [x] Copies made by the installer, plus a check that fails when a copy differs from the shared one
- [ ] Links

### 8. The key guard as a git hook, so Codex and Grok get it too?
Why: Claude hooks work only in Claude. A git hook works for every agent and for a person in a plain terminal.
Pick one:
- [x] Yes, a git hook plus the Claude hook
- [ ] Claude hook only

### 9. Anything else to change?
Why: your notes go into the build team's handoff note as written.
