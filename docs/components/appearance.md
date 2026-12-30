# Picking type, color and presets

The [Appearance example](../desktop-example.md#appearance) combines three independent controls. All three accept application data. The sample uses Plasma’s palette for the swatches and updates only the specimen.

## Font family

Supply a unique nonzero key for each family. [FontPicker](../../plasma/font_picker.blood) stores the requested key separately from the face used to paint the preview. Provide a working fallback slot and its label. `current()` returns the requested key and `face()` resolves its current slot. The example below starts with a saved preference before registration finishes.

```blood
namespace demo

pub fn catalog() -> plasma.FontPicker {
    let f = plasma.FontPicker.new(ui.FACE_REGULAR,"System")
    let _ = f.add(plasma.FontFamily { id: 1,name: "System",status: .Ready(ui.FACE_REGULAR) })
    let _ = f.add(plasma.FontFamily { id: 2,name: "Serif",status: .Loading })
    let _ = f.select(2)
    move f
}

pub fn register(mut f: plasma.FontPicker,mut window: ui.Window) needs { ui.WindowHost } {
    let ok = window.font(17u8,"serif",ui.FACE_REGULAR)
    let _ = f.resolve(2,if ok { .Ready(17u8) } else { .Missing })
}
```

Reserve the slot per window and invalidate the scene after resolving a request. The Linux example uses Blood 0.0.26’s generic serif mapping. It supplies a small catalog and a synthetic missing family. Applications own discovery, the mapping to face slots and cancellation of outdated loads.

Call `render` and pass its root ID to `handle`. The search field filters without replacing the selection. Enter or Down enters the results. Use Up, Down, Home and End to select a family. Escape returns to search and resets the filter. At most five previews are mounted. `visible(slot)` exposes their IDs. For externally applied choices, `select` retains focus in the originating control.

## Wheel and swatches

Call [ColorPicker.name_samples](../../plasma/color_picker.blood) with eight nonblank labels in the original swatch order. Use `render_wheel` and send its events to `handle_wheel`. The same picker can also render the [rectangular editor](../color-picker.md). The two views share RGBA, remembered hue, numeric drafts and the contrast background.

Drag from the center toward an edge to raise saturation. Left and Right turn hue by one degree. Up and Down adjust saturation by one percentage point. The center preserves the last hue. Use the Value slider for brightness. The next tab stop is the palette. Left and Right move between swatches in visual order. Home and End reach the first and last. The selected value includes the provided label, position and hex code. Use `against` when the preview background changes.

## Hierarchical selection

[PathPicker.new](../../plasma/path_picker.blood) accepts roots with globally unique keys. Use the same rules for children. Mark folders with `branch: true`. Pass each [Tree](../tree.md) event to `handle`. A true return signals a leaf choice. Use `key()` as the identifier and `path()` for display. Identical leaf labels under different parents are allowed.

Poll `request()` after input and after each completion. It issues one load at a time. Keep its ticket with the originating picker. Send it back to `complete` with the full child list or to `fail` to expose a retry row. A malformed batch leaves the request pending so the app can correct or fail it. Retrying replaces the ticket. Collapsing a folder keeps incoming data cached without reopening it. Use a scroll container for tall trees. The underlying tree mounts every expanded row.

The [example](../../examples/gallery/desktop_style.blood) simulates the delay and failure locally. [Tests](../../examples/gallery/desktop_style_tests.blood) cover focus, typed search, neutral colors, access names, retries, duplicate keys, disabled leaves and stale responses.
