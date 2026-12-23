# New Data Goes On The Parent Table Until The Process Shows One-To-Many
> Each new feature starts as new columns on the parent table; split later, when the process shows that one parent has many.

The data for each new feature starts as new columns on the parent table. A new table needs evidence that one parent really has many of the thing.

The evidence comes from the people who do the work: what they say (on a call, in a message, on a form), or what their data already shows (the history in their tools and app). A guess is not evidence. "Just in case" is not evidence. A table that gets wide is not evidence (see [[Width_Is_Never_A_Reason_To_Split_A_Table]]).

Why: a split made later is a small, known migration, made with real rows. A table made on a guess costs at once: a join, a second write path, a query and a page, for a link that may never come.

Before you split, write down what will start the split, for example "a customer with more than one seat".

Source: Sheni Salami, plan decisions on a client build, 12 October 2026: "We can normalise data after the fact."
Trust: `source kept by the author, not public`
Related: [[Keep_The_Fewest_Tables]], [[Width_Is_Never_A_Reason_To_Split_A_Table]], [[Build_For_Just_In_Time_Not_Just_In_Case]], [[database_moc]]
Tags: database, tables, parent-table, one-to-many, normalisation
