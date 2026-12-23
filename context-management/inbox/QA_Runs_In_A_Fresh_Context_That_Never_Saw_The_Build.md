# QA Runs In A Fresh Context That Never Saw The Build
> Every check runs in a fresh window or subagent that never saw the builder's reasoning.

The builder's reasoning is not neutral evidence. It is an argument for the thing it built. A checker who reads it first starts from the builder's answer and looks for agreement. A wrong answer that looks right then gets through.

So every check runs in a window or subagent that starts clean: unit, edge case, end to end, regression, all of it. The checker gets what a stranger would get: the definition of done, the thing that was built, and the way to reach it. It never gets the build chat, the builder's plan or its summary of what it did. If a check can pass only by reading the builder's explanation, the check failed.

The same holds when one session builds and checks. The session that built it does not grade it. It hands the check to a fresh subagent and reads the result.

Source: Sheni Salami, ruling dictated 28 September 2026: "If you receive the reasoning a builder agent followed, you'll be more inclined to agree and not really check adversarially."
Trust: `source kept by the author, not public`
Related: [[QA_Tests_As_The_Client]], [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]], [[An_Eval_Has_Three_Exits_And_Doubt_Goes_Toward_Red]], [[verification_moc]]
Tags: qa, verification, fresh-context, bias
