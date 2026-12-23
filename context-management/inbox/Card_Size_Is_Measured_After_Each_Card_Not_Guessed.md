# Card Size Is Measured After Each Card, Not Guessed
> After each card, record its size, the rounds to green and the bugs found later; make cards bigger while they pass in one round, smaller when rounds go up.

Models get better fast. A widely cited 2025 study by METR found that the length of task an AI agent can finish doubles about every seven months. So the right card size today will be too small later, and a fixed size limit goes stale. The figure here is from memory: check it before you rely on the exact number.

The outside judge for size is your own data. After each card, record three numbers: its size (files and lines changed), the rounds it took to go green, and the bugs found later.

The rule: while cards go green in one round with no later bugs, make the next cards bigger. When the rounds go up, make them smaller.

Source: a lead agent's answer on a client app build, confirmed by Sheni Salami, 15 December 2026
Trust: `source kept by the author, not public`
Credit: METR (2025), the finding that the length of task an AI agent can finish doubles about every seven months
Related: [[A_Task_Is_Agent_Sized_When_It_Fits_Has_A_Judge_Is_One_Kind_And_Has_Done_Written]], [[Split_A_System_Into_Cards_By_Process_Stage_Not_By_Build_Layer]], [[planning_moc]]
Tags: agents, sizing, measurement
