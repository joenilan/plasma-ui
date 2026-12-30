# Dock

Dock arranges up to eight panels in this checkout in tabs and splits that people can rearrange. Open **Slider & Toggle → More → Dock**, or read the [demo](../../examples/gallery/dock.blood).

## In a view

```blood
namespace demo

pub enum Msg { Dock(plasma.DockEvent) }

pub fn layout() -> plasma.DockLayout {
    let d = plasma.DockLayout.new([
        plasma.DockPanel { id: 1, title: "Mix" },
        plasma.DockPanel { id: 2, title: "Mic", locked: true },
        plasma.DockPanel { id: 3, title: "Cues" }
    ])
    let _ = d.place(3, 1, .Trailing)
    move d
}

pub fn draw(mut v: ui.View<Msg>, d: plasma.DockLayout, edit: plasma.DockEdit, p: plasma.Palette) {
    let frame = d.frame(560.0, 326.0)
    let root = frame.open(mut v, "dock", d, edit, p, |e| .Dock(e))
    for i in 1u64..16u64 {
        if move frame.body(mut v, d, i, p) is .Some(groups) {
            let (slot, body, _) = move groups
            plasma.typography(mut v, "value", if d.selected(i) == 1 { "Main mix" } else { "Other" }, .Body, p)
            v.end(move body)
            v.end(move slot)
        }
    }
    v.end(move root)
}

pub fn update(mut d: plasma.DockLayout, mut edit: plasma.DockEdit, parent: ui.Id,
    mut cmds: ui.Cmds<Msg>, e: plasma.DockEvent) {
    edit.handle(mut d, e, parent.child("dock"), mut cmds)
}
```

## API and states

Panels need short unique titles and IDs above zero. A `locked` panel cannot move or close. A `required` panel can move or close during the session. Restore reopens it if the saved layout omitted it. `DockEvent.Reopen(id)` brings back a closed panel.

`save()` returns the arrangement as text. `restore(text)` checks it and returns the original layout when it is damaged. Panels that no longer exist are left out. Your application stores the text.

Announce `edit.detail`, for example “Mix, tab 2”. Call `edit.cancel()` when the dock leaves the page.

## Keyboard

Choose a tab with Enter or Space. **Move** picks up the selected panel. The arrow keys then step through every tab position and edge, with a preview. Enter drops and Escape cancels. Dividers move with the arrow keys.

Use group slots `1u64..16u64` in the working tree. Re-resolve a group with `group_of(panel_id)` after every structural change or restore. Node numbers can change. `equalize(panel_id)` resets the nearest split to 50 percent. The [nested layout test](../../examples/gallery/desktop_tests.blood) covers eight leaves and seven splits.

## Limits

The D1 reader accepts up to 512 bytes. Catalogs with at most four entries keep the original four-panel restore limit. A larger saved layout falls back to the supplied small layout.

Each pane needs 224 × 144 points. When they do not all fit, Dock shows one group and a **Show** button for the next. The [two-window example](../desktop-example.md#detached-documents) uses one companion per layout. The host owns the window, scale policy and focus.

## Detach and return

Call [`DockLayout.undock(id)`](../../plasma/dock_return.blood) before opening a window. Keep its `DockTicket` with that window. Call `redock(ticket)` on open failure, explicit return or native close. A stale ticket for the same panel is rejected. Tickets are local to one layout. A locked panel stays in place.

For tabs, return prefers the surviving next neighbor, then the previous neighbor. A detached single-panel split records its side, ratio and sibling panel IDs. Return wraps the smallest remaining subtree with those siblings. If the destination disappeared, the current group receives the panel. `reopen` remains for closed panels. It cannot duplicate an outstanding detached panel.

While a ticket is outstanding, `save()` serializes a copy with the panel returned. `restore` leaves the live layout unchanged until the host returns the panel. No window handles are serialized.

## Document tabs

Create [`DocumentTabs`](../../plasma/document_tabs.blood) with up to eight `DockPanel` entries. Render with the available width and an application message constructor. Pass the strip root ID to `handle` and use `document_tab(root,id)` to focus a tab. After opening the active content container, call `tabs.panel(mut v,root)` to label it and link it to the tab for Linux readers.

Keep drafts and saved values in the application. Call `mark(id,changed)` when they diverge or become equal. `handle` returns an ID only on confirmed closure. Use this point to discard a draft. Pinning protects a tab from closing or detaching. Drag and Alt+Left or Alt+Right reorder within the pinned or unpinned group. Left and Right select, Delete or middle-click asks to close, and Escape cancels. **All tabs** includes hidden and closed entries. A detached document is listed there but stays disabled until it returns.

[Tab and return tests](../../examples/gallery/panes_tests.blood) · [Native window test](../../scripts/native/panes.py)

[Tests](../../examples/gallery/dock_tests.blood) · [Window, speech and cost checks](../desktop-checks.md)
