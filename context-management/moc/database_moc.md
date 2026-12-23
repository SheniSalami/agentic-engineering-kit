---
name: database_moc
read_when: you plan, add, change or review a table, a column, or a link between tables.
keywords: [database, tables, schema, columns, one-to-many, parent table, postgres, naming]
not_for: keys, hosts and search (read safe_building_moc).
---
# Database MOC

**How many tables**
- [[Keep_The_Fewest_Tables]]: as few tables as possible; put more columns on the main entities
- [[New_Data_Goes_On_The_Parent_Table_Until_The_Process_Shows_One_To_Many]]: new feature = new columns on the parent; a new table needs evidence that one parent has many
- [[Width_Is_Never_A_Reason_To_Split_A_Table]]: no column count is a reason to split; split only for a real one-to-many

**Names and columns**
- [[Name_Each_Table_After_Its_Entity]]: a table is named after the one thing it holds
- [[Say_Where_Each_Column_Goes_Before_The_Agent_Builds_The_Schema]]: say which table each column goes in before the agent writes the schema

Back to [[INDEX]]
