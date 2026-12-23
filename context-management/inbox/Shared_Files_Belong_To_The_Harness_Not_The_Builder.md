# Shared Files Belong To The Harness, Not The Builder
> A builder changes only the files its task owns; the harness does the joining after the merge.

Parallel builders collide on shared files: the app's list of routes, the screen list, the generated schema. Two builders who change the same file make a merge conflict at best and a quiet overwrite at worst. So ownership is data: each task has its own files in a frozen list, and the merge gate refuses any other change on a build branch.

So a builder's work arrives built but not connected. After each merge, the harness runs one joining step: it adds the route, lists the screen and makes the schema again, through the same gate. Run twice, it adds nothing the second time. Adding an entry is allowed. Changing an existing contract is refused, because a contract change is the person's decision. A failed joining step is a red check, never a silent skip.

Two lessons. A builder's own test must not check a shared file that only the harness writes. And test data must use names that no real entry will ever take.

Source: Sheni Salami, work on his build harness, 23 to 24 September 2026
Trust: `source kept by the author, not public`
Related: [[Wave_Fan_Out_Orchestration]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[The_Harness_Is_Everything_Around_The_Model]], [[safe_building_moc]]
Tags: ownership, shared-files, harness, parallel-agents
