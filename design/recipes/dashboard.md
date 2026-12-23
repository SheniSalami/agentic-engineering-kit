# Recipe: dashboard

A dashboard is a heading row, a row of big numbers, and a table under them.

**Use it for:** a screen whose job is "how are things now?".

**Parts:** heading-row (`lg`, with one secondary action such as a period select),
big-number (three to five), table-row (with its table), badge (status in the table).

**Layout:**
- Big numbers sit in a grid that fills the row (`.recipe-numbers`): at least 180 px
  each, so a phone shows two per line and a desktop shows four or five.
- Each big number says its direction in words ("up 12% on last week").
- The table shows at most ten rows, with a ghost button "See all" under it.

**States:** a number that could not load uses big-number `error`; an empty table shows
an empty-state in place of the rows.

**Example:** `examples/dashboard.tsx`.
