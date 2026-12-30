# Button

Use `plasma.Button` for sized actions, named glyphs, or work in progress.
The existing `plasma.button` and `plasma.button_with` helpers keep their original IDs.

```blood
let save = plasma.Button { kind: .Primary, focus: .Strong,
    loading: s.saving, loading_label: "Saving" }
save.render(mut v,"save","Save",p,.Save)
let add = plasma.Button { kind: .Quiet, size: .Small }
add.icon(mut v,"add","Add channel","+",p,.Add)
```

The application owns the busy flag and starts work on activation. Keep the key
and action name stable on redraw. For programmatic focus, pass the full scoped
root to `plasma.button_id`. For example, inside a row keyed `"actions"` at the
top level, use `cmds.focus(plasma.button_id(ui.key("actions").child("save")))`.

## Interaction

- Tab visits enabled actions. Enter, Space, accessibility activation and a
  pointer press released over the target send the supplied message.
- Normal focus uses the palette's pressed border. Strong adds Blood's keyboard
  focus ring. Both use the same native button and target bounds.
- Disabled and loading actions lose their fill, keep an outline and skip focus
  and activation. Quiet actions have no outline.
  Loading keeps the original accessible name and exposes `loading_label` as
  the value. Empty or ASCII-whitespace-only loading text falls back to
  `"Working"`. Text buttons display that value and may change width.
- Icon buttons take a localized action name and a single literal symbol. Empty
  or ASCII-whitespace-only names omit the entire control. `×`, `+`, `−`, `‹`,
  `›` and `…` are drawn as [vector icons](icon.md). Other symbols are text and
  need a glyph in the host font. The symbol is decorative and becomes a static
  ellipsis during loading.

- Set `glyph` to a [vector icon](icon.md) to lead a label or replace the text
  glyph of an icon button. It is hidden during loading.

## Sizing

The defaults are Normal kind, size and focus, with both flags off. All
`Action` colors follow the supplied palette. Text buttons hug their content
with a minimum width of 24 logical points. Icon width equals height.

| Size | Regular height (pt) | Compact height (pt) |
| --- | ---: | ---: |
| Small | 24 | 24 |
| Normal | 28 | 24 |
| Large | 36 | 32 |

Compact Small retains tighter text padding at the minimum height.
See the [scene tests](../examples/gallery/button_variant_tests.blood) for
activation, focus, geometry and accessibility expectations.

The [Studio Mix gallery](actions.md) exercises the icon, loading and strong focus variants beside the grouped controls.
