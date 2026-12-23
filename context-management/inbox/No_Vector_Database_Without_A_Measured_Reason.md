# No Vector Database Without A Measured Reason
> pgvector covers search inside one account; grow the database in a fixed order before you add anything.

Do not add a separate vector database without a measured reason. pgvector, inside the same Postgres, covers search for one account's data.

When the database needs to grow, the order is: 1. Pay for more compute. 2. Add read replicas. 3. Split the data by customer, only if a measurement shows you need it.

Source: Sheni Salami and a lead agent, a client app build, 9 December 2026
Trust: `source kept by the author, not public`
Related: [[The_Database_Stays_Plain_Postgres]], [[Search_Small_Hand_The_Model_Big]], [[safe_building_moc]]
Tags: search, pgvector, scaling, vector-database
