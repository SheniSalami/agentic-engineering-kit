# Context management: INDEX

**The goal:** every agent that builds this app finds the rules it needs before any change, without opening every note.

## Maps

- [[planning_moc]] (14 notes): read when you write a plan, cut work into cards or waves, pick tools, or decide what to ask the person.
- [[thinking_moc]] (14 notes): read when you start a new idea, frame a problem, decide between an agent and plain code, or turn a process into tasks.
- [[verification_moc]] (12 notes): read when you plan, run or judge a check, a test or an eval, or you deploy to the live site.
- [[check_rules_moc]] (10 notes): read when you plan, start, judge or close a check round, or fix a failed one: the notes behind rules A to J.
- [[safe_building_moc]] (7 notes): read when you handle keys, outside services, the database host, search scale, fallbacks, or a build loop with parallel agents.
- [[agents_moc]] (5 notes): read when you design or run an agent: its harness, its context and state, its search, its skills, or what it tells the person.
- [[database_moc]] (5 notes): read when you plan, add, change or review a table, a column, or a link between tables.
- [[design_moc]] (5 notes): read when you design a screen, a dashboard, a page, or choose how much of each colour to use.
- [[iteration_moc]] (4 notes): read when a round failed, a record came out wrong, or you turn the person's corrections into tests.
## How to look something up

1. Read this INDEX.
2. Open only the maps that match your task. Each map gives one line per note that says what the rule is.
3. Open only the notes you need.
4. To compare every map at once, run `head -8 context-management/moc/*_moc.md`. It reads only the front matter of each map: what it is for, its keywords, and what it does not cover.
5. If no map matches, search the notes for a word: `grep -ril "<word>" context-management/inbox`.
6. Each note has a Trust line. `untested idea` is a hypothesis, not a rule: never make code depend on it until it is tested.

## Other files here

- [[CHECK_RULES]]: the check rules A to J in one list. Read before you plan, start, judge or close a check round.
- [[AUDIT]]: where each seeded note came from, its trust mark and its credit.

To add a note or a map, use the zettel skill.
