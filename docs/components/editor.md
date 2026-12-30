# Editor

`Editor` edits code with line numbers, colors, folding and undo. Open **Slider & Toggle → More → Editor**, or read the [demo](../../examples/gallery/editor.blood).

## In a view

```blood
namespace demo

pub enum Msg { Edit(plasma.EditorEvent) }

pub fn tokens(line: str, state: u64) -> plasma.EditorTokens {
    let _ = state
    plasma.EditorTokens { spans: plasma.code_tokens(line, ["fn", "let", "return"]) }
}

pub fn open(move source: str) -> Option<plasma.Editor> {
    let .Some(e) = move plasma.Editor.new(move source) else { return .None }
    let _ = e.highlight(tokens)
    .Some(move e)
}

pub fn draw(mut v: ui.View<Msg>, e: plasma.Editor, p: plasma.Palette) {
    e.render(mut v, "source", "Mixer code", 520.0, p, |ev| .Edit(ev))
}

pub fn update(mut e: plasma.Editor, ev: plasma.EditorEvent) {
    e.handle(ev)
    let _ = e.highlight(tokens)
}
```

`new` returns `None` when the text is over 512 KiB.

## API and states

- Pass platform input to `input` while the editor has focus. After each scene step call `settle`, which places the input method window at the caret.
- Call `highlight` after `handle`, `input`, `settle` or a command. It colors only changed lines and stops when the result matches what was there.
- Your tokenizer gets a line and the state left by the line before. Return a new state to carry a comment or string onto the next line.
- `value`, `selection`, `find`, `go_to`, `insert` and `command` work from code. `set_read_only` still allows selection and copying.
- `diagnostic(line, message)` marks one line and is read out with it. The next edit clears it.
- `rejected()` is true when an edit would pass the size limit.

**Do not keep the tokenizer in your application state.** Blood 0.0.25 rejects unrelated code when any part of the state stores a function. That is why `highlight` takes it each time.

## Keyboard

| Key | Result |
| --- | --- |
| Tab, Shift+Tab | Indent, outdent. |
| Escape, then Tab | Leave the editor. |
| Ctrl+Z, Ctrl+Y | Undo, redo. |
| Ctrl+/ | Comment. |
| Ctrl+D | Duplicate. |
| Alt+Up, Alt+Down | Move the line. |
| Ctrl+M | Fold or unfold. |
| Ctrl+] | Jump to the matching bracket. |

## Limits

[PagedEditor.open](../../plasma/editor_page.blood) takes ownership of a UTF-8 buffer. Above 524,288 bytes it keeps that buffer and indexes only the first or last page. Use `jump(true)` to show the tail. `source_page` limits each page to 16 KiB and 100 lines. Check `truncated` for clipped lines. Displayed line numbers are page-relative. Applications supply file access.

Use a monospace font for the default grid. For complex text request a [CodeLine](../../plasma/editor_shape.blood) with `code_line` and pass its unchanged stops and text to the native field metrics provider. Supply the resulting positions to `prepare_line`. Use `code_hit` and `code_caret` to map between bytes and pixels. Keep maps with their originating document and refresh after edits or font changes. Handle `EditorEvent.Point` through the editor. The [sample](../../examples/gallery/pane_script.blood) prepares the first line. Prepared runs use one foreground color. Ordinary lines, horizontal scrolling and preedit use grid placement. The grid has 128 colored spans per line. A physical input method remains unverified.

There is one live typing caret. Build up to 128 ranges using [EditRanges](../../plasma/editor_ranges.blood), `add` or `rectangle`. Preview them with `preview_ranges` and commit the same text at each with `replace`. Overlaps merge. Use `tag_edit` to attach an application command ID, `history_tag` for labels and `checkout` to move through the retained undo history.

Use one [Findings](../../plasma/editor_diagnostics.blood) per document. Supply the requested revision to `resolve` and use `reveal` to unfold a location and update the active diagnostic. Show `signature` beside the editor. Use `folded` to query the outline.

[Tests](../../examples/gallery/editor_tests.blood) · [Window, speech and cost checks](../desktop-checks.md)
