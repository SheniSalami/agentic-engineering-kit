# A Mixed Card Is Split Before Any Check
> A card that holds both user-touched code and a team tool is split before any check, so a tool fail never blocks the user part.

A card that holds both code that users touch and a tool for the team is split before any check: the user part and the tool part become separate cards.

A fail in the tool part never blocks the user part, never fails it and never uses one of its rounds.

Source: Sheni Salami, a client app build, 18 December 2026 (rule C)
Trust: `source kept by the author, not public`
Related: [[Every_Card_Says_Who_Touches_It_Before_Any_Check]], [[Maximum_Checks_Are_Only_For_Code_The_User_Touches]], [[After_A_Failed_Round_Ask_App_Or_Tool_First]], [[check_rules_moc]]
Tags: verification, cards, split
