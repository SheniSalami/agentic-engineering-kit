# Wave Fan-Out Orchestration
> Freeze the contracts first, run each wave as parallel agents in their own git worktrees, and merge at the end of each wave before the next one starts.

To build a large app with many agents at once, cut the work into dependency waves. First comes the contract step, which is not a wave: one agent freezes the contracts (the API, the database schema, the config shape and a mock). It blocks everything. In each wave after it, several agents work in parallel, each in its own git worktree, all against the frozen contract and the mock, not against each other. At the end of each wave, merge every branch before the next wave opens.

Three rules break it when you miss them. 1. Commit the contracts first: a worktree starts from a commit, not from unsaved work. 2. Give each agent its own worktree, so two agents never write the same checkout. 3. Merge at every wave boundary.

The prompt is the only link between agents, because they cannot see each other. Each prompt says what to build, points at the frozen contract, names the files the agent must not touch, and gives the checks that prove it is done.

A person's first build with this kit has two waves at most, after the contract step. The number and width of the waves can grow on later builds; the three rules do not change.

Source: Sheni Salami, an app build, 30 June 2026; the two-wave limit for a first build is his rule of 23 December 2026
Trust: `source kept by the author, not public`
Related: [[Shared_Files_Belong_To_The_Harness_Not_The_Builder]], [[Harden_By_Hand_Before_You_Loop]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[planning_moc]]
Tags: waves, orchestration, parallel-agents, git-worktree
