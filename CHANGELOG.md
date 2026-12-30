# Changelog

This is a short record of changes that affect Blood applications. The [activity log](docs/PROGRESS.md) has the measurements and development history. Use the [release note outline](docs/release-notes.md) when preparing a release.

## Unreleased

See the [0.2.0 Blood candidate](docs/plasma-0.2.0-candidate.md) for the exact revision, rollback instructions and platform checks.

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
- The [MIT License](LICENSE) now covers Plasma UI. Dependencies keep their own licenses.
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

- The optional [Linux text host](docs/text.md#shared-linux-layout) resolves missing glyphs and lays out mixed-direction labels and editable fields in visual order.

- With the Linux bridge, tables report their size, rows, cells and column headers, and Orca speaks every move between similar rows.
- Focusing a tall text no longer scrolls the buttons above it out of view.
- Textarea drew blank once scrolled past its 64th line.
- A number pasted with a trailing line break or space is now accepted.
- Typing over a selected search in the command palette or Combobox now replaces all of it.

### Compatibility

- The package reports 0.2.0. The [starter](docs/getting-started.md) follows a branch. Keep the resolved revision in your lockfile when comparing builds.
- Blood 0.0.26 is the workspace toolchain, for the library, gallery, examples and Linux packages. See the [checks and changes](docs/getting-started.md#blood-0026) and the [Windows notes](docs/getting-started.md#what-is-proven-on-windows).
- Input Overlay uses an earlier snapshot on Blood 0.0.25. See the [0.0.25 compatibility warning](docs/plasma-0.2.0-candidate.md#blood-0025-compatibility-warning) before changing a pin.
- `plasma.Locale` has six more variants, so an exhaustive `match` on it needs them or a `_` arm. Calendar days are now named “February 29, 2024” in US English instead of “29 February 2024”.
- The gallery's entry is now `launcher.main`. `./run.sh` is unchanged.

This entry covers changes on `main` since [2bd92e4](https://github.com/zomlit/plasma-ui/commit/2bd92e4). Unreleased entries do not establish a release date or a compatibility guarantee.
