# Token field

Use a token field for a small collection of values that users can enter together. In the [desktop gallery](../desktop-example.md#labels), open **Scratchpad** and paste `mix, bad name, mix` into **Add labels**. Press Enter. The middle token has a validation error, and each copy of `mix` has its own removal button.

## In a view

```blood
namespace demo

pub enum Msg { Labels(plasma.TokenEvent) }

pub fn labels() -> plasma.TokenField {
    plasma.TokenField.new()
}

pub fn draw(mut v: ui.View<Msg>, field: plasma.TokenField, p: plasma.Palette) {
    field.render(mut v, "labels", "Add labels", p, { move e => .Labels(move e) })
}

pub fn update(mut field: plasma.TokenField, parent: ui.Id,
    mut cmds: ui.Cmds<Msg>, move e: plasma.TokenEvent) {
    field.handle(move e, parent.child("labels"), mut cmds, { text =>
        if std.text.contains(text, " ") { "Use a hyphen instead of a space" } else { "" }
    })
}
```

Use the same parent scope in both functions. Keep the field in application state. A token's `id` is stable for its lifetime in that field. Use `item(i)` for a snapshot of its ID, value and error. Check all errors before persisting. A repeated or delayed `Remove(id)` is harmless after the original item leaves.

## Validation and paste

Typing or pasting changes the draft. Enter submits it. The model splits plain text on commas and line breaks, trims each value and skips blanks. Use comma separation for a single-line host field, which may normalize line breaks. The validator returns an empty string for a valid value. A nonempty message appears with the token and becomes part of its accessible name. Remove an invalid value and enter a corrected one.

The field supports 64 tokens and at most 16 KiB per submission. A batch exceeding either limit stays in the draft with a notice. The model accepts plain delimiters without CSV escapes. Place long collections inside a scrollable parent.

## Keyboard and focus

- With an empty draft, press Up, Backspace or the backward arrow to focus the last token. Backspace in the draft never immediately removes a token.
- On a token, arrows move between tokens and the draft. Left and Right follow layout direction. Each button names the value and its position.
- Space, Delete and Backspace remove the focused token. Focus moves to the following token, or to the draft when the removed token was last.
- Use `plasma.token_target(root, id)` to request focus. ID zero names the draft. Set `disabled` to ignore edits and removal requests.

[Source](../../plasma/token_field.blood) · [Keyboard and validation tests](../../examples/gallery/desktop_tests.blood) · [X11 clipboard and Orca check](../../scripts/native/desktop.py)
