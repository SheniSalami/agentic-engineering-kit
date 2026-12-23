# An Eval Has Three Exits, And Doubt Goes Toward Red
> A check ends in pass, warn and continue, or redo; when the grader is not sure, the answer moves toward redo, never toward pass.

A pass-or-fail check makes every miss either ignored or fatal. Some misses mean redo. Some mean "warn after the fact, but continue". So a check has three exits: green is pass, amber is warn and continue, red is redo.

Doubt goes toward red. A pick the grader is not sure of never stays as it was. With high confidence (0.70 or more) it stands. With middle confidence (0.30 to 0.70) it moves one step toward red. With low or no confidence it is red.

On the first live runs, every finding came back red, because the grader knew only that a rule was broken, not what a miss costs. The fix was not a better prompt. It was a written severity for each rule, set by the person: some rules block, the rest warn. Code applies it after the grader: a block is always red, a warn is never above amber.

The severity lives with the rule, in the person's words, and the check reads it from there. When a rule changes, the rule file changes and the checks are made again. A check never says what the rule does not.

Source: Sheni Salami, an amendment to his build plan, 20 September 2026, and the severity change of 23 September 2026
Trust: `source kept by the author, not public`
Related: [[Could_Not_Check_Is_Not_The_Same_As_Found_Nothing]], [[QA_Runs_In_A_Fresh_Context_That_Never_Saw_The_Build]], [[Corrections_Are_The_Corpus]], [[verification_moc]]
Tags: evals, traffic-light, severity, verification
