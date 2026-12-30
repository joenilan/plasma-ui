# Toolbar and Menubar

Both use one `Bar` model and one Tab stop. The [gallery demo](../examples/gallery/toolbar.blood) shows a transport toolbar below a row of project menus.

```blood
let tools = plasma.toolbar(host,parent,"tools","Transport",group,84.0)
tools.tool(plasma.MenuEntry { label: "Add track" },plasma.ToolFace { icon: "+" })
tools.tool(plasma.MenuEntry { kind: .Rule })
tools.tool(plasma.MenuEntry { label: "Loop",kind: .Check(true),hint: "Ctrl+Shift+L" },
    plasma.ToolFace { shortcut: .Some(plasma.Shortcut {
        key: .Char { ch: 108 },mods: ui.Mods { cmd: true,shift: true } }) })
```

Build the bar once and keep it in application state with a `BarState`. `host` is the full-window stack that holds the menus. The last argument is the width of every button, so choose one that fits the longest label.

Each frame, call `render` with `visible(extent,p)`, then draw `layer` last in the host stack. Pass host events through `filter` before ordinary input. After each step call `settle` with the same count and dispatch any event it returns. Call `unmount` before removing the bar. `handle` returns a `BarPick` only when something is activated. The application performs the action and changes a check mark.

## Toolbar

Arrow keys move between enabled tools, Home and End reach the ends, and the bar remembers the last tool. Set `group.axis` to `.Vertical` for a vertical bar. Tools that do not fit move into a **More** menu with their original labels and order. If the focused tool moves there, focus goes to More.

## Shortcuts and overflow

Place frequently used tools first. `Bar.visible` fits a prefix of the original order and reserves space for More. The remaining actions keep their labels, hints and disabled or checked state. Layout changes do not renumber commands.

Supply a `ToolFace.shortcut` to bind a command. `MenuEntry.hint` is its visible text. In the owning view, call `tools.bind_tools(mut v,{ i,key => send(.Chord(i,key)) })` while the application accepts commands. In the update handler, check `tools.shortcut_pick(i,key)` and send the returned `BarPick` through the same action handler as a click. The [transport demo](../examples/gallery/toolbar.blood) suppresses bindings while a menu owns input.

A shortcut leaves keyboard focus in place. The first enabled matching shortcut wins. Dispatch rechecks the item and chord, which prevents a previously queued command from firing after disabling or rebinding the tool. Keep the item order stable during dispatch.

Blood 0.0.26 on Linux uses `ui.Mods.cmd` for physical Ctrl and `ui.Mods.ctrl` for Super. Use `Shortcut.keycap(.Linux)` to display a captured event with `kbd`. The recorder performs this conversion automatically. Keep the original event for matching.

## Menubar

Create one with `plasma.menubar` and add titles with `heading(label,entries,disabled)`. Left and Right move between titles. Down, Enter or Space opens a menu. With a menu open, Left and Right move to the next menu unless a submenu uses the key first. Hover switches menus only after one is open. Escape and an outside press close it and return focus to the title.

## Linux checks

**Measured on 2026-12-29** using Blood 0.0.26. The [gallery driver](../scripts/native/theme/more.py) exercised Ctrl+Shift+L, menu switching and keyboard focus in 12 private Xvfb layouts covering dark, light and high contrast, two widths and both densities. One three-second idle sample per theme recorded zero presents and zero allocations. The separate dark-theme Orca check covered switching from File to View, opening Mixer and returning to View. [Scene tests](../examples/gallery/toolbar_tests.blood) force the entire strip into More and exercise the shortcut in both reading directions.

**Measured redraw cost on the same host** using the [More probe](../scripts/native/more.blood) restricted to Toolbar. Two staged release builds differed only in the toolbar control and gallery demo. Each ran three times in alternating order with an 820 × 486 fake window, 60 warmup draws and 1,200 timed invalidations per run. Median time per redraw increased from 59.7 to 61.4 µs (2.8%). The ranges were 58.6–60.5 and 61.0–63.2 µs. Neither version allocated in the timed loops. Both probes were 3,062,976 bytes.

[Toolbar tests](../examples/gallery/toolbar_tests.blood) and [menubar tests](../examples/gallery/menubar_tests.blood) cover overflow, resizing, disabled items, submenus and dismissal. See the [window, speech and cost checks](workspace-checks.md).
