# Context Is What The Model Sees, State Is What It Knows
> Context is what the model looks at in this call; state is everything the agent knows but is not looking at now.

Models forget between calls. Anything the agent must remember lives outside the model: in a database, in files, in a task record, in a handoff note. That splits an agent's memory in two.

Context is the working set in the window for this call: the instructions, the list of tools, the tool results, the recent messages. State is the lasting store that the agent can read from but is not looking at now. Context costs space, so the harness keeps deciding what to bring in from state and what to move back out.

Agents get lost when the two are mixed up. They drown in old history that should have gone, or they act blind to a fact that sat in state and was never loaded. Treat context as a small cache over the true store.

Source: Sheni Salami, his article "How to Become an Applied AI Engineer" (Varick Agents, 2026); no stored copy
Trust: `untested idea`
Related: [[The_Harness_Is_Everything_Around_The_Model]], [[Search_Small_Hand_The_Model_Big]], [[A_Skill_List_Too_Long_To_Show_Its_Descriptions_Hides_The_Skills]], [[agents_moc]]
Tags: context, state, memory, agents
