# Width Is Never A Reason To Split A Table
> A wide table is fine, because Postgres stores large values outside the row (TOAST).

Width is never a reason to split a table, at any number of columns. Old limits such as "50 columns" or "30 fields on a form" do not apply.

Why: Postgres TOAST (its way to store large values outside the row) keeps a wide row cheap.

Split a table only for a one-to-many or many-to-many link that the process shows. See [[New_Data_Goes_On_The_Parent_Table_Until_The_Process_Shows_One_To_Many]].

Source: Sheni Salami, answer on table width, 10 December 2026: "TOAST is paramount. Width is not a reason to split."
Trust: `source kept by the author, not public`
Related: [[New_Data_Goes_On_The_Parent_Table_Until_The_Process_Shows_One_To_Many]], [[Keep_The_Fewest_Tables]], [[The_Database_Stays_Plain_Postgres]], [[database_moc]]
Tags: database, tables, width, postgres
