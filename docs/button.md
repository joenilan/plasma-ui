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
- One mark shows keyboard focus. A neutral button uses its edge, in `p.focus`.
  A filled one uses Blood's outer ring, because an edge would not show on it.
  `focus: .Strong` gives a neutral button the ring too. An application can also
  [draw the mark itself](#one-focus-mark-for-the-whole-application).
- A filled button moves away from its text color while held. Blood paints a
  held button and one with the keyboard the same way, so both show that fill.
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

## Marks beside the label

`lead` and `trail` draw a decorative mark before and after the label. The art is
a `Glyph`, a `Symbol` in a face the application registered, such as an icon
font, or a status `Dot`. A mark follows the label color unless it has its own.
`lead` replaces `glyph` and also works in an icon button.

```blood
let down = plasma.ButtonMark { art: .Glyph(.Down) }
let live = plasma.ButtonMark { art: .Dot, color: .Some(p.success) }
plasma.Button { lead: .Some(live), trail: .Some(down), state: .Expanded(s.menu_open),
    help: "Connected" }.render(mut v,"scene","Studio",p,.OpenScenes)
```

Screen readers don't hear marks. Say what a dot means in the label, in `name` or
in `help`.

## Buttons that stay lit

| `state` | Use it for | Screen reader |
| --- | --- | --- |
| `.Plain` | An action | Button |
| `.Pressed(on)` | Turning one thing on or off, such as Mute | Checked or unchecked. The [Linux bridge](toggle.md) reports a toggle button. |
| `.Selected(on)` | One of several choices | Selected |
| `.Expanded(on)` | A button that opens a menu or panel | Expanded |

Keep the label the same in both states. A neutral lit button gets a tinted fill,
an accent edge and accent text. An expanded one keeps its text color. Primary,
Danger and Warning buttons with a state fill only while lit, so Record can be
quiet until it is recording. Lighting a button never changes its size. A lit
button that is disabled keeps a gray fill. Translate `unchecked`.

`plasma.toggle` remains for a toggle with an underline. Use
[Toggle Group](toggle-group.md) for joined toggles with arrow keys.

These private captures show rest, hover, held, after a click and keyboard focus,
from top to bottom: [dark](screenshots/button/states-dark.png),
[light](screenshots/button/states-light.png) and
[dark with a ring drawn by the application](screenshots/button/app-focus-dark.png).

## Names, help and shortcuts

- `name` is read in place of a short label. Include the visible words.
- `help` is read after the name. On a disabled button it should say why.
- `shortcut` appears after the label in small text and is read last. It does not
  bind the key. The application does that.
- `explain` goes with `disabled`. The button looks disabled, but stays in the Tab
  order and sends its message. Answer with the reason and don't run the action.

## Colors, width and height

`colors` replaces the fill, text, edge, hover or held color of one button. A fill
makes it solid, so it also gets the outer ring. Colors you leave out are derived.
Check that the text keeps 4.5:1 on each fill. `width` takes any `ui.Sizing`.
`height` replaces the size's height and cannot go below 24 points. For every
button at once, change the [tokens](tokens.md) instead.

## One focus mark for the whole application

Some applications draw one ring that follows the keyboard. Pass
`p.app_focus()` to every control and none of them draws its own mark. This
covers buttons, toggles, tabs, segments, switches, selects and fields. The mark on
a current row or slider thumb stays. Then add a
[`FocusRing`](components/window-focus.md#focus-ring), or draw your own around
`scene.rect_of(scene.focused())` while `scene.focus_visible()` is true.

**Then the ring is the only sign of where the keyboard is.** Draw it for every
control and keep it at 3:1 or better against the page. A held neutral button
shows a stronger fill in this mode, except a quiet one, which stays clear.

If you style your own controls with Plasma's palette, set `pressed_border` to
`p.focus_border()` so that they follow the same setting.

## Sizing

The defaults are Normal kind, size and focus, with every flag off. All
`Action` colors follow the supplied palette. Text buttons hug their content
with a minimum width of 24 logical points. Icon width equals height.

| Size | Regular height (pt) | Compact height (pt) |
| --- | ---: | ---: |
| Small | 24 | 24 |
| Normal | 28 | 24 |
| Large | 36 | 32 |

Compact Small retains tighter text padding at the minimum height.
See the [scene tests](../examples/gallery/button_variant_tests.blood) for
activation, focus, geometry and accessibility expectations, and the
[state tests](../examples/gallery/button_state_tests.blood) for lit buttons,
marks, explanations and focus drawn by the application.

The [Studio Mix gallery](actions.md) exercises the icon, loading, strong focus, lit and explaining variants beside the grouped controls.
