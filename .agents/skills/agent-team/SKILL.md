---
name: agent-team
description: "Opens, briefs, checks and closes a team of named agents for a build, in the one mode that works in the person's app: in Claude the lead suggests each task and the person starts it; in Codex the lead starts its own helpers; on the $18 plan (and Grok, not tested) one agent works alone and plays each role in turn. Use for \"/agent-team\", \"start the team\", \"open the builder\", \"give <name> this job\", \"who is on\", \"stop <name>\", \"close everyone\", \"add a role\" or \"check the team\"."
---

# Agent team

Run from the lead session only. Read `.team/TEAM.md` first. If it does not exist, the team is not set up: do "Set up" below. Every member follows the rules in `.team/TEAM.md`.

## Pick the mode (one per app)

The mode comes from the person's start answers: their app and their coding plan. Write it in `.team/TEAM.md` as `- Mode: <mode>`.

| Mode | When | How members start | Proof |
|---|---|---|---|
| `claude` | Claude, on a plan bigger than $18 | The lead writes each member's task as a suggested task. The person presses Start on each one. Each member session names its lead and sends its answers to the lead by name. No agent can start a Claude session by itself. | Tested in the Claude desktop app. In the terminal, the person opens a new window and pastes the first message: not tested. |
| `codex` | Codex, on a plan bigger than $18 | The lead starts its own helpers (sub-agents), each with its first message, and gets each answer back. The person does not click. | Tested in the ChatGPT app (Codex). |
| `one-agent` | The $18 plan, Grok, or any app where the two modes above do not work | One agent does the work alone. It plays one role at a time, writes that role's handoff note when the job ends, and then starts the next role. The check is done in a fresh window. | The $18 plan: works by design (one session). Grok: not tested. |

When the mode is not clear, use `one-agent` and say why. Never start more sessions than the person's plan can pay for.

## Files

- `.team/TEAM.md`: the lead's name, the mode, the team branch, the departments (each `.team/<department>.md` in backticks), the rules. Git ignores `.team/`, so the notes never leave the person's computer.
- `.team/<department>.md`: one table row per member: name, role, duties, owns (a short summary). No session column: sessions live in the notes.
- `.team/handoffs/<Name>.md`: 60 lines at most. Template: `templates/handoff.md` in this skill. Nine sections, in this order:
  - "Your job now": the one job (the lead writes it).
  - "Files I own, and why": each file or folder, with one line on why.
  - "Order": `I wait for: <Name> (what)` and `Waits for me: <Name> (what)`, or `nobody`. Each member writes only its own side; the check makes sure both sides match. A line that names the lead passes by rule.
  - "Shared interfaces": what this member provides, written in full (`I provide: ...`), and a pointer for each thing it relies on (`I rely on: <thing>: see <Provider> > Shared interfaces`).
  - "Session": the name of the open session, or `closed`.
  - "Done", "In progress" (the next exact step), "Open questions", "Blockers".
- Check the notes: `python3 .agents/skills/agent-team/scripts/check_handoffs.py` (read-only).

## What to do

The person often dictates. Work out what they mean. Do not ask them to say it again. Use the app's pick-one question tool for every choice, or plain numbered options.

**Set up** (no `.team/TEAM.md` yet)
1. Pick the mode (above). Suggest roles: Builder and Checker for a first build. Ask for a name for each member, with three suggestions each. Names use letters only and are unique. Before you suggest names, list the sessions that run now (in Claude Code, the ListAgents tool) and never suggest a name already in use: messages go by name, and a shared name can reach the wrong window.
2. Write `.team/TEAM.md`, the department file and one note per member from `templates/handoff.md`. Make sure `.gitignore` lists `.team/`.
3. Run the check. Fix every FAIL.

**Start** ("start the team", "open the builder")
1. Pick the members named. Only a goal: pick the fewest members it needs. At most five members at once.
2. Before you start a member, fill its note: "Your job now" (the outcome, the input, who gets the result, when it is done), "Files I own, and why" (no two members own one file), "Order" (this member's side), "Shared interfaces".
3. The first message is `templates/boot.md` with the names filled in.
   - `claude`: suggest one task per member, with the first message as its text. Tell the person: "Press Start on each suggested task." Wait for each member's ready message.
   - `codex`: start one helper per member with the first message. Wait for each answer.
   - `one-agent`: write each note, then do the first role's job yourself. When it ends, update its note, then take the next role. Tell the person which role is working now.
4. Name each member's session with the member's name only (for example `Nova`), and the lead's session `<Lead name> (Lead)`. The handoff reminder finds a member's note from that name, or from `AGENT_ROLE=<Name>` where the app lets you set it. (Session names in the Claude app: not tested.) Write each member's session name into its "Session" section, or send it to the member to write itself. Never edit a note while its member writes it.
5. Run the check. Give the person a table: member, started or stuck, job in one line.

**Brief** ("give Nova this job")
1. If another member owns or is changing a file the job needs, wait, or ask the person.
2. Write the job into "Your job now". Update the files, order or interfaces sections if they change.
3. Tell the member: "New job in your handoff note. Read it and start." (`claude`: as a new suggested task if its session is closed. `codex`: a new helper. `one-agent`: take that role yourself.)
4. Run the check.

**Status** ("who is on"): a table: member, open or closed, first line of "Your job now".

**Stop** ("stop Nova", "close everyone")
1. Never stop the lead.
2. Tell each member: "This session is closing. Update your handoff note now: what is done, what is in progress with the next exact step, open questions. Then stop."
3. When its note has changed, close it (or tell the person which session to close), and write `closed` in its "Session" section.

**Roles** ("add a role", "move testing to Kai"): change the department file, and tell the member: "Your role changed. Read your department file again."

**Check** ("check the team"): run `scripts/check_handoffs.py`, then show the person one table. It checks: every member has a note; every note has 60 lines at most and the nine sections in order; both sides of every Order line match; every interface pointer leads to its provider's note; every "Session" section holds one name or `closed`; the department files have no session column; the mode is one of the three.

## Waves

A person's FIRST build with this kit has two waves at most. The lead plans each wave with the write-plan skill. When a wave closes, the lead makes its report with the wave-report skill.

## Rules

- One job per member, written in its note before it starts. A member with no job waits.
- Start only the members the person asked for.
- Two members never change the same file at the same time.
- The checker gets only the thing to check and how to judge it, never the maker's reasons.
- Only the lead merges into the main branch, and only after the person says yes.
- The team is flat. Only the lead starts members, briefs them and names their files. Every member reports straight to the lead. No member briefs or hands work to another member.
- A member may use up to 3 short helpers for its own job. A helper is never a team member.
- Every member updates its handoff note after each finished job (the handoff skill), and keeps it at 60 lines or fewer.
- Talk to the person in plain words. One fact per sentence.
