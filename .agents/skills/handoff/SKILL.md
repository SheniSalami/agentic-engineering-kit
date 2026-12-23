---
name: handoff
description: "Writes or updates this window's handoff note so a fresh window can resume at once. Use for \"/handoff\", \"write your handoff\", \"update your note\", \"checkpoint\", before a context clear or a closed tab, after each finished job, or when the end-of-turn reminder asks for it."
user-invocable: true
allowed-tools: Read, Write, Edit, Bash(git *), Bash(python3 *)
---

# Handoff

## Write or update the note

1. Find the note: run `python3 <this skill's folder>/scripts/handoff_nudge.py --where`. It prints the note, the template and the line limit. Use exactly those. In a tool that gives the script no window name, use the note your team rules name.
2. Read the note as it stands. Keep the "Your job now" block as the lead wrote it. If the job is finished, add "(done: see Done)".
3. Get the facts from git and not from memory: `git status --short`, `git log --oneline -10`, and whether the branch is pushed and in main.
4. Fill the template's own sections, in its order:
   - **Done:** each finished job with its proof: commit hash, file or link.
   - **State:** committed, pushed, in main, live. Four separate answers. If the template has no such section, put this line under Done.
   - **In progress:** the job and the next exact command.
   - **Open questions:** what waits, and on whom.
   - **Blockers:** permissions, sign-ins, limits.
5. Stay inside the line limit: remove old finished items first. If the note is already far over the limit (a long lead note), do not rewrite it. Update only its top block.
6. Nothing changed since the last note: write that in one line with the time.
7. Facts only. No reasoning and no story. No keys or passwords. Do not message anyone just to say that the note was updated.

## Resume from a note

Run `--where` and read that note. If it is marked "(new)", list the other notes in the same folder, newest first, and read the one for this branch. Then run its next exact step.

## The reminder

`scripts/handoff_nudge.py` runs at the end of each turn. It asks for an update when the note is over 45 minutes old and this window changed something since. See README.md.
