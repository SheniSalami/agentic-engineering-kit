# Put The Database Where The Compute Runs
> Put the database in the same region as the code that calls it, on day one, and reuse one open connection.

A database and the code that calls it pay for the distance between them on every click. On one build, the code ran in the eastern US and the database moved to Europe. A board that was quick went to about 2.5 seconds. The code was fine. Each request crossed the ocean.

Many hosted databases cannot move region. To move, you make a new project, run the schema again, copy the rows and change the connection. That is cheap with eight test rows and expensive with real data. So choose the region on day one: the same region as the code, unless there is a stated reason, such as data that must stay in the EU.

When the two are already far apart, look at the connection first. Opening a connection costs several round trips before the first query (on that build, about 380 ms to open, against about 50 ms per query). Keep one connection open and reuse it, and merge queries where you can. On that build, those two fixes took the board from 2.5 s to under 1 s, with no new spend. Measure again before you pay to move.

Source: a client build, 26 October 2026: load times measured by a build agent (no stored source)
Trust: `untested idea`
Related: [[Every_Build_Gets_The_Same_Six_Tools]], [[The_Database_Stays_Plain_Postgres]], [[Choose_The_Tool_By_The_Constraint_That_Cannot_Move]], [[planning_moc]]
Tags: database, latency, region, performance
