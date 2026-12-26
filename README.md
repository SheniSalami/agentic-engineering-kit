# Agentic Engineering Kit

This kit helps a person go from an idea to a live app in 72 hours.
The person builds the app with an AI coding agent.
A person's first build with the kit has two waves at most.
One wave takes about one full day.

## What is in the kit

| Path | What it is |
|---|---|
| `AGENTS.md` | The shared rules. Every agent reads this file. |
| `CLAUDE.md` | One line: `@AGENTS.md`. Claude Code reads the shared rules through it. |
| `.agents/skills/` | The eight shared skills: agent-team, be-ambitious, handoff, ideation, verification, wave-report, write-plan, zettel. |
| `.claude/skills/` | Small pointer skills. Each one tells Claude Code to read the shared skill. A tool makes them. Do not edit them by hand. |
| `tools/` | The pointer tool, the plan page builder, the plan checks and the design checks. |
| `tools/hooks/` | The key guard, the maximum-round guard, the plan-window guard and the git commit hook. |
| `.github/workflows/` | The checks GitHub runs on each push to main and each pull request. |
| `context-management/` | The notes folder. It holds the check rules A to J, 70 notes, the maps and the audit of the notes. |
| `design/` | The design kit: one design file, 15 generic parts, recipes, a gallery and two checks. |
| `plans/` | Your own plans. It starts empty. |
| `kit-examples/plans/` | The kit's own two plans. They show what a finished plan looks like. |

## Setup in a new copy

You need Python 3.9 or newer.
The tools use only the Python standard library.

1. Turn on the commit hook once:
   `git config core.hooksPath tools/hooks/git`
2. Make the pointer skills:
   `python3 tools/pointer_skills.py make`

Run every test and check with one command:
`python3 tools/run_all_checks.py`
GitHub runs the same checks on each push to main (`.github/workflows/ci.yml`).

gitleaks is optional.
It is a second judge for keys in your files.
The key guard in the commit hook runs without it.

## Start your build

1. Ask the agent for the ideation interview. It writes a one-page brief of your idea.
2. Ask the agent for a plan. It uses the write-plan skill.
3. Read the plan. Say yes only when it is right. The build starts in a fresh window.

## A warning about skill names

You can have a personal Claude skill with the same name as a kit skill (for example "handoff").
Then Claude uses your skill and hides the kit's skill.
Rename one of the two skills.

## Not in v0.1 yet

- An installer.
- A starter app.
- A local board.

The kit is not tested with Grok, Pi or Hermes.

## Licences

The kit is under the MIT licence (`LICENSE`). Outside work in the kit keeps its own licence.

- The verification skill: Lauren Tan, MIT (`.agents/skills/verification/LICENSE`).
- The be-ambitious skill: Dan McAteer, MIT (`.agents/skills/be-ambitious/LICENSE`).
- The design kit's bundled packages: see `design/THIRD-PARTY.md`.

Credit: see AGENTS.md.

## Version log

The newest version is at the top. The number is also in the `VERSION` file.

- **v0.1.12** (26 Dec 2026): The delete guard is removed, and so is the rule that graders never delete. New shared rule 11: before any delete, the agent tells the person in plain words what it removes, from where, and whether it can be undone.
- **v0.1.11** (26 Dec 2026): The delete guard. In Claude Code it refuses every delete by any agent (rm, find -delete, git rm, git clean, deletes inside a script on the command line, and any delete whose target it cannot see). The one allowlist: a folder named kit-copy-* in the system temp folder, made with `mktemp -d -t kit-copy-XXXXXX`, so a grader can clean up its own copies. Codex has no such hook.
- **v0.1.10** (25 Dec 2026): Every grader brief says: never run rm or any delete, not even in a temp copy. Each planted fault gets a fresh copy in a new folder, and the lead cleans up. Found in the first real build.
- **v0.1.9** (24 Dec 2026): The agent-team skill checks the running sessions before it suggests member names, and never suggests a name already in use. Found in the first real build.
- **v0.1.8** (24 Dec 2026): The write-plan skill's handoff checks whether a starter template (for example create-expo-app) writes its own rules file for agents. Where that file and the plan disagree, the plan wins, and every agent is told. Found in the first real build.
- **v0.1.7** (24 Dec 2026): On GitHub, the phone check tests fail when Chrome is missing (on your computer they still skip). The one-command check shows when a step skipped.
- **v0.1.6** (24 Dec 2026): Table cells on plan pages break long words with no spaces (like file paths), so a path no longer makes the table wider than a phone screen. Found in the first real build.
- **v0.1.5** (24 Dec 2026): The phone check no longer counts parts inside a box that scrolls sideways (like a wide table's box). Before, every plan page failed it, the kit's own example too. It still fails on page sideways scroll and on any other part past the edge. Found in the first real build.
- **v0.1.4** (24 Dec 2026): The ideation skill explains each technical option in very simple words (an everyday comparison, what it means for the person, why one is recommended) before the person picks. Found in the first real build.
- **v0.1.3** (24 Dec 2026): The GitHub checks run Python 3.9 on Ubuntu 24.04 and on an Intel Mac, because the newest Ubuntu and the Apple-chip Macs have no Python 3.9. The newest Python runs on the newest systems.
- **v0.1.2** (24 Dec 2026): Checks on GitHub for each push to main and each pull request: every test on Linux and macOS with Python 3.9 and the newest Python, gitleaks on the full history, and a check that VERSION goes up and this log has its line. One command runs every check: `tools/run_all_checks.py`.
- **v0.1.1** (24 Dec 2026): The kit's own two plans moved to `kit-examples/plans/`. `plans/` now starts empty and is yours. Found in the first real build.
- **v0.1.0** (24 Dec 2026): First public version. Shared rules file, eight skills, key guard and commit hook, plan builder, guards, check rules A to J, 70 notes, design kit.
