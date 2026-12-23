# agent-team

One skill (`/agent-team`) sets up a team of named agents for a build, gives each member its job in its handoff note, starts them in the mode that works in the person's app, and checks, briefs and closes them.

| File | What it is |
|---|---|
| `SKILL.md` | The skill: the three modes, set up, start, brief, status, stop, roles, check. |
| `templates/TEAM.md` | The team file: the lead, the mode, the branch, the departments. |
| `templates/department.md` | One department: one row per member. |
| `templates/handoff.md` | The handoff note shape: 9 sections, 60 lines at most. |
| `templates/boot.md` | The first message a member gets. |
| `scripts/check_handoffs.py` | Read-only check of the team files and notes. |
| `tests/test_check_handoffs.py` | Its tests: `python3 -m unittest discover -s .agents/skills/agent-team/tests` |

The team files live in `.team/` at the repo root. Git ignores them, so they never leave the person's computer.

The three modes come from tests in two apps. Claude: the lead suggests each task, and the person starts it (tested in the Claude desktop app). Codex: the lead starts its own helpers (tested in the ChatGPT app). One agent: the $18 plan, and Grok (not tested).
