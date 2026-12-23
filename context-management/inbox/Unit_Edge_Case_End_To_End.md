# Unit, Edge Case, End To End
> A unit test checks one part alone, an edge case tries to break it, and an end-to-end test runs the whole chain, including the button that starts it.

Three kinds of test, three aims. A unit test checks one part alone, such as one automation run by hand. An edge case is a planned try to break it: missing, misspelled or badly formed inputs, like the mess real users make. An end-to-end test runs the whole chain, from the start of the process to the end.

The rule that is not obvious: when does a test become end to end? More than one automation is end to end. So is one automation plus the screen, button or trigger that calls it. If you press a button on a screen and check what the automation did, that is end to end, because you test the hand-off too.

Mark each test run with its kind. A green unit test and a green end-to-end test make very different promises about the user's real path.

Source: a team QA guide, 26 June 2026 (no stored source)
Trust: `untested idea`
Related: [[QA_Tests_As_The_Client]], [[Vibe_Checks_Dont_Scale_Evals_Do]], [[QA_Runs_In_A_Fresh_Context_That_Never_Saw_The_Build]], [[verification_moc]]
Tags: tests, unit, edge-case, end-to-end
