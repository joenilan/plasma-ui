# Pagination

Use `page_range(page,total)` for a fixed-size, allocation-free window. Read the first `len` entries of `slots`. Positive numbers are pages and zero marks a gap. The current page clamps to the available range, or zero for no pages.

From the [tested results demo](../examples/gallery/pagination.blood).

```blood
plasma.pagination(mut v,"results",s.page,s.total,plasma.PaginationSpec { disabled: s.disabled },p,|n| send(.Go(n)))
```

Tab reaches enabled controls. Space or Enter requests the focused destination. On numbered buttons, Left and Right change the current page, reversed in RTL. Home and End request the first and last pages. Previous and Next disable at the boundaries, including both ends for zero or one page.

The current page has an accent edge and fill, a selected flag and localized description. Set the labels in `PaginationSpec`, including any spacing after the page prefix. The seven slots share one width, set by the largest page number, and keep it as gaps move. Above four digits, buttons show an ellipsis and the last four digits. The full current page and total appear below, and button names keep every digit. Focus belongs to the slot. If a target disappears or disables, the host can restore focus to the new current page.

[Fake-shell and range tests](../examples/gallery/pagination_tests.blood) include the maximum unsigned page count. See the [shared window, speech and cost checks](example-checks.md).
