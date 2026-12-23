---
name: check_rules_moc
read_when: you plan, start, judge or close a check round, or fix a failed one: the notes behind rules A to J.
keywords: [check rules, rules a to j, verification, maximum check, minimum check, round, touched by, free hunt, merge, deploy]
not_for: the wider notes on tests and evals (read verification_moc).
---
# Check Rules MOC

**Before a check**
- [[Every_Card_Says_Who_Touches_It_Before_Any_Check]]: rule A: one line per card, "Touched by: clients" or "Touched by: team only"; no line, no maximum check
- [[Maximum_Checks_Are_Only_For_Code_The_User_Touches]]: rule B: maximum checks only for user-touched code; team tools always minimum: no fresh checkers, no free hunt, no rounds
- [[A_Mixed_Card_Is_Split_Before_Any_Check]]: rule C: split a mixed card first; a fail in the tool part never blocks, fails or uses a round on the user part

**Safety**
- [[A_Tool_Is_Made_Safe_By_Taking_Its_Power_Away]]: rule D: take the tool's power away (lock, container, fewer rights, no keys); one test tries the forbidden thing and fails

**After a failed round**
- [[After_A_Failed_Round_Ask_App_Or_Tool_First]]: rule E: first question after a fail: the app or a tool around it? a tool: the rounds stop
- [[A_Card_That_Fails_Twice_Gets_No_Third_Round_Before_The_Person_Hears_Why]]: rule F: two fails = stop; tell the person what kind of thing keeps failing and if the check is worth its cost
- [[No_Vertical_Patching_Twice]]: rule G: second "add one more case" fix = stop; give the person a menu (power, target, fixed data, fingerprint, ready tool, contract)
- [[A_Planted_Fault_Fails_A_Card_Only_When_The_Hole_Works_Now]]: rule H: free hunt: a hole that works on today's code fails the card; one that needs a code change is a fix item

**Closing a check**
- [[A_Green_Maximum_Check_Is_Committed_Merged_And_Closed]]: rule I: green = commit, report, merge, close the work's windows, delete the branch only when main holds every commit

**After a deploy**
- [[Every_Deploy_Is_Clicked_Through_On_The_Live_Site_Before_It_Is_Called_Live]]: rule J: after each deploy: click the live site as a test user, phone and desktop, with saves; evidence or it is not live

The rules in one list: [[CHECK_RULES]].

Back to [[INDEX]]
