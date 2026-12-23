# Freeze A Repaired Bug As An Anti-Answer
> Keep each fixed bug's wrong output as an answer the code must not give, so a fix can never quietly undo itself.

A fixed bug is usually recorded in a commit message and a lessons file. Neither one runs. Nothing checks it again, so the fix holds only until someone changes the code near it.

An anti-answer makes the fix a test row. Store the wrong output as the expected result "mismatch". The row passes only while the code does not give that output. If the bug comes back, the row fails.

Anti-answers also balance the test set. A set built only from correct behaviour can say only yes, and a "fix" that says yes to everything scores perfect on it. Each real bug you fix is a free, honest, already-checked "no" example: you already paid for it.

Source: Sheni Salami, rebuild of a name-matching tool, 26 August 2026
Trust: `source kept by the author, not public`
Related: [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]], [[Corrections_Are_The_Corpus]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[verification_moc]]
Tags: evals, regression, anti-answer, tests
