# Check rules A to J

Read before you plan, start, judge or close a check round, or fix a failed one.
The notes behind each rule: [[check_rules_moc]]. These rules are the author's, made general for any app. Keep the rule letters: other files point at them.

Words used here:
- A card is one piece of planned work with its own check.
- A minimum check: "Each card gets the minimum check: a grader in a fresh window, the tests, and pass, fail or could not check." (the kit's first plan, kit-examples/plans/2026-12-18-agentic-engineering-kit.md, "How it is checked")
- Rule B's "no fresh checkers" means no extra checkers and no rounds beyond that one grader. (The Lead's reading, 23 December 2026.)
- A maximum check adds fresh checkers, a free hunt (a search for new safety holes, with faults planted in a copy) and repeat rounds until green.
- The lead is the agent window that runs the plan. The person is the human who owns the app.

## Before a check
- A. Every card says who touches it, in one line, before any check: `Touched by: clients` (a user's request or data goes through the code: the server, the screens, the database rules, file reading, any scoring) or `Touched by: team only` (tools on the team's own computer: test runners, the test robot, deploy and setup scripts, check tools, the task board). No line: no maximum check. Keep both lines word for word: the round guard reads them. [[Every_Card_Says_Who_Touches_It_Before_Any_Check]]
- B. Maximum checks are for user-touched code only. A team-only tool is checked at the minimum level, always: no fresh checkers, no free hunt, no rounds. [[Maximum_Checks_Are_Only_For_Code_The_User_Touches]]
- C. A mixed card is split before any check. A fail in the tool part never blocks, fails or uses a round on the user part. [[A_Mixed_Card_Is_Split_Before_Any_Check]]

## Safety
- D. "Safety is never waived" means the app and the real risks: the live database, the keys, the person's running copy of the app, any old or test project that still holds real data, and real users' data. A tool that can reach one of them is made safe by taking its power away (a lock, a container, a user with fewer rights, no keys in reach), proven by one test that tries the forbidden thing and fails. Never by a longer list of forbidden things. [[A_Tool_Is_Made_Safe_By_Taking_Its_Power_Away]]

## After a failed round
- E. The lead asks first: is the failing thing the app, or a tool around it? A tool: the rounds stop. [[After_A_Failed_Round_Ask_App_Or_Tool_First]]
- F. A card that fails twice gets no third round until the lead has told the person what kind of thing keeps failing, and whether the check is worth its cost. [[A_Card_That_Fails_Twice_Gets_No_Third_Round_Before_The_Person_Hears_Why]]
- G. No vertical patching twice: the second time the fix is "add one more case to a list, a scan or a guard", no round reruns until the person has a numbered menu of horizontal options (take the power away; take the target away; fixed data in place of free input; pin by fingerprint; a ready-made tool; change the contract), each with what it removes, costs and leaves open, and a recommendation. Measure the lines of guard code, the pattern checks and the self-test cases before and after: a good pick makes them go down. [[No_Vertical_Patching_Twice]]
- H. Free hunt: a newly planted safety fault fails a card only when the hole works on the code as it is. One that needs a code change first is a fix item for the next round. [[A_Planted_Fault_Fails_A_Card_Only_When_The_Hole_Works_Now]]

## Closing a check
- I. A green maximum check: the lead of that work commits, pushes and reports to the main lead. The main lead merges, closes the windows of that work and deletes the branch (only when main holds every commit and the folder has no unsaved work; copy the work's team notes first), then reports to the person. A card that is not green is never merged or closed this way. [[A_Green_Maximum_Check_Is_Committed_Merged_And_Closed]]

## After a deploy
- J. After EVERY deploy to the live site, the lead clicks through the real site as a made-up test user: phone width (390 px) and desktop width (1280 px), every main path of what was deployed, WITH saves, on a test record kept for live checks only. The evidence goes to the person: the list of each step pressed and what was seen, one screenshot per step, and the request log (only the app's own server called, no console error). A deploy is never reported as live without it. A failed step: roll back or switch the feature off, and tell the person. [[Every_Deploy_Is_Clicked_Through_On_The_Live_Site_Before_It_Is_Called_Live]]

## Enforced
- A grader brief for a maximum round starts with the lines "Level: maximum" and "Plan: <path>". Before the round, the agent runs `python3 tools/hooks/max_round_guard.py <plan.md>`. Exit 0 means the round may start; exit 2 means it is refused, with the reason on stderr. The guard refuses a plan that lacks the line `Touched by: clients` (rules A and B). In Claude Code, the same guard runs as a hook before a subagent starts, and refuses a brief with "Level: maximum" whose plan lacks that line.

Source: Sheni Salami, rules A to J, set on a client app build, 17 and 18 December 2026; made general for the kit on 23 December 2026.
