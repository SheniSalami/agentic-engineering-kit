---
name: write-plan
description: "Writes a plan for the person's yes in the house shape (ten parts in one order, exactly five acceptance criteria, \"Questions for <their name>\" with one notes box and the Run the plan / Changes buttons), checks it, makes the plan page with tools/plan_page.py and shares it as a private artifact or a file. Use for \"write the plan\", \"plan the build\", \"plan wave N\", \"make a plan page\", or before any build that needs the person's approval."
---

# write-plan

Writes a plan that the person can read on a phone, mark up in one notes box, and send back with one button. The shape is a rule. Read `context-management/INDEX.md` and the planning map first, if they exist.

`<their name>` below is the person's name, exactly as they gave it at the start (spaces, accents and one-letter names all work). Use it in every heading and question.

## Waves

- A person's FIRST build with this kit has **two waves at most**. Plan wave 1 in detail and wave 2 in outline. Plan wave 2 in detail after wave 1 teaches you.
- A later build may have more waves, but keep each wave small enough to check in one fresh window.

## The ten parts, in this order (each one a `##` heading)

| # | Part | What goes in it |
|---|---|---|
| 1 | Bottom line | 3 to 6 bullets: what the person can do when it is built, who notices, which wave this is, what <their name> must decide. The BLUF (bottom line up front: the answer first, then the reasons). |
| 2 | Context | <their name>'s own words (quoted), the facts from the code and the raw data with counts, what was ruled out. |
| 3 | The flow | How the FINISHED feature works when it runs, step by step, from the person's first action to what they see. Never the team's next steps, builds or checks (those go in part 8). One table `# \| Step \| Kind \| Where`. Code names the script or route; LLM names the model and where it runs; HITL (human in the loop: it waits for a person) names who acts. Sub-tables (`###`) only for more paths of the same feature. |
| 4 | Strategic assumptions | `<answer> comes from <parts>, joined by <rule>, because <fact in the data>`. |
| 5 | Process assumptions | `IF <situation> → THEN <what the code does>`. |
| 6 | Input contract | What can really arrive, what cannot (notes only). Build plans only. |
| 7 | Must-hold rules | M1 safety (always), M2 who sees what, then the rest; each with named tests. Then `### The answer key (written before the code)`: case, expected, source. Build plans only. |
| 8 | How it is checked | The checks at the plan's verification level, each with its outside judge (a test, a tool or real data, never the builder's own opinion). `### The size record` for card plans. |
| 9 | Acceptance criteria (definition of done) | Exactly five numbered points. Each is a command or a click, with what <their name> should see. |
| 10 | Questions for <their name> | Numbered `###` questions, each with `Why:`, `Pick one:` or `Pick any:`, `[x]` on the recommended option. Last question: "Anything else to change?" (free text). |

A plan that builds nothing writes `Kind: research` (or `decision`, `report`) on its own line and leaves out parts 6 and 7.

## Steps

1. **Find the facts first.** Read the brief (from the ideation skill), the handoff note or the ask. Then read only the notes the task needs. Count from the code and the raw data; never plan from a summary when the raw source is there.
2. **Copy the template:** `tools/plan_template.md` to `plans/YYYY-MM-DD-<short-name>.md`. Fill the status block and the five level lines (verification level, maximum trigger, board card, safety tests, touched by). "Touched by" is `clients` when a user's request or data goes through the code, or `team only` for tools on the person's own computer.
3. **Write the ten parts** in plain words: short sentences, one fact each, common words, no file paths in the prose (paths go in tables or receipts). When a fact is missing, write the best assumption and log it as a question. Do not stop to ask.
4. **Run the checks** from the repo root, until each passes:
   - `python3 tools/plan_page.py plans/<plan>.md --name "<their name>"`. It refuses (exit 2, the reason on one line) a plan with a part missing, extra or out of order, acceptance criteria that are not exactly five, or bad questions or level lines. Fix the plan and run it again. On exit 0 it writes `plans/<plan>.html`. Never edit the `.html` by hand.
   - Then `python3 tools/plan_checks/run_checks.py plans/<plan>.md`: one PASS or WARN line per check (the assumptions in order; the flow table's Kind and Where). It never refuses. Fix each WARN, or name it to <their name>.
5. **Test the page at phone width** (390 px), if you can open a browser: type in the notes box, reload, see the notes come back; press "Run the plan" and "Changes" and read the copied text. No sideways scroll.
6. **Share the page.**
   - Your agent can make artifacts: publish `plans/<plan>.html` as a **private** artifact. For a new version, republish the same artifact.
   - Your agent cannot make artifacts: tell <their name> where the file is (`plans/<plan>.html`, to open in a browser; the `.md` is the plain-text copy).
7. **Send <their name> the link or the file path** with a short plain-words summary and what you need from them.

## When <their name> answers

- A message that starts with `RUN THE PLAN:` (the "Run the plan" button), or any other yes on the plan: do NOT build in this window. Take each recommended answer unless their notes say otherwise. Write their answers into the plan's Status line and questions. Make the page again and share the same page. Then use the handoff skill to write the handoff note: the state, the inputs, the decisions, the first exact step, and the rules that matter. Then tell <their name> it is safe to start a fresh window, and give them ONE message to paste there. Start no build, helper, deploy or spending before that. In this window a guard refuses every file write outside `plans/` and the handoff note. It lifts only when <their name> writes the whole line "build in this window".
- When the first exact step makes the app from a starter template, check whether the starter writes its own rules file for agents. For example, create-expo-app writes `app/AGENTS.md`, which says to use Expo Router with routes in `src/app/`. Where that file and the plan name different file paths or tools, the plan wins: the handoff note says so, and a short local note tells every agent.
- The paste-in message for the fresh window, and every builder brief, never starts a line with `RUN THE PLAN:`. That line is the person's yes, and the guard reads it. Quote it inside a sentence if you must name it.
- A message that starts with `CHANGE THE PLAN:` (the "Changes" button): change the `.md`, run step 4 again, share the same page again, and send the link. Do not start any build.

## Do not

- Do not use option boxes or a copy button per question. The page builder draws the questions as plain text with one notes box.
- Do not grade the plan yourself: the page builder, the two plan checks and the phone-width test are the judges.
- Do not start a build, a helper or any spending before <their name>'s yes, and never in the window where the plan was approved.
