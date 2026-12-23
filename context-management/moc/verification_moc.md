---
name: verification_moc
read_when: you plan, run or judge a check, a test or an eval, or you deploy to the live site.
keywords: [verification, qa, tests, evals, fresh context, grader, safety, maximum check, deploy, click-through]
not_for: the rules A to J in one list (read check_rules_moc and CHECK_RULES.md); what to do after a fail (read iteration_moc).
---
# Verification MOC

**Who checks**
- [[QA_Runs_In_A_Fresh_Context_That_Never_Saw_The_Build]]: the checker gets the definition of done and the built thing, never the build chat or the builder's reasoning
- [[QA_Tests_As_The_Client]]: test like a user, with the scope, the definition of done and the steps; not like a developer

**Results**
- [[An_Eval_Has_Three_Exits_And_Doubt_Goes_Toward_Red]]: green / amber / red; low confidence moves one step toward red; the person sets each severity
- [[Could_Not_Check_Is_Not_The_Same_As_Found_Nothing]]: report "could not check" apart from "checked, found nothing"; only the second may say "none"

**Tests and evals**
- [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]]: a believable wrong answer has no signature per call, only a rate; run an eval over real inputs
- [[A_Guard_That_Covers_One_Layer_Of_Three_Is_Not_A_Guard]]: list every path into the protected value; a guard on one path of three leaks through the others
- [[Freeze_A_Repaired_Bug_As_An_Anti_Answer]]: store the bug's wrong output as an expected "mismatch" row; it fails if the bug comes back
- [[Vibe_Checks_Dont_Scale_Evals_Do]]: looking at a few outputs is not testing; run a measured eval over many cases
- [[Unit_Edge_Case_End_To_End]]: unit = one part alone; edge case = try to break it; end to end = the whole chain from the trigger

**Safety**
- [[A_Tool_Is_Made_Safe_By_Taking_Its_Power_Away]]: take the tool's power away (lock, container, fewer rights, no keys); one test tries the forbidden thing and fails

**Check levels**
- [[Maximum_Checks_Are_Only_For_Code_The_User_Touches]]: maximum checks only for user-touched code; team tools always minimum: no fresh checkers, no free hunt, no rounds

**After a deploy**
- [[Every_Deploy_Is_Clicked_Through_On_The_Live_Site_Before_It_Is_Called_Live]]: after each deploy: click the live site as a test user, phone and desktop, with saves; evidence or it is not live

Back to [[INDEX]]
