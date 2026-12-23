# Harden By Hand Before You Loop
> An autonomous build loop copies the foundation it starts from, so build and approve the foundation by hand first.

A build loop lets agents plan, build and grade work in waves, against tests they wrote first, with no person in the middle. It is the end state, not the start. A loop has no taste of its own. It copies the shape of the system it starts from, and each wave builds on the last wave's choices.

On one build, the waves ran before the foundation was hardened. They made first versions of the tables and frozen tests for every task. The result was not what the person wanted. The waves stopped, and the next month went into folding those tables back into their parents. The frozen tests became a trap: they tested designs nobody would build any more, and they still blocked tasks.

The rule: until a build is hardened by hand, tests and checks are reference only, never gates. People build, review and merge by hand, with one person owning the schema. A loop earns its place once the schema, the rules and the tests are ones the person would approve without reading every line.

Source: Sheni Salami, a client build, 8 October 2026 (the decision to stop the waves and treat their tests as reference)
Trust: `source kept by the author, not public`
Related: [[Wave_Fan_Out_Orchestration]], [[A_Definition_Of_Done_Compiles_To_A_Failing_Test_And_A_Typed_Question]], [[Shared_Files_Belong_To_The_Harness_Not_The_Builder]], [[safe_building_moc]]
Tags: loops, hardening, waves, tests
