---
name: ideation
description: "Day 1 of a 72-hour build: interviews the person about their app idea, or reads the notes, screenshots or board link (Lucid, Miro) they already made, then writes a one-page brief and logs each gap as a question with a best assumption. Never stops the build for a gap. Use for \"I have an idea\", \"start my app\", \"day 1\", \"ideation\", \"interview me\", \"here are my notes\", \"read my board\", or before the first plan when no brief exists."
---

# ideation

The 72-hour build has three days. Day 1 is ideation and design. Day 2 is planning and building. Day 3 is checking and fixing. This skill is Day 1: it turns the person's idea into a one-page brief. The write-plan skill turns the brief into the first plan on Day 2.

`<their name>` below is the person's name, exactly as they gave it at the start.

## 1. Start from what they already made

Ask first: "Do you have notes, sketches, screenshots or a board for this idea?" Most of the thinking is often done already, outside the repo.

- **Notes or text:** read them in full.
- **Screenshots or photos** (paper sketches too): look at each one. Write down each screen, each button and each word you can read.
- **A board link** (Lucid, Miro or similar): open it in the browser, if your agent has one, and read every card. If you cannot open it, ask for a screenshot or an export of the board.
- **Nothing yet:** do the interview (step 2) from the start.

Never ask for a thing that their material already answers.

## 2. The interview: only the gaps

Ask one question at a time, with the app's pick-one question tool when it has one, or as plain numbered options. Each question has a recommended answer. Ask at most eight questions. Cover only what step 1 did not answer:

1. Who is the one kind of user for the first build? What do they do today without the app?
2. What is the main job: the one path a user must finish for the app to be worth using?
3. What does the user see at the end of that path?
4. Which screens does that path need?
5. What does the first build leave out?
6. What must be true for <their name> to call it done? (The base: the app is live on the internet, a real person signs in, and that person finishes the main job.)
7. How should it look and feel? Apps, colours or words they like. (The kit's design kit gives the parts; this answer picks the mood.)
8. Anything else you want me to know?

Before you ask the person to pick a technical option (a build route, a tool, a service), explain each option in very simple words: what it is, compared to an everyday thing; what it means for them (cost, time, what they can and cannot do); and why you recommend one. Never ask them to pick between names they may not know.

When the person says "just get started", or does not answer: stop asking. Write the best assumption and log it as a question (step 3).

## 3. Write the brief

1. Copy `templates/brief.md` to `plans/YYYY-MM-DD-<app-name>-brief.md`.
2. Fill every part in plain words: short sentences, one fact each, common words. Use their own words where you can, in quotes.
3. **Every gap is a question.** Under "Questions for <their name>", write one `### N.` question per gap, each with `Best assumption:` (what the build will do if no answer comes) and `Why it matters:`. Never stop the build for a gap. With no gaps, write "None.".
4. Keep it to one page: 80 lines at most. Cut detail before you cut a part.
5. Run the check until it prints PASS:
   ```
   python3 .agents/skills/ideation/scripts/check_brief.py plans/<brief>.md --name "<their name>"
   ```

## 4. Hand over

- Show <their name> the brief (as a private artifact if your agent can make one, else say where the file is).
- Ask them to answer the questions in one message, or to say "go with your assumptions".
- Then use the write-plan skill for the first plan. A person's FIRST build with this kit has two waves at most: say so when you hand over.
- Save each lasting decision from the interview as a note with the zettel skill, if it is a rule for the whole build.

## Do not

- Do not add features the person did not ask for. A deeper brief is better; a bigger one is not.
- Do not invent facts about their users. Write a best assumption and log it as a question.
- Do not grade the brief yourself: the check and <their name>'s answers are the judges.
