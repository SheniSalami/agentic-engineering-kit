# Handoff

A note that lets a fresh window continue the work, and a reminder that asks for it in time.

| File | What it is |
|---|---|
| `SKILL.md` | How to write the note and how to resume from one |
| `templates/handoff.md` | The note's shape. A team's own template wins when the repo has one |
| `scripts/handoff_nudge.py` | The end-of-turn reminder, and `--where`, which prints this window's note |
| `tests/test_handoff_nudge.py` | The tests: `python3 -m pytest -q tests/test_handoff_nudge.py` |
| `hook.json` | The entry to merge into the project's `.claude/settings.json` |

**When it asks:** the note is over 45 minutes old, this window changed something since, and a person is at the window. It asks once, then stays quiet for 45 minutes. `HANDOFF_STALE_MINUTES` changes the time.

**Headless runs** are never asked, so a scheduled job's answer is never replaced by a note.

**Which tools:** the reminder is a Claude Code hook. In other tools, such as Codex and Grok, the skill works only when you call it.

**Where notes go:** a team's own handoff folder when the repo has one. Otherwise `~/.handoffs/<repo>/`, outside the repo, so a note is never committed. To point a folder at another note, or to use one copy for the whole computer, see the top of the script.

**Known limit:** when two windows share one note, an update by one also resets the time for the other.
