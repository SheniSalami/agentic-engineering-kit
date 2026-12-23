# Search Small, Hand The Model Big
> Rank search results with small chunks, then give the model the whole passage around each hit and where it came from.

Small chunks rank well, because each one is about one thing. They answer badly, because a chunk often starts mid-thought and does not say where it came from. So after ranking, widen what the model reads, without changing what was ranked.

Three steps after ranking, in this order. 1. Join each top chunk to its document, so the model gets the title, the summary, the date and the link next to each quote and can cite it. 2. Cap the hits per document at two or three, so one long document cannot fill every top place. 3. Fetch the neighbours: the chunk just before and just after each hit, merged where they overlap, so the model reads the whole passage.

Experts call this small-to-big retrieval, or parent-document retrieval. In Postgres, the neighbour fetch is one self-join on the document id and the chunk number.

Source: worked through with Sheni Salami, 16 November 2026, from his earlier search builds
Trust: `source kept by the author, not public`
Related: [[Context_Is_What_The_Model_Sees_State_Is_What_It_Knows]], [[No_Vector_Database_Without_A_Measured_Reason]], [[The_Harness_Is_Everything_Around_The_Model]], [[agents_moc]]
Tags: rag, retrieval, search, chunks
