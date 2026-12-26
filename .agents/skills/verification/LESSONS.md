# Part 2: Sheni Salami's lessons on checks (15 to 18 December 2026)

This part is Sheni Salami's own work, not Lauren Tan's. He learned these lessons from the rounds of checks on a real app he built, and set them as rules. They are written here in general words, with no details of that app. Trust: `source kept by the author, not public` (his source notes are not in this kit).

## The check rules A to J (18 December 2026)

The kit keeps ONE copy of these rules: `context-management/CHECK_RULES.md`. Read it before you plan, start, judge or close a check, or fix a failed one. The notes behind each rule are listed in `context-management/moc/check_rules_moc.md`. In short, by letter:

- **A to C, before a check:** each card says who touches it; maximum checks only for code that clients touch; split a mixed card first.
- **D, safety:** make a tool safe by taking its power away, proven by one test.
- **E to H, after a failed round:** ask "the app, or a tool?" first; no third round without telling the person why; no vertical patching twice; what a planted fault proves.
- **I, closing a check:** how a green maximum check is merged and closed.
- **J, after a deploy:** click through the live site as a test user, with evidence.

## Two more lessons

These two are not in rules A to J. They come from the same rounds.

- **What fails a card (15 December 2026).** A grader has three ways out for each finding. A real bug fails the card. A must-hold rule that the card does not meet fails the card. Every other finding is a note, to fix when it is cheap. A safety gap is never a note: it fails the card.
- **Planted faults stay in a copy, with no network (17 December 2026).** A planted fault goes only in a copy of the code, never in the builder's real files, not even for a short time. The copy runs with the network locked, so that a fault run can never reach a live service, a real database or a real key. Each planted fault gets a fresh copy, made with `mktemp -d -t kit-copy-XXXXXX`. A delete is a write that can hit the wrong path, so the delete guard (`tools/hooks/delete_guard.py`) refuses every delete by any agent, except inside a kit-copy folder in the system temp folder. A grader may clean up its own copies there, and nothing else.
