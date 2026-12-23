# First Principles Of AI Agents
> You need an agent only when the correct next action cannot be listed in advance and cannot be known without seeing the result of the last action.

An agent is a model in a loop: look at the current state, choose an action, do it with a tool, write the result down, and repeat until done. A workflow is a fixed list of steps that you can write down before it runs.

Use an agent when one of these is true: the work loops on its own results; each step depends on what the last step showed; the result must be judged for quality before the next step; or the shape of the problem is not known at the start. If you have to stop and look before you know the next step, you need an agent.

If you can list every step and every branch in advance, use plain code or a fixed workflow. It is cheaper, faster and easier to test.

The test, in one line: is the correct next action unknown until you see the result of the last one? Yes means an agent. No means code.

Source: Sheni Salami, his own notes on thinking (undated): "If the correct next action is not enumerable and cannot be known without observing the result of a prior action, then you need an agent."
Trust: `source kept by the author, not public`
Related: [[The_Harness_Is_Everything_Around_The_Model]], [[Context_Is_What_The_Model_Sees_State_Is_What_It_Knows]], [[Task_Shapes]], [[thinking_moc]]
Tags: agents, workflows, first-principles
