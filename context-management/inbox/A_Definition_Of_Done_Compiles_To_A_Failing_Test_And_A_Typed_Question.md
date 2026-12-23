# A Definition Of Done Compiles To A Failing Test And A Typed Question
> A definition of done becomes a spec only when each line is a test that can fail or a question with a typed answer.

A paragraph called "definition of done" is read by one person, who then decides if it was met. Nobody can see that decision or repeat it. So split the paragraph into lines. Keep each line word for word. Give each line a kind: a code check that a command can prove, a yes-or-no question, a scored question, or a manual check.

Freeze the checks once, after one human read. After that, nothing may replace them, and no task goes out whose checks are not frozen. An agent cannot move its own goalposts in the middle of a build. If the text of the definition changes, the frozen checks are stale.

The harness writes the exam, not the builder, because a builder that writes its own test grades its own work. Write the exam before the build, and prove it twice: red now, with nothing built, and green on the real build, every test. A test that cannot pass is a lock with no key: when a builder finds one, it reports it and does not edit it.

Source: Sheni Salami, work on his build harness, September 2026
Trust: `source kept by the author, not public`
Related: [[A_Task_Is_Agent_Sized_When_It_Fits_Has_A_Judge_Is_One_Kind_And_Has_Done_Written]], [[Freeze_A_Repaired_Bug_As_An_Anti_Answer]], [[Shared_Files_Belong_To_The_Harness_Not_The_Builder]], [[planning_moc]]
Tags: definition-of-done, tests, verification, evals
