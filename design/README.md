# The design kit

Small generic parts, one design file, and two checks, so an agent can build any screen
that looks right, reads well, and works in light and dark.

## What is here

| Path | What it is |
|---|---|
| `DESIGN.md` | The design file (Google Labs DESIGN.md format, `alpha`). Colour roles with light and dark values, the contrast pairs, type, spacing, corners, motion, and the parts map. Read it first. |
| `tokens.json`, `tokens.css` | Made from DESIGN.md by the export. Never edit them by hand. |
| `parts/<name>/` | 15 parts: button, text-field, dropdown, select, checkbox, switch, tabs, card, table-row, heading-row, side-panel, badge, empty-state, big-number, tooltip. React, with Radix Primitives for keyboard and screen-reader behaviour, and one CSS file each that uses only colour roles. |
| `recipes/` | Big screens made of parts: board, dashboard, list and detail, form. Each note has one small working example in `recipes/examples/`. |
| `gallery.html` | One page with every part in every state and every recipe. Opens from the file, no network. |
| `package.json` | The packages the parts need, pinned. |

## Change a colour

1. Change the value in DESIGN.md, under `colors.light` or `colors.dark`.
2. `python3 tools/design_export.py design` (remakes tokens.json, tokens.css and the gallery's colours).
3. `python3 tools/contrast_check.py design` (every pair, light and dark, WCAG 2.2 AA).
4. `python3 tools/parts_check.py design` (no raw colours, every part in the map, every state).

## Add a part

Only when no part fits. Name it after its shape, never its use. Add its folder (`.tsx`
and `.css`, with focus, error and disabled states), its row in the parts map, and its
entry under `components` in DESIGN.md. Then run the parts check.

## Use the parts in an app

Copy `parts/` and `tokens.css` into the app, `npm install` the packages in
`package.json`, import `tokens.css` and each part's `.css` once, and wrap the app in
`TooltipProvider`. Set `data-theme="dark"` on the html element for dark, or leave it
unset to follow the system. Phone parts (Expo) come later.

## Rebuild the gallery

After a change to a part or a recipe: `npm install` in this folder once, then
`python3 tools/build_gallery.py design`. Check it with the wave-report phone check
(390 px and 1280 px, light and dark).

## Checks

- The format's own checker, if Node is installed: `npx @google/design.md@0.5.0 lint design/DESIGN.md`.
  Expect 0 errors and 8 warnings: `border`, `divider`, `focus` and `scrim` in light and
  dark are "never referenced by any component", because the format's components hold only
  a background and a text colour. The contrast check tests `border` and `focus` as edges
  (3 to 1); `divider` and `scrim` are exempt in it, each with its reason in DESIGN.md.
- Tests: `python3 -m unittest discover -s tools/tests`.
