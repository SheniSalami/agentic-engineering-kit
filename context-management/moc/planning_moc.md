---
name: planning_moc
read_when: you write a plan, cut work into cards or waves, pick tools, or decide what to ask the person.
keywords: [plan, cards, waves, definition of done, acceptance criteria, tools, scope, blocker, assumptions]
not_for: how to check a card (read verification_moc); tables (read database_moc).
---
# Planning MOC

**The plan**
- [[Every_Plan_Has_Ten_Parts_In_One_Order]]: ten parts in one order, exactly five acceptance criteria, then the questions
- [[Plan_Questions_Are_Plain_Text_With_One_Notes_Box]]: questions as plain text, recommended option marked; one notes box; Run the plan / Changes

**Cards**
- [[Split_A_System_Into_Cards_By_Process_Stage_Not_By_Build_Layer]]: one card = one stretch of the process one test run can walk; fewest cards; four at most
- [[A_Task_Is_Agent_Sized_When_It_Fits_Has_A_Judge_Is_One_Kind_And_Has_Done_Written]]: fits in half the context, has a judge that can fail, one kind of work, done written first
- [[Card_Size_Is_Measured_After_Each_Card_Not_Guessed]]: record size, rounds to green and later bugs per card; grow cards while they pass first time
- [[Every_Card_Says_Who_Touches_It_Before_Any_Check]]: one line per card, "Touched by: clients" or "Touched by: team only"; no line, no maximum check
- [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]]: turn each line of "done" into a test that can fail or a typed question; freeze it before the build

**Waves**
- [[Wave_Fan_Out_Orchestration]]: a contract step (not a wave) freezes the contracts; each wave = parallel agents in own worktrees; merge between waves

**Tools**
- [[Choose_The_Tool_By_The_Constraint_That_Cannot_Move]]: filter tools by the one constraint that cannot move, then compare features
- [[Every_Build_Gets_The_Same_Six_Tools]]: the same six base tools on every build; only the ones you already have drop out
- [[Put_The_Database_Where_The_Compute_Runs]]: database region = compute region, chosen on day one; reuse one connection before you move anything

**Scope**
- [[Build_For_Just_In_Time_Not_Just_In_Case]]: build for today's process; a value nobody gave yet is a fixed value with a note

**Working with the person**
- [[A_Blocker_Is_An_Alert_Not_A_Stop]]: report the blocker and what it blocks, then keep building everything it does not touch
- [[Questions_Go_Ahead_On_The_Best_Assumption]]: build on the best assumption, write it in the assumptions list, send the list before the call

Back to [[INDEX]]
