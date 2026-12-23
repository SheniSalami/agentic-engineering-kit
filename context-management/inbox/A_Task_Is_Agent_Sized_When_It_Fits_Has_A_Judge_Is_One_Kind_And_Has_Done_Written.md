# A Task Is Agent Sized When It Fits, Has A Judge, Is One Kind And Has Done Written
> Give a coding agent a task only when all four hold: it fits in half the context, it has a check that can fail, it is one kind of work, and done is written first.

A language model has a fixed working memory. Its attention gets worse as that memory fills. It cannot tell a wrong answer from a right one. So a task for a coding agent must be small enough to hold in mind, and it must have an outside judge.

A task is the right size when all four hold. 1. It fits: every file it must change, plus the rules it must keep, fits in about half the agent's context; the other half is room to work. 2. It has a judge: a check exists, or is written first, that can fail and runs in minutes. 3. It is one kind of work: tables, or screens, or AI prompts, but not all three. 4. Done is written before it starts: the input contract and the must-hold rules.

If one fails, split the task. A useful team rule: a card stays at 10 files or fewer and 1,000 changed lines or fewer. That limit is a rule of thumb, not a measured limit; see [[Card_Size_Is_Measured_After_Each_Card_Not_Guessed]].

Source: a lead agent's answer on a client app build, confirmed by Sheni Salami, 15 December 2026: "Confirmed. Keep this last bit as a zettel"
Trust: `source kept by the author, not public`
Related: [[Card_Size_Is_Measured_After_Each_Card_Not_Guessed]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[Build_For_Just_In_Time_Not_Just_In_Case]], [[planning_moc]]
Tags: agents, sizing, cards, verification
