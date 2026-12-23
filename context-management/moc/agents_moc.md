---
name: agents_moc
read_when: you design or run an agent: its harness, its context and state, its search, its skills, or what it tells the person.
keywords: [agents, harness, context, state, memory, retrieval, rag, skills, priorities, escalation]
not_for: when to use an agent at all (read thinking_moc).
---
# Working With Agents MOC

**How agents work**
- [[The_Harness_Is_Everything_Around_The_Model]]: the harness = tool running, context control, state, guards, and the loop around the model
- [[Context_Is_What_The_Model_Sees_State_Is_What_It_Knows]]: context = the working set in the window; state = the store outside it; move facts between them on purpose

**Search and retrieval**
- [[Search_Small_Hand_The_Model_Big]]: rank on small chunks; then add the document's title and date, cap hits per document, fetch the neighbours

**Skills**
- [[A_Skill_List_Too_Long_To_Show_Its_Descriptions_Hides_The_Skills]]: too many skill descriptions = names only = skills never picked; keep the list short or split it

**Working with the person**
- [[Sort_Every_Ask_Into_Four_Quadrants_Before_It_Reaches_The_Operator]]: importance = how far it moves cards; urgency = needed now; only Q1 reaches the person; never mention Q4

Back to [[INDEX]]
