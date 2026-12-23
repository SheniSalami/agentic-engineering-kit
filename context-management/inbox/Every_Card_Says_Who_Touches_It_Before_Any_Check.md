# Every Card Says Who Touches It Before Any Check
> Every card has one line before any check, "Touched by: clients" or "Touched by: team only"; no line, no maximum check.

Every card says who touches it, in one line, before any check is planned or run.

"Touched by: clients" means a user's request or data goes through the code: the app's server, its screens, its database rules, its file reading, its scoring. "Touched by: team only" means tools on the team's own computer: test runners, the test robot, deploy and setup scripts, check tools, the task board.

A card with no line gets no maximum check. Write the line in the card's plan first. The round guard (tools/hooks/max_round_guard.py) refuses a maximum round on a plan without "Touched by: clients". Keep the two lines word for word, because the guard reads them.

Source: Sheni Salami, a client app build, 18 December 2026 (rule A)
Trust: `source kept by the author, not public`
Related: [[Maximum_Checks_Are_Only_For_Code_The_User_Touches]], [[A_Mixed_Card_Is_Split_Before_Any_Check]], [[A_Tool_Is_Made_Safe_By_Taking_Its_Power_Away]], [[planning_moc]], [[check_rules_moc]]
Tags: verification, touched-by, cards
