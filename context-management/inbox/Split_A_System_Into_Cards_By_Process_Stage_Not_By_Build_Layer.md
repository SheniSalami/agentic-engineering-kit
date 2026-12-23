# Split A System Into Cards By Process Stage, Not By Build Layer
> Cut a feature into cards by the stretch of the process one test run can follow, not by data, screens and automations.

A feature has small layers: a few new columns, the screens that show them, some automations, sometimes an agent. A card per layer is a card nobody can check on its own.

Checks are the slowest step. A tester does not think "test the database, then test this automation". A tester walks the process in the order it happens. So cut the work the same way: each card is one stretch of the process that one test run can follow from end to end, and it holds every layer that stretch needs.

Fewer cards is better. Start with one card for the whole feature. Add a card only where one stretch must be checked before the next one can be tested, or where the process branches. Most features need one to three cards. Four is a hard maximum, not a target.

The build order (process, data, screens, automations, agents) still orders the work inside a card. Then the card's definition of done, its test script and its test run all describe the same stretch of the same process.

Source: Sheni Salami, dictated 11 October 2026
Trust: `source kept by the author, not public`
Related: [[Data_Then_Surface_Then_Automation_Then_Agents]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[A_Task_Is_Agent_Sized_When_It_Fits_Has_A_Judge_Is_One_Kind_And_Has_Done_Written]], [[planning_moc]]
Tags: cards, planning, process, testing
