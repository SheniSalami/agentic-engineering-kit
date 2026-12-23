# Recipe: board

A board is a row of columns, and each column is a list of cards. There is no board part:
it is made of cards, heading rows and badges.

**Use it for:** things that move through steps (to do, doing, done; new, in review,
approved).

**Parts:** card (`sunken`, one per column), heading-row (`sm`, the column's name), badge
(the count, and each item's status), card (`plain`, pressable, one per item).

**Layout:**
- On a wide screen the columns sit in one row, 280 px each; more columns than fit scroll
  inside their own box (`.recipe-board`), never the page. On a phone (560 px and less)
  the columns stack, one under the other, at full width.
- An item card holds a title (`body-md`), one muted line, and at most two badges.
- Moving an item is a dropdown on the card ("Move to …"), so it works by keyboard and on
  a phone. Drag and drop may come on top, never in place of it.

**States:** an empty column shows an empty-state (`md`); a column that failed to load
shows the empty-state with `error`.

**Example:** `examples/board.tsx` (shown at the end of the gallery).
