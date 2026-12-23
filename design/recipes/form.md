# Recipe: form

A heading row, the fields in one column, and the actions at the end.

**Use it for:** making or changing one thing.

**Parts:** heading-row, text-field, select, checkbox, switch, button.

**Layout:**
- One column of fields, at most 560 px wide (`.recipe-form`), in the order people think
  of them. Help text under a field says what to type; it is not a placeholder.
- Actions at the end: one primary button (the verb: "Save", "Send"), one secondary or
  ghost button ("Cancel").
- Check a field when the person leaves it or presses the primary button, never on
  every key.

**States:** each wrong field shows text-field `error` with words that say how to fix
it; while sending, the primary button is `disabled`.

**Example:** `examples/form.tsx`.
