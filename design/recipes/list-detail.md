# Recipe: list and detail

A table of things; pressing a row opens its detail in a side panel, so the person
keeps their place in the list.

**Use it for:** any list where people look at one item at a time (records, requests,
files).

**Parts:** heading-row, table-row (pressable, with its table), side-panel, badge, button.

**Layout:**
- The row is pressable by mouse, Enter or Space; the selected row uses `selected`.
- The side panel shows the item's fields as label and value lines, and its actions in
  the panel footer: one primary button at most.
- On a phone the side panel takes the full width.

**States:** a save that fails shows side-panel `error`; while saving, side-panel
`disabled` and a disabled primary button.

**Example:** `examples/list-detail.tsx`.
