# Build For Just In Time, Not Just In Case
> Build only the complexity the process has today; add more when the need is real.

A build meets the process at the complexity it has today. If nobody has said that the process needs a many-way decision, a mapping table or layered logic, do not build it.

Why: to add a branch when the second case comes is cheap. To remove a branch that everything else uses is not. A "just in case" part has nothing real to test against, so it is the part most likely to be wrong. It often sits early in the flow, where every later step reads from it.

What to do: a value that nobody has given yet is a fixed value in the one place that needs it, with a note that says who will give it. If you are not sure the complexity is real, ask. Do not build the guess.

Source: Sheni Salami, review of a client build, 3 October 2026: "Build for TODAY, not for LATER."
Trust: `source kept by the author, not public`
Related: [[New_Data_Goes_On_The_Parent_Table_Until_The_Process_Shows_One_To_Many]], [[Elons_5_Step_Process]], [[Questions_Go_Ahead_On_The_Best_Assumption]], [[planning_moc]]
Tags: scope, just-in-time, over-engineering
