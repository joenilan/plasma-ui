# Diff

Compare two texts in one column or side by side. The [gallery demo](../examples/gallery/code_demo.blood) shows it below a [Code Block](code-block.md).

```blood
let changes = plasma.Diff.new(before,after)
changes.render(mut v,"changes",width,height,p,|e| send(.Changes(e)))
```

Keep the `Diff` in state, send events to `handle` and call `settle` with the same width after each scene step. Use `Diff.from_lines` if you already have the changes.

- The arrow buttons move between changes. With the lines focused, F7 and Shift+F7 do the same.
- Expand shows unchanged lines that are folded away.
- Wide layouts offer Split. Switching layouts retains the visible row. The [review model](api.md#reviewing-changes) associates comments and conflict choices with each hunk. Narrow ones stay in one column.
- Added and removed lines have a sign and a spoken word as well as a color.

## Limits

The comparison is by line. It does not mark changed words. Beyond 250,000 line pairs or 8 MiB of comparisons, the whole changed middle is shown as removed and added. Labels are in English. Only lines near the view are mounted. Scroll actions go directly to the parent's message type. Generic renderers need `Msg: std.Storable`.

[Tests](../examples/gallery/code_demo_tests.blood) cover line endings, repeated lines, the size limit, split layout and shortcuts. See the [window, speech and cost checks](workspace-checks.md).
