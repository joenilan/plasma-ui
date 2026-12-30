# Data Grid

`DataGrid` shows a table with thousands of rows and draws only the ones in view. People can sort, resize and hide columns, select rows and copy them. Open **Slider & Toggle → More → Data Table**, or read the [demo](../../examples/gallery/data_grid.blood). For a small read-only slice, use the simpler [`data_table`](../api.md#data-table).

The [header](../screenshots/data-table/light-narrow-compact-sorted.png) uses one continuous background. Click a label to sort or drag the short vertical grip to resize a column. The arrow beside the sorted label shows the direction.

## In an application

```blood
namespace demo

pub fn tracks() -> plasma.DataGrid {
    let grid = plasma.DataGrid.new([
        plasma.DataGridColumn { id: 1, title: "Track", width: 132.0 },
        plasma.DataGridColumn { id: 2, title: "Bus", align: .End }
    ], 8)
    grid.label = "Tracks"
    let _ = grid.replace([
        plasma.DataGridRow { id: 100, cells: ["Voice", "08"] },
        plasma.DataGridRow { id: 101, cells: ["Bass", "04"] }
    ])
    move grid
}

pub fn update(mut grid: plasma.DataGrid, e: plasma.DataGridEvent) -> bool {
    grid.handle(e)
    // After a sort, order the rows by grid.sort and call replace.
    e is .Sort
}
```

## API and states

- `DataGrid.new(columns, visible, pinned)` takes the columns and how many rows to show at once. The first column stays in place unless `pinned` is false. Invalid columns give an empty grid that ignores everything. IDs and titles must be unique, and `min` must be at least 64.
- Your application filters and sorts. Pass the matching rows in display order to `replace`, with a cell for every column, including hidden ones. It returns false and changes nothing when a row has the wrong number of cells or an ID appears twice.
- Selection follows row IDs. It survives sorting and filtering, and `replace` moves the highlight to the first row.
- `summary()` and the `.All` event cover only the current rows, so they suit a “select all” checkbox. `.Hide(id, true)` hides a column. The pinned column and the last visible one stay.
- `tsv()` returns the selected rows among the current ones, without hidden columns, for the clipboard. It keeps spreadsheet formulas as they are, so only copy data you trust.
- Set `loading`, `error` or `empty` for those messages, and `disabled` to keep the rows readable but inactive.
- Draw with `render(mut v, key, width, p, send)`. The width must be at least 160. After `.Press` or `.Across`, focus `key/body`. The current cell has a neutral border at rest and the cyan edge while the body has keyboard focus.

Text that does not fit ends in “…”. A screen reader still gets all of it.

## Keyboard

| Key | Result |
| --- | --- |
| Up, Down, Page Up, Page Down | Move between rows. |
| Left, Right | Move between columns and scroll to them. |
| Home, End | Go to the first or last column. With Ctrl, also the first or last row. |
| Space, Enter | Select the row or clear it. |
| Tab | Leave the rows. Each header is a stop for sorting, then one for its width. |
| Left, Right on an edge | Change the width by 8 points. |
| Home, End, Enter on an edge | Use the smallest, largest or original width. |

Double-click an edge to restore its width. Escape cancels a drag. In a right-to-left layout, the columns and the Left and Right keys are mirrored.

## Limits

Sideways scrolling moves by whole columns, and leaves space when the next one does not fit. Rows have one height. Blood 0.0.25 has no table roles. The [optional Linux bridge](../semantics.md#tables) adds them. Elsewhere, assistive technology gets a list with selected items.

## Checks

**Measured on Linux on 2026-12-29.** [Tests](../../examples/gallery/data_grid_tests.blood) cover pointer and keyboard use in both directions, and drawing the last of 10,000 rows with as many elements as ten. The page passed in private Xvfb windows in dark, light and high contrast, at both densities and at 820 × 486 and 480 × 470. See the [60 captures](../screenshots/README.md#data-table).

Orca said “Track, Upright piano, row 2 of 10, not selected” on Down, “State, Mute” on Right, “ascending” after a sort and “6 tracks” after a filter. With the Linux bridge it also said “table with 10 rows 4 columns” on entering the rows. Each move or selection was spoken once. These are synthesis commands. Physical playback was not monitored.

A redraw took 92.878 µs, the median of three runs of 1,200 updates without a display, and allocated nothing. Over 3 idle seconds the window drew no frame and used 0.311 ms of process CPU time in dark and 0.391 in light.
