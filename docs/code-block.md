# Code Block

Read-only code with line numbers, highlighted lines, a copy button and scrolling. The [gallery demo](../examples/gallery/code_demo.blood) shows it above a [Diff](diff.md).

```blood
let tokens = plasma.code_tokens(text,["fn","let","if","return"])
let block = plasma.CodeBlock.new(text,tokens.view_of(),[3])
block.render(mut v,"block","Blood",width,height,p,|e| send(.Block(e)))
```

Build the block when the text changes and keep it in state. Each `CodeSpan` marks a byte range as a keyword, comment, string or number. Invalid or overlapping spans are ignored and their text stays visible. The last list gives highlighted line numbers, starting at one. `height` excludes the header.

Send events to `handle` and call `block.area.settle` with `root.child("scroll").child("body")` after each scene step. Copy always uses the original text. Connect `block.copy` to the clipboard as described in [Copy button](copy-button.md). Focus the code and use the arrows, Page Up, Page Down, Home and End to scroll. Code stays left to right in every layout.

## Limits

`code_tokens` is a small lexer for examples. It does not handle raw strings or nested comments. Use your own spans for a real language. Text cannot be selected by pointer. Only lines near the view are mounted, so a screen reader reaches other lines after scrolling. Scroll actions go directly to the parent's message type. Generic renderers need `Msg: std.Storable`.

[Tests](../examples/gallery/code_demo_tests.blood) cover malformed spans, original bytes and 100,000 lines. See the [window, speech and cost checks](workspace-checks.md).
