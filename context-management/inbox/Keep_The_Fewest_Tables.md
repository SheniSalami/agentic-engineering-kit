# Keep The Fewest Tables
> The main entities carry more columns, so the database has as few tables as possible.

This is the main rule for tables. Keep the smallest number of tables. To do this, put more columns on the main entities.

Each extra table costs at once: a join, a second write path, another query and another page. One table is one place where the team looks.

Source: Sheni Salami, his database table rules, dictated 25 September 2026; the cost of a table from a ruling of 12 October 2026
Trust: `source kept by the author, not public`
Related: [[New_Data_Goes_On_The_Parent_Table_Until_The_Process_Shows_One_To_Many]], [[Width_Is_Never_A_Reason_To_Split_A_Table]], [[Name_Each_Table_After_Its_Entity]], [[database_moc]]
Tags: database, tables, schema-design
