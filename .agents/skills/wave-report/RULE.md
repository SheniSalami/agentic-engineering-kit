# Rule: every wave closes with a "What went down" page

Put this rule in the repo's rules file (AGENTS.md or the house rules folder). Point it at the wave-report skill.

**The rule.** After EVERY wave of a plan closes, the Lead makes one private page called "<plan name> - Wave <n>: What went down". The Lead uses the wave-report skill, and sends the person the link.

**What the page must do.**
- Four sections, in this order, each with its own background colour: Bottom line; What is done; What comes next; What I need from you.
- Each heading is a full sentence that gives the whole point of its section.
- "What is done" has one short line per item. The person taps a line to see the proof.
- "What I need from you" has one numbered box per action: what to do, the text to paste, and what the person should see.
- ASD-STE100 from start to end. File paths and IDs go only in the closed Receipts row at the end.
- During the wave, the Lead writes its own decisions in a decisions file. The Lead asks for sign-ins and clicks only on this page, and only when the wave's work is done.

**The judge.** The skill's page check must print PASS, and the phone check must pass at 390 px, before the page goes to the person.

One line for AGENTS.md:

```
- After every wave of a plan closes, make its "<plan name> - Wave <n>: What went down" page with the wave-report skill (.agents/skills/wave-report/), and send the person the link.
```
