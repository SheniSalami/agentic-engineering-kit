# The Database Stays Plain Postgres
> Use standard SQL and standard extensions only, so any Postgres host can take the database.

Keep the database plain Postgres, with standard SQL, so that any Postgres host can take it. Standard extensions such as pgvector are fine.

Do not use a feature that only one host offers for core data. Then a move to another host is a copy, not a rebuild.

Source: Sheni Salami and a lead agent, a client app build, 9 December 2026
Trust: `source kept by the author, not public`
Related: [[One_Module_Per_Outside_Service]], [[No_Vector_Database_Without_A_Measured_Reason]], [[Width_Is_Never_A_Reason_To_Split_A_Table]], [[safe_building_moc]]
Tags: portability, database, postgres
