---
version: alpha
name: Base
description: A plain, calm base for any app. Colours named by role, every colour a checked pair, light and dark.
colors:
  light:
    primary: "#3346D3"
    on-primary: "#FFFFFF"
    secondary: "#E3E6EC"
    on-secondary: "#1E2330"
    accent: "#FBE3A6"
    on-accent: "#3B2A00"
    surface: "#F6F7F9"
    on-surface: "#15171C"
    on-surface-muted: "#545A68"
    surface-raised: "#FFFFFF"
    surface-sunken: "#ECEEF2"
    border: "#7C8292"
    divider: "#DDE0E6"
    focus: "#1F63D6"
    error: "#B42318"
    on-error: "#FFFFFF"
    success: "#1E7139"
    on-success: "#FFFFFF"
    warning: "#A04A06"
    on-warning: "#FFFFFF"
    disabled: "#E6E8EC"
    on-disabled: "#5F6573"
    scrim: "#0B0D12"
  dark:
    primary: "#9AACFF"
    on-primary: "#0E1640"
    secondary: "#2A2F3A"
    on-secondary: "#E8EAEE"
    accent: "#4D3B0A"
    on-accent: "#FBE3A6"
    surface: "#111318"
    on-surface: "#E8EAEE"
    on-surface-muted: "#A3A9B6"
    surface-raised: "#1A1D24"
    surface-sunken: "#0B0D11"
    border: "#7A8191"
    divider: "#2C3039"
    focus: "#9AACFF"
    error: "#FF8F85"
    on-error: "#3A0603"
    success: "#72D394"
    on-success: "#04210F"
    warning: "#F5B65A"
    on-warning: "#2E1A00"
    disabled: "#23262E"
    on-disabled: "#9097A4"
    scrim: "#000000"
typography:
  headline-lg:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 28px
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: -0.01em
  headline-md:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 22px
    fontWeight: 650
    lineHeight: 1.25
  headline-sm:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 1.3
  body-md:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.5
  body-sm:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.45
  label-md:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 14px
    fontWeight: 550
    lineHeight: 1.2
  label-sm:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1.2
  number-lg:
    fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
    fontSize: 36px
    fontWeight: 650
    lineHeight: 1.1
    fontFeature: "tnum"
rounded:
  sm: 4px
  md: 8px
  lg: 12px
  full: 9999px
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  xl: 24px
  xxl: 32px
motion:
  state-change:
    duration: 120ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    timingFunction: ease-out
components:
  button:
    backgroundColor: "{colors.light.primary}"
    textColor: "{colors.light.on-primary}"
    rounded: "{rounded.md}"
    padding: 8px 16px
    height: 40px
  button-dark:
    backgroundColor: "{colors.dark.primary}"
    textColor: "{colors.dark.on-primary}"
  button-secondary:
    backgroundColor: "{colors.light.secondary}"
    textColor: "{colors.light.on-secondary}"
  button-secondary-dark:
    backgroundColor: "{colors.dark.secondary}"
    textColor: "{colors.dark.on-secondary}"
  button-ghost:
    backgroundColor: "{colors.light.surface}"
    textColor: "{colors.light.primary}"
  button-ghost-dark:
    backgroundColor: "{colors.dark.surface}"
    textColor: "{colors.dark.primary}"
  button-danger:
    backgroundColor: "{colors.light.error}"
    textColor: "{colors.light.on-error}"
  button-danger-dark:
    backgroundColor: "{colors.dark.error}"
    textColor: "{colors.dark.on-error}"
  button-disabled:
    backgroundColor: "{colors.light.disabled}"
    textColor: "{colors.light.on-disabled}"
  button-disabled-dark:
    backgroundColor: "{colors.dark.disabled}"
    textColor: "{colors.dark.on-disabled}"
  text-field:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    rounded: "{rounded.md}"
    height: 40px
  text-field-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  text-field-error:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.error}"
  text-field-error-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.error}"
  dropdown:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    rounded: "{rounded.md}"
  dropdown-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  select:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    rounded: "{rounded.md}"
    height: 40px
  select-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  checkbox:
    backgroundColor: "{colors.light.primary}"
    textColor: "{colors.light.on-primary}"
    rounded: "{rounded.sm}"
    size: 18px
  checkbox-dark:
    backgroundColor: "{colors.dark.primary}"
    textColor: "{colors.dark.on-primary}"
  switch:
    backgroundColor: "{colors.light.primary}"
    textColor: "{colors.light.on-primary}"
    rounded: "{rounded.full}"
    height: 24px
  switch-dark:
    backgroundColor: "{colors.dark.primary}"
    textColor: "{colors.dark.on-primary}"
  tabs:
    backgroundColor: "{colors.light.surface}"
    textColor: "{colors.light.on-surface-muted}"
  tabs-dark:
    backgroundColor: "{colors.dark.surface}"
    textColor: "{colors.dark.on-surface-muted}"
  card:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    rounded: "{rounded.lg}"
    padding: 16px
  card-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  table-row:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    height: 44px
  table-row-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  table-row-selected:
    backgroundColor: "{colors.light.accent}"
    textColor: "{colors.light.on-accent}"
  table-row-selected-dark:
    backgroundColor: "{colors.dark.accent}"
    textColor: "{colors.dark.on-accent}"
  heading-row:
    backgroundColor: "{colors.light.surface}"
    textColor: "{colors.light.on-surface}"
    typography: "{typography.headline-md}"
  heading-row-dark:
    backgroundColor: "{colors.dark.surface}"
    textColor: "{colors.dark.on-surface}"
  side-panel:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    width: 400px
  side-panel-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  badge:
    backgroundColor: "{colors.light.secondary}"
    textColor: "{colors.light.on-secondary}"
    rounded: "{rounded.full}"
    typography: "{typography.label-sm}"
  badge-dark:
    backgroundColor: "{colors.dark.secondary}"
    textColor: "{colors.dark.on-secondary}"
  badge-accent:
    backgroundColor: "{colors.light.accent}"
    textColor: "{colors.light.on-accent}"
  badge-accent-dark:
    backgroundColor: "{colors.dark.accent}"
    textColor: "{colors.dark.on-accent}"
  badge-success:
    backgroundColor: "{colors.light.success}"
    textColor: "{colors.light.on-success}"
  badge-success-dark:
    backgroundColor: "{colors.dark.success}"
    textColor: "{colors.dark.on-success}"
  badge-warning:
    backgroundColor: "{colors.light.warning}"
    textColor: "{colors.light.on-warning}"
  badge-warning-dark:
    backgroundColor: "{colors.dark.warning}"
    textColor: "{colors.dark.on-warning}"
  badge-error:
    backgroundColor: "{colors.light.error}"
    textColor: "{colors.light.on-error}"
  badge-error-dark:
    backgroundColor: "{colors.dark.error}"
    textColor: "{colors.dark.on-error}"
  empty-state:
    backgroundColor: "{colors.light.surface-sunken}"
    textColor: "{colors.light.on-surface-muted}"
    rounded: "{rounded.lg}"
  empty-state-dark:
    backgroundColor: "{colors.dark.surface-sunken}"
    textColor: "{colors.dark.on-surface-muted}"
  big-number:
    backgroundColor: "{colors.light.surface-raised}"
    textColor: "{colors.light.on-surface}"
    typography: "{typography.number-lg}"
  big-number-dark:
    backgroundColor: "{colors.dark.surface-raised}"
    textColor: "{colors.dark.on-surface}"
  tooltip:
    backgroundColor: "{colors.light.on-surface}"
    textColor: "{colors.light.surface}"
    rounded: "{rounded.sm}"
    typography: "{typography.body-sm}"
  tooltip-dark:
    backgroundColor: "{colors.dark.on-surface}"
    textColor: "{colors.dark.surface}"
contrast-pairs:
  body-text: "on-surface on surface, text"
  body-text-raised: "on-surface on surface-raised, text"
  body-text-sunken: "on-surface on surface-sunken, text"
  muted-text: "on-surface-muted on surface, text"
  muted-text-raised: "on-surface-muted on surface-raised, text"
  muted-text-sunken: "on-surface-muted on surface-sunken, text"
  inverse-text: "surface on on-surface, text"
  primary-fill: "on-primary on primary, text"
  primary-text: "primary on surface, text"
  primary-text-raised: "primary on surface-raised, text"
  secondary-fill: "on-secondary on secondary, text"
  accent-fill: "on-accent on accent, text"
  error-fill: "on-error on error, text"
  error-text: "error on surface, text"
  error-text-raised: "error on surface-raised, text"
  success-text-raised: "success on surface-raised, text"
  success-fill: "on-success on success, text"
  warning-fill: "on-warning on warning, text"
  disabled-fill: "on-disabled on disabled, text"
  control-edge: "border on surface, edge"
  control-edge-raised: "border on surface-raised, edge"
  control-edge-sunken: "border on surface-sunken, edge"
  error-edge: "error on surface-raised, edge"
  focus-ring: "focus on surface, edge"
  focus-ring-raised: "focus on surface-raised, edge"
  focus-ring-sunken: "focus on surface-sunken, edge"
  divider-line: "divider on surface-raised, exempt: a decorative line; nothing needs it to be found or used (WCAG 1.4.11)"
  scrim-layer: "scrim on surface, exempt: drawn at 50% behind an open side panel; it holds no text and no control"
---

## Overview

Base is a plain, calm look for any app: a light grey page, white raised areas, one
blue for the main action and one warm yellow for "look here". It is built to be
changed. Change the colours in the data block above, run the export and the two
checks, and every part changes with it.

- **Format:** Google Labs DESIGN.md, format version `alpha`
  (spec: https://github.com/google-labs-code/design.md/blob/main/docs/spec.md).
  Checked with the format's own checker, the npm package @google/design.md version 0.5.0
  (source commit 326ec86, 9 Dec 2026).
- **Token export:** `tokens.json` in the W3C Design Tokens format 2025.10, and
  `tokens.css` (CSS variables for light and dark), both made from this file by
  `python3 tools/design_export.py`.
- **Licence:** MIT, new work.

Read this file before you build any screen. The values above are the rules; the
prose below says when to use what.

## Colors

Every colour is a **role**, named by what it does, never by its hue. Every role has a
light value and a dark value. Every role sits in at least one **pair** (a background and
the text or edge drawn on it) in `contrast-pairs`, and the contrast check tests every
pair in both modes: 4.5 to 1 for text, 3 to 1 for large text and for control edges and
focus rings (WCAG 2.2 AA).

When to use what:

- **surface / on-surface:** the page and its text. Most of every screen is surface.
- **surface-raised:** anything that sits on the page: a card, a table, a side panel, a
  field, an open menu. **surface-sunken:** a well under the page level: an empty state,
  a table's header row, a code block.
- **on-surface-muted:** secondary text: labels, help text, dates, counts. Never for the
  only copy of something the person must read to act.
- **primary / on-primary:** the one main action on a screen, a checked box, an on
  switch, a link (primary on a surface). One primary button per area.
- **secondary / on-secondary:** every other button, and neutral badges.
- **accent / on-accent:** "look here": a selected row, a new item, a highlight badge.
  It is not a second primary; it never marks an action.
- **error, success, warning** (each with its on- colour): status only. Error also marks
  a field with a problem (its edge and its message). Never use them for decoration.
- **border:** the edge of a control you must find to use it (a field, a checkbox, a
  dropdown trigger). **divider:** a decorative line between rows or around a card; it
  is exempt from the check because nothing needs it to be found.
- **focus:** the keyboard focus ring, 2 px, with a 2 px gap. Every part that takes
  focus shows it. Never remove it.
- **disabled / on-disabled:** a control that can not be used now. It still meets 4.5 to
  1, so the person can read what is off.
- **scrim:** the dimmed layer behind an open side panel, drawn at 50%.

## Typography

One system font stack, so nothing loads from the web. Eight levels:
`headline-lg` (the page title, once per screen), `headline-md` (a section),
`headline-sm` (a card or panel title), `body-md` (reading text), `body-sm` (table cells,
help text), `label-md` (buttons, field labels), `label-sm` (badges, column heads),
`number-lg` (a big number; tabular figures so digits line up).

## Layout

A 4 px base step: `xs` 4, `sm` 8, `md` 12, `lg` 16, `xl` 24, `xxl` 32. Inside a part use
`sm` to `lg`; between parts use `lg` or `xl`; between page sections use `xxl`. Pages
work from 390 px wide (a phone) up: one column on a phone, more columns from 768 px. No
page may scroll sideways; a wide table or a row of columns scrolls inside its own box.

## Elevation & Depth

Depth comes from colour, not shadow: surface-sunken, surface, surface-raised. An open
menu, tooltip or side panel adds one soft shadow so it reads as above the page.

## Shapes

Corners: `sm` 4 px (checkbox, tooltip), `md` 8 px (buttons, fields, menus), `lg` 12 px
(cards, empty states), `full` (badges, switches).

## Motion

`state-change` (120 ms) for hover and press; `surface-enter` (200 ms) for a menu or a
panel that opens. When the person's system asks for reduced motion, nothing moves.

## Components

Every screen is built from these parts. Each part has a style option and a size option
where it makes sense, uses only the colour roles in its row, and has a focus, an error
and a disabled state. Keyboard and screen-reader behaviour comes from Radix Primitives
(MIT, unstyled) where the part has one, and from the browser's own element where that
is enough. A part's name says what it looks like, never what it is for: a board is a row
of cards, not a "board card".

The parts are in `parts/<name>/` (a `.tsx` file and a `.css` file). The gallery,
`gallery.html`, shows every part in every state, in light and dark.

| Part | Variants | Colour roles | Behaviour from |
|---|---|---|---|
| button | style: primary, secondary, ghost, danger; size: sm, md, lg, icon | primary, on-primary, secondary, on-secondary, error, on-error, border, focus, disabled, on-disabled | browser button; Radix Slot for links |
| text-field | size: md, lg; multiline | surface-raised, on-surface, on-surface-muted, border, error, focus, disabled, on-disabled | browser input and textarea, with a label, help text and an error message tied by aria |
| dropdown | align: start, end | surface-raised, on-surface, on-surface-muted, border, divider, scrim, accent, on-accent, error, on-error, focus, disabled, on-disabled | Radix DropdownMenu |
| select | size: md, lg | surface-raised, on-surface, on-surface-muted, border, accent, on-accent, error, focus, disabled, on-disabled | Radix Select |
| checkbox | size: md | surface-raised, primary, on-primary, border, error, focus, disabled, on-disabled, on-surface | Radix Checkbox |
| switch | size: md | primary, on-primary, secondary, on-secondary, border, focus, disabled, on-disabled, error, on-surface | Radix Switch |
| tabs | style: line, filled | surface-raised, on-surface, on-surface-muted, primary, divider, error, focus, on-disabled | Radix Tabs |
| card | style: plain, raised, sunken; padding: md, lg | surface-raised, surface-sunken, on-surface, on-surface-muted, divider, scrim, error, focus, on-disabled | browser element; a link or button when it is pressable |
| table-row | density: md, sm; selected | surface-raised, surface-sunken, on-surface, on-surface-muted, divider, accent, on-accent, error, focus, on-disabled | browser table row; keyboard focus when pressable |
| heading-row | size: lg, md, sm | on-surface, on-surface-muted, error, focus, on-disabled | browser heading |
| side-panel | side: end, start; size: md, lg | surface-raised, on-surface, on-surface-muted, divider, scrim, error, focus, on-disabled | Radix Dialog |
| badge | style: neutral, accent, success, warning, error | secondary, on-secondary, accent, on-accent, success, on-success, warning, on-warning, error, on-error, focus, disabled, on-disabled | browser element |
| empty-state | size: md, lg | surface-sunken, on-surface, on-surface-muted, error, focus, on-disabled | browser element |
| big-number | trend: up, down, flat | surface-raised, on-surface, on-surface-muted, divider, success, error, focus, on-disabled | browser element |
| tooltip | side: top, bottom | on-surface, surface, focus, error, on-error, disabled, on-disabled | Radix Tooltip |

New screen, no part fits? Add one new generic part (a name that says its shape), with
its row in this table, its entry in the data block, and its three states. Never a
one-off part for one screen.

## Recipes

Big screens are recipes: notes in `recipes/` that say which parts to put where, each
with one small working example (shown at the end of the gallery).

- **board:** a row of cards, each a column of smaller cards (`recipes/board.md`).
- **dashboard:** a row of big numbers over a table (`recipes/dashboard.md`).
- **list and detail:** a table whose row opens a side panel (`recipes/list-detail.md`).
- **form:** heading row, fields, one primary button (`recipes/form.md`).

## Do's and Don'ts

- Do use one primary button per area; every other button is secondary or ghost.
- Do use only role names in parts (`var(--color-primary)`), never a raw colour value.
- Do keep every new colour as a pair, and run the contrast check after every change.
- Do show the focus ring on everything that takes focus.
- Don't use colour as the only sign of a state: an error also has a message, a badge
  also has a word.
- Don't name a part after its use ("kanban-card", "deal-row"); name it after its shape.
- Don't make the page scroll sideways at 390 px.
