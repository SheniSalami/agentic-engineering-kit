# The Harness Is Everything Around The Model
> A model is not an agent; the harness (tools, context, state, guards and the loop) turns a model call into one.

A model can reason, sort, write and decide. It cannot safely act inside a business by itself. The system that lets it act is the harness: everything around the model that turns a model call into a working agent.

The harness has five parts. Tool running: the model asks for an action in a fixed format; the harness checks it, runs it and gives back the result. Context control: everything in the window costs space, so the harness decides what the model sees now, what is summarised and what is dropped. State: the model forgets between calls, so what the agent must remember lives outside it, in a database or files. Guards: the model can ask for a wrong action as confidently as a right one, so the harness checks rights and inputs, blocks unsafe actions and sends risky steps to a person. The loop: build the context, call the model, check the answer, run the tool if allowed, store the result, repeat until done.

Most of the work of building with AI is the harness, not the model.

Source: Sheni Salami, his article "How to Become an Applied AI Engineer" (Varick Agents, 2026); no stored copy
Trust: `untested idea`
Related: [[Context_Is_What_The_Model_Sees_State_Is_What_It_Knows]], [[First_Principles_Of_AI_Agents]], [[A_Skill_List_Too_Long_To_Show_Its_Descriptions_Hides_The_Skills]], [[agents_moc]]
Tags: harness, agents, context, guardrails
