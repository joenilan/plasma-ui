# Changelog

This is a short record of changes that affect Blood applications. The [activity log](docs/PROGRESS.md) has the measurements and development history. Use the [release note outline](docs/release-notes.md) when preparing a release.

## Unreleased

Nothing yet.

## 0.5.0 · 2027-01-01

This release moves Plasma to Blood 0.0.30. Windows, macOS and physical hardware were not verified for 0.5.0.

### Fixed

- The staged Linux host reserves memory for composed and mixed-direction text before it draws. On Blood 0.0.29, typing Japanese in the gallery would otherwise close it.

### Compatibility

- **Blood 0.0.30 is the tested compiler.** Its UI packages are the same as in 0.0.29. The library also passes `blood check` on 0.0.28. The gallery's Linux host additions need the 0.0.30 SDK.
- **On Blood 0.0.29 and newer, add `allow_ffi: true` to the `plasma` dependency of your application.** Blood now asks for it because Plasma uses `ui`. Plasma itself has no native code.
- `v0.4.0` does not build on Blood 0.0.29 or newer. 0.0.29 removed the editor call behind `textarea`. No Plasma API changed.

## 0.4.0 · 2026-12-31

This release rebuilds buttons, adds window-wide focus tools and fixes the faults found in a visual audit. Windows, macOS and physical hardware were not verified for 0.4.0.

### Added

- [Button](docs/button.md) takes a mark before and after its label: a vector icon, a character from an icon font or a status dot.
- `Button.state` keeps a button lit as a toggle, a choice or an opener, without changing its size. The Linux bridge reports a pressed `Button` as a toggle button.
- `Button` also takes its own colors, width, height, face, spoken name, help and a shortcut to display. `explain` lets a disabled button keep the keyboard and send its message, so the application can say why.
- `Palette.app_focus()` turns off the focus marks of all controls for an application that [draws one ring itself](docs/button.md#one-focus-mark-for-the-whole-application). `Palette.focus_border()` lets custom controls follow the setting.
- [`FocusRing`, `WindowTips` and `RegionFocus`](docs/components/window-focus.md) give a window one focus ring, one tooltip for all its controls, also disabled ones, and F6 between its parts.
- `SliderSpec.normal` marks a usual value such as 0 dB. A double press or Backspace returns to it. `knob` marks its reset value and also takes a double press.
- `Tree.render` takes the tree's width as an optional last argument and then shows as much of a long name as fits.
- `MenuEntry.reason` says under a disabled entry why it is not available.

### Changed

- **The mouse wheel over a slider, range slider or knob in a scroll area now scrolls.** It used to change the value. Set `SliderSpec.wheel` to `.Value` to keep that.
- **The selected segment has the accent edge and fill** of every other selected control. It was gray.
- `TableSort.order` puts whole numbers first and sorts them by value. It used to put 128 before 24.
- Badges are about 20 points tall instead of 28. The current page number has no underline any more.
- Tables and data grids no longer keep a gray box on the last cell when the keyboard is elsewhere.
- Code blocks, diffs and conversations fade at an edge that hides more. The edge hints of a scroll area are softer.
- The line under the selected tab slides to the new tab. With reduced motion it jumps.
- A neutral `Button` with `focus: .Strong` shows only the outer ring. It had a cyan edge as well.
- Filled buttons move away from their text color while held or focused, so the text stays readable. They had kept the hover fill.

### Fixed

- Menus and select menus keep their keys after a press on a disabled entry or a heading. Such a press used to leave them without keyboard focus.
- A menu whose current entry gets disabled while it is open goes on to the next entry that can be chosen, and closes when none is left.
- Filled buttons show one keyboard focus mark, the outer ring. `plasma.button`, `plasma.button_with` and `Button` with Strong focus also drew a light inner edge, which appeared during a press too. `Button` with Normal focus had only that edge, which was hard to see, and now has the ring.
- The × of a removable tag can be read in high contrast. It was white on light gray.
- Pango labels no longer have colored edges on Linux.
- Split lines are centered in their targets, and the guide lines of a tree run from row to row without gaps.
- Disabled tabs, chips and status items keep a contrast of at least 3:1 in the built-in themes.
- "Failed" on an attachment uses the error color.

## 0.3.0 · 2026-12-30

This Blood release brings the desktop controls, Linux accessibility improvements, visual updates and redraw optimizations together. The [earlier candidate](docs/plasma-0.2.0-candidate.md) remains a historical reference. Windows, macOS and physical hardware were not verified for 0.3.0.

### Added

- [Studio tools](docs/desktop-example.md#studio-tools) add hierarchical data editing, recurrence, shared plot cursors, rule and timeline examples to the Documents window.
- [Playback and session tools](docs/desktop-example.md#playback-and-session-tools) cover trim handles, source changes, a stereo mixer, prompt cues, retry announcements and scoped theme previews.
- [Artwork and routing](docs/desktop-example.md#artwork-and-routing) add camera transforms, layer controls, editing a positioned label, port validation and an [optional PNG clipboard on X11](docs/platform.md#png-clipboard-on-x11).
- [Desktop alerts](docs/desktop-example.md#desktop-alerts) demonstrate contextual shortcuts, quiet and private modes and a Linux notification action that checks the document is still open.
- [Embedded preview](docs/desktop-example.md#external-preview) supports an application-owned XEmbed guest in the staged Linux host.
- [Console](docs/desktop-example.md#console) adds styled terminal cells, log filtering and live captions. Generic callers of `CodeBlock.render` and `Diff.render` now require `Msg: std.Storable` to route scroll events directly.
- [Project review](docs/desktop-example.md#project-review) adds hunk choices and comments, path selection and guarded replacement previews. Changing the diff layout now retains the visible row.
- The [script editor](docs/desktop-example.md#script-editor) demonstrates bounded read-only pages, shaped lines, batch edits, diagnostics and named history. Exhaustive matches on `EditorEvent` must handle `Point`.
- The [compact X11 window](docs/desktop-example.md#compact-window) can also open from an XEmbed tray. [Connection recovery](docs/desktop-example.md#source-connections) rejects stale replies and repeated device presses.
- The [notification inbox](docs/desktop-example.md#notification-inbox) shares swipe actions with a keyboard menu, batches reader output and keeps a separate pending reply for each local destination.
- The [document board](docs/desktop-example.md#document-board) adds spatial focus, a guided tour, accessible page dots, a floating action menu and variable-height tile layout. Buttons can display application-supplied vector strokes.
- [Quick open](docs/desktop-example.md#quick-open) searches session documents, views and commands. Ctrl+P opens it in the docked document example. Escape restores focus.
- Document tabs, thread rows and command search now keep focus inside their borders. Nested project guides run continuously through the spacing between rows.
- [Toolbar commands](docs/toolbar.md#shortcuts-and-overflow) keep their shortcuts through overflow. The Linux recorder shows physical Ctrl and Super names. The desktop example uses Ctrl+Shift+Enter for immediate send.
- [Document tabs and detached panes](docs/desktop-example.md#detached-documents) add pinning, keyboard moves, close confirmation and return to the original slot. The desktop example now opens a thread list at narrow widths.
- [Workspace setup](docs/desktop-example.md#workspace-setup) demonstrates conditional validation, concealed accounts and a local one-time permission review.
- The working tree adds [font family previews, a color wheel with named samples and a hierarchical picker](docs/components/appearance.md).
- [Desktop input controls](docs/components/desktop-input.md) add deferred paste, independent transfer tickets, media browsing, hold confirmation, draggable numbers and multi-row property edits. The desktop example uses generated artwork and simulated transfers.
- The working tree adds [rich selection, streaming Markdown and inline media](docs/components/text-view.md), [search and saved reading positions](docs/desktop-example.md#interactive-history) and a [keyboard-accessible token field](docs/desktop-example.md#labels). Applications still supply validation, media handles and persistence. Replacing a changed Text View document clears its selection.

- [Tooltip, Hover Card, Sheet, Drawer](docs/api.md#hover-surfaces-and-side-panels) and [toast notifications](docs/api.md#notifications).
- [Menus](docs/api.md#menu) open from a button, a split button or a right click, on a page or inside a dialog. Linux screen readers get native menu roles.
- [Command palette](docs/api.md#command-palette) that finds an action by any word of its name.
- [Table and Data Table](docs/api.md#table) with keyboard cells, sorting and a scrolling window of rows.
- [Calendar, Date Picker, Time Field and inline editing](docs/api.md#calendar). Linux screen readers get the calendar as a table of days.
- [UK English, French, Spanish, Italian, Dutch and Brazilian Portuguese](docs/api.md#localization), beside US English, German and Polish.
- [Input OTP](docs/otp.md) for one-time codes, with paste, slot movement and masking.
- [Password Toggle Field](docs/password.md) that keeps the caret and undo history when shown or hidden, and keeps a hidden password off the clipboard.
- [Text Selection](docs/text-selection.md) for read-only text, by pointer or keyboard, across paragraphs.
- [Input methods](docs/ime.md) such as Japanese and Korean in text fields, including multi-line notes. On Linux this needs Wayland and the bindings described in the guide.
- [Copy, cut and paste](docs/clipboard.md) in multi-line notes, and a result for every field when the clipboard refuses or has no text.
- [Copy button](docs/copy-button.md) that shows whether the copy worked, and vector icons in `Button`.
- [Accordion and Collapsible](docs/accordion.md), [Breadcrumb](docs/breadcrumb.md), [Pagination](docs/pagination.md) and [Stepper](docs/stepper.md).
- [Range Slider](docs/range-slider.md), [Rating](docs/rating.md) and an inline [Color Picker](docs/color-picker.md) with alpha and contrast.
- [Scroll Area](docs/scroll-area.md) on either or both axes, with [scrollbars](docs/scrollbar.md) and [edge fades](docs/scroll-fade.md).
- [Toolbar and Menubar](docs/toolbar.md), [Navigation Menu](docs/navigation-menu.md), [Nav Stack](docs/nav-stack.md) and [Sidebar](docs/sidebar.md).
- [Resizable](docs/resizable.md) split panes and a [Status Bar](docs/status-bar.md).
- [Tree and File Tree](docs/tree.md), and a [Virtual List and List](docs/virtual-list.md) that draw only the rows in view.
- [Code Block](docs/code-block.md) and [Diff](docs/diff.md) with copy, change navigation and split view.
- [Messages](docs/messages.md) that follow the latest reply and keep your place while history loads, with [attachments](docs/attachment.md).
- [History](docs/history.md) for undo and redo of application changes, with grouping, a size limit, shortcuts and buttons.
- [Settings page](docs/settings-page.md) with sections, search, dependent settings, reset and undo.
- [Questionnaire](docs/questionnaire.md) that checks each answer and ends with a review.
- [Carousel](docs/carousel.md) with optional playback that waits while you point at it or focus it.
- [Grid Layout](docs/grid-layout.md) for dashboard widgets that move and resize by pointer or keyboard.
- Form, choice, media, loading and content controls. The [API guide](docs/api.md) lists every source file.
- [Component guides](docs/components/) with examples that are compiled by `./scripts/check-guides`.
- [Alert Dialog](docs/alert-dialog.md) supports an explicit decision, cancellation during work, failure and retry. Focus enters on Cancel. Empty or whitespace-only labels are rejected.
- [Tabs](docs/api.md#tabs), horizontal or vertical, as one Tab stop or many. On Linux a screen reader hears a tab list, and each tab leads to its panel.
- The [MIT License](LICENSE) now covers Plasma UI for Blood. Dependencies keep their own licenses.
- The [Windows starter guide](docs/getting-started.md#prepare-windows) covers prerequisites and the first window, with measured results and limits.
- [Agent steps](docs/agent-steps.md): Task, Plan, Tool with approval, Queue, Reasoning and Chain of Thought.
- [Results](docs/results.md): Stack Trace, Test Results, Terminal output, Subagent and Trace.
- [Prompt](docs/prompt.md): Prompt Input, Suggestions, Context, Model Selector, Sources, Inline Citation and Checkpoint.
- [Chat](docs/chat.md): a transcript and prompt with streamed replies, stop, retry and long history. Messages gain a Stopped state.
- [Split button](docs/api.md#menu) that joins an action and its menu in one outline.
- [Select](docs/components/select.md) with an anchored list, groups, disabled options and typing, plus a compact version.
- [Combobox](docs/components/combobox.md) with several choices, new items and results that arrive later.
- [Date Picker](docs/date-picker.md) for one date or a start and end, with limits, blocked weekdays and presets.
- [Time Field](docs/time-field.md) with 12-hour entry, seconds and limits that can cross midnight.
- [Chart](docs/components/chart.md) for lines, areas, bars, pies, donuts and candlesticks, and [plot helpers](docs/components/plot.md) for others.
- [`reveal_focus`](docs/api.md#keep-focus-in-view) scrolls to a control that gains focus from the keyboard or a screen reader.
- [`ItemTransfer`](docs/components/item-transfer.md) moves items between lists by pointer or keyboard.
- [`DockLayout`](docs/components/dock.md) arranges panels in tabs and splits, and saves the layout.
- [`Editor`](docs/components/editor.md) edits code with highlighting, folding, search and undo.
- [`TextView`](docs/components/text-view.md) shows Markdown or HTML that people can select and copy.
- [`CommandPages`](docs/components/command-pages.md) searches commands with late results and nested pages. `CommandPalette.announcement` lets a screen reader follow the highlighted command.
- [`DataGrid`](docs/components/data-grid.md) shows thousands of rows, with sorting, resizable and hidden columns, row selection and copying.
- [`TitleBar`](docs/components/title-bar.md) draws a title and window buttons. The staged Linux host can move, minimize, maximize and restore an application window.
- [Platform services](docs/platform.md) cover scale, visibility, close handling, menu export and optional desktop notifications.
- [Speech](docs/speech.md) manages application-owned dictation and readback, including permission, cancellation and timeout.
- The [Linux host](docs/desktop-integration.md) supports external file drops, Menu and touch hold. The accessibility bridge accepts numeric requests from readers.

### Fixed

- Reduced warm redraw work and allocations across data-heavy controls: `TerminalGrid` coalesces contiguous 1-column printable ASCII runs sharing styling while keeping cursor, wide-grapheme and non-ASCII cells individual; `DataGrid` replaces per-cell column scans with a running visible-column counter and lazily caches cell styles; `Editor`, `CodeBlock`, `routing_matrix`, `VirtualList`, `calendar`, `select` and `DocumentMap` lazily hoist loop-invariant styles; `ColorPicker` precomputes its checkerboard pair and uses `canvas_static` (along with `select`'s arrow); `Scope` and focused `VirtualList` format long accessibility values without warm heap allocations using `std.text.write_decimal`; and unavailable `routing_matrix` cells now use `Palette.tab_off_ink()` to match disabled chips and status items.
- Buttons have one cyan focus edge. Only filled buttons, whose edge would not show, keep Blood's outer ring. Everything else follows the same rule, including trees, tables, data grids, the editor, the terminal, tasks, stack traces and [one-time codes](docs/otp.md). Disabled buttons lose their fill and keep an outline.
- Empty search, date, time, token and property fields mute their hints, so a hint no longer looks like a value. Narrow time segments no longer show a cut-off name.
- Close, add, remove, month arrow and overflow symbols are drawn as [vector icons](docs/icon.md) and stay centered in any font. Grid layout has a corner grip that mirrors in right-to-left layouts.
- [Charts](docs/components/chart.md) and `TimeBrush.plot` now show keyboard focus. Blood paints no border on a bare canvas, so they never had one. Carousel slides and title bar buttons use the same cyan edge. A [Range Slider](docs/range-slider.md) outlines only the thumb being moved, not half the rail. Toolbar links are underlined only as far as their text.
- Title bar buttons, attachment and token actions and the desktop example draw their symbols as icons, with spoken names. Set `Chip.glyph` to do the same in your app. It shows the same hover, selected and focus marks as a text chip. `node_label` now names a control made of several nodes as a whole.
- Disabled controls look disabled in high contrast. Their text is a mid gray, and fields, selects and sliders use a fainter edge from the new `Palette.disabled_edge()`. A disabled switch is an outline with a gray knob in every theme. Disabled chips and status items fade.
- The current cell of a data grid has a neutral border at rest. It turns cyan only while the grid has keyboard focus. Task rows have a small inset, so their icons stay clear of the edge.
- [Scroll edges](docs/scroll-fade.md) use hairlines beside the content. Actions in alerts, toasts and empty states fit their labels.
- Vertical tabs keep the selection mark clear of keyboard focus. Radio buttons have more room inside the focus border. The narrow Navigation demo reserves room for the open panel, and the Menus demo keeps its buttons in place as the status changes.
- Empty inputs and textareas show a quieter hint. Switch labels have more room beside the focus ring, and data grid headers use one continuous band with space before the sort arrow.
- Studio tools are grouped by task. The overlay designer uses pressed toggles, mixer labels line up with the meters, and the clip timeline shows times beside the sliders. The optional `fit_width` argument on `TreeGrid.render` lets columns share spare width without changing preferences.
- Fixed dark backgrounds behind channel names in light mode. Tree grid headings now align with their values. Studio tools use outlined cards, muted disabled actions and aligned preference and layer columns. The schedule keeps the date and time zone together.
- The Studio launcher switches the Documents theme and remembers its own spacing until the window closes. Escape returns to Tools or, at narrow widths, Quick open. Tree branches, heatmap warnings and the overlay canvas have clearer keyboard focus.
- [Studio tools](docs/desktop-example.md#studio-tools) now keep the heatmap, label coordinates and expanded session log visible at 540 × 400. The control room stacks actions below status, and the control desk offers a separate segment chart when it cannot fit beside the mixer. `TimeBrush.plot` accepts an optional height.

- The optional [Linux text host](docs/text.md#shared-linux-layout) resolves missing glyphs and lays out mixed-direction labels and editable fields in visual order.

- With the Linux bridge, tables report their size, rows, cells and column headers, and Orca speaks every move between similar rows.
- Focusing a tall text no longer scrolls the buttons above it out of view.
- Textarea drew blank once scrolled past its 64th line.
- A number pasted with a trailing line break or space is now accepted.
- Typing over a selected search in the command palette or Combobox now replaces all of it.

### Compatibility

- `QuietStyle.transparent` now defaults to `true`, so `.Quiet` buttons show the surface behind them. Set it to `false` where a quiet button needs an opaque fill over other content.
- The high contrast palette now sets `tokens.interaction.disabled_text`. An app that replaces `tokens` there should carry the value over.
- `plasma.Glyph` has seven more variants (`Left`, `Right`, `Plus`, `Minus`, `More`, `Minimize` and `Maximize`), so an exhaustive `match` on it needs them or a `_` arm.
- Replace `box.adjust(grip, start, at, crop, aspect, snap)` with `box.adjust(grip, start, at, plasma.TransformOptions { crop, aspect, snap })`. Omit the options for an unconstrained drag.
- The [starter](docs/getting-started.md) follows a branch. Use the Git tag `v0.3.0` to select this release and commit the resolver lockfile with your application.
- Blood 0.0.28 is the tested compiler. The workspace leaves compiler selection open. See [updating Blood](docs/gallery.md#updating-blood) for the lockfile and Linux SDK steps.
- Input Overlay compatibility covers a temporary workspace on Blood 0.0.26. Its dependency selection is separate.
- `plasma.Locale` has six more variants, so an exhaustive `match` on it needs them or a `_` arm. Calendar days are now named “February 29, 2024” in US English instead of “29 February 2024”.
- The gallery's entry is now `launcher.main`. `./run.sh` is unchanged.

This entry covers development since [2bd92e4](https://github.com/zomlit/plasma-ui/commit/2bd92e4). The API remains experimental.
