# QA Tests As The Client
> The checker uses the build the way a user would, with a user's inputs, and reports what happens; it does not reason about the code.

The most costly QA mistake is to test as a developer. The checker's job is to act like the user: start the feature the way a user would, with the inputs a user would use, and report what the system does. It is not to open the code and reason about how it was built.

So a checker needs only three things: the scope (the goal), the definition of done, and how to test (the steps). The moment checkers reason as a co-developer, they stop finding the failures a real user would meet.

Testing as the user also lets a person who does not code check a technical build. It checks the outcome, which is the only thing the user cares about.

Source: a team call on QA, 26 June 2026 (no stored source)
Trust: `untested idea`
Related: [[QA_Runs_In_A_Fresh_Context_That_Never_Saw_The_Build]], [[Unit_Edge_Case_End_To_End]], [[Every_Deploy_Is_Clicked_Through_On_The_Live_Site_Before_It_Is_Called_Live]], [[verification_moc]]
Tags: qa, test-as-user, outcome
