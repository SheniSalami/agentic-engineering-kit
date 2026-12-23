# A Guard That Covers One Layer Of Three Is Not A Guard
> A guard protects a value only if every path to that value has it; check a guard by listing the paths, not by reading the guard.

Two customers each had a contact with the same first name. The tool marked that first name as "ambiguous" and refused to match on it, because a guess between two equal claims is worse than no answer. But the guard was written in one layer, where the clash was first seen. Three layers could see a person's name. The exact-match layer matched the bare first name anyway. The fuzzy-match layer scored it high enough to pass and returned the wrong customer.

Nothing was bypassed. The guard was right, on the one path it covered. A guard is not a property of the value it protects. It is a property of every path that can reach that value. A new layer adds a new door, and an old guard does not extend itself to it. The fix was the same guard in every layer.

So check a guard by listing the paths into the protected value, never by reading the guard again. And note that every test written at the guarded layer passes, which is why a partial guard lives on until an eval finds it.

Source: Sheni Salami, rebuild of a name-matching tool, 26 August 2026
Trust: `source kept by the author, not public`
Related: [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]], [[A_Tool_Is_Made_Safe_By_Taking_Its_Power_Away]], [[No_Vertical_Patching_Twice]], [[verification_moc]]
Tags: guards, coverage, safety, evals
