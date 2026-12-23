# A Skill List Too Long To Show Its Descriptions Hides The Skills
> When the skill descriptions do not fit the space the agent gives them, it shows names only, and the agent stops picking those skills.

Claude Code gives the list of skills a fixed space. When the descriptions need more, it does not make room. It drops descriptions and shows names only. The agent then knows a skill exists but not when to use it, so it never picks it, and there is no error.

Measured on one large repo: 229 skills were listed, and 156 showed a name only. To show every description, the list needed almost twice the space it had.

The fix that held: hide groups of skills from the main list, and put a small pointer skill with the same name and description where it is needed. Its body says "read the shared file and follow it". The kit uses the same pointer skills for each shared skill.

Skills from the user's own account and plugins share the same space. A fix in the repo alone does not free it. Keep the skill list short.

Source: Sheni Salami, a repo cleanup, 10 November 2026
Trust: `source kept by the author, not public`
Related: [[The_Harness_Is_Everything_Around_The_Model]], [[Context_Is_What_The_Model_Sees_State_Is_What_It_Knows]], [[agents_moc]]
Tags: skills, context, agents, claude-code
