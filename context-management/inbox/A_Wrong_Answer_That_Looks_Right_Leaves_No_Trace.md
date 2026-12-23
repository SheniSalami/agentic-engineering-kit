# A Wrong Answer That Looks Right Leaves No Trace
> A fault that gives believable output shows up only as a rate over many inputs, so it needs an eval, not one test.

On one matching tool, a text parser cut a list item at a hyphen with no spaces round it. "new-tasks" became the bare word "new", and the tool learned that any title with the word "new" belonged to one customer. The same fault made other plain words ("non", "short", "final", "30") into live match rules. There were 83 junk rules in use for months. Removing them all lost zero correct matches.

It lasted because it never looked like a bug. Nothing crashed. Every call still returned a real customer, which is exactly what a right answer looks like. Reading the code did not find it either: the code did what it said, on an input nobody pictured.

A fault that gives believable output has no sign you can see one call at a time. It has only a rate, and a rate belongs to many calls. That is why you need an eval, not only a test: a test checks a failure someone already imagined; an eval runs many real inputs and shows the spread. When you fix such a fault, freeze it as an example (see [[Freeze_A_Repaired_Bug_As_An_Anti_Answer]]).

Source: Sheni Salami, rebuild of a name-matching tool, 26 August 2026
Trust: `source kept by the author, not public`
Related: [[Vibe_Checks_Dont_Scale_Evals_Do]], [[Freeze_A_Repaired_Bug_As_An_Anti_Answer]], [[A_Guard_That_Covers_One_Layer_Of_Three_Is_Not_A_Guard]], [[verification_moc]]
Tags: evals, silent-failure, tests
