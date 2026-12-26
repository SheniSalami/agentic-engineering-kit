# Agentic Engineering Kit

This kit takes a person from an idea to a live app in 72 hours, with an AI coding agent.
This file is the shared rules file. Claude Code reads it through CLAUDE.md. Codex and other agents read it directly.

## Rules

1. Write every plan with the write-plan skill: ten parts in one order, exactly five acceptance criteria, and "Questions for <the person's name>". Never build before the person says yes to the plan.
2. A person's first build with this kit has two waves at most. One wave takes about one full day.
3. A yes on a plan means a handoff: write the handoff note, then build in a fresh window. Never build in the window where the plan was approved.
4. Never grade your own work. The judge is a test, a script, a screenshot or a fresh window that did not do the work.
5. Never say why something failed without a source. Mark a guess as a guess.
6. No keys, passwords or tokens in any file. The key guard refuses a commit that holds one.
7. After every wave of a plan closes, make its "<plan name> - Wave <n>: What went down" page with the wave-report skill, and send the person the link.
8. Put each lesson and each rule in the notes folder (`context-management/`) with the zettel skill. Read `context-management/INDEX.md` before a change, then only the notes you need.
9. Check each card at the minimum level, with the check rules A to J (`context-management/CHECK_RULES.md`) and the verification skill.
10. Talk to the person in plain words: one fact per sentence, short sentences, common words.
11. Before a command deletes anything (rm, git rm, git clean, git reset --hard, a database drop), tell the person in plain words what it removes, from where, and whether it can be undone.

## Skills

The shared skills are in `.agents/skills/<name>/SKILL.md`.
Claude Code finds them through a small pointer skill in `.claude/skills/<name>/SKILL.md`. Never edit a pointer by hand.
After you add a skill, or change a skill's name or description, run `python3 tools/pointer_skills.py make`.
`python3 tools/pointer_skills.py check` fails when a pointer is missing or differs. The commit hook runs it.

## Setup in a new copy

Turn on the commit hook once: `git config core.hooksPath tools/hooks/git`.
The hook runs the key guard and the pointer check before each commit.

## Credit

This kit was made by Sheni Salami, Icarus Growth.
