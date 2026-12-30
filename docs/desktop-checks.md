# Checks for docks, editors, text and commands

These checks cover [moving items between lists](components/item-transfer.md), [Title Bar](components/title-bar.md), [Dock](components/dock.md), [Text View](components/text-view.md), [Editor](components/editor.md), [Command Pages](components/command-pages.md) and the [command palette](api.md#command-palette).

## Windows

**Measured on 2026-12-29.** All 35 pages behind More passed in dark, light and high contrast. That is 105 private Xvfb windows. Each window covers regular and compact density at 820 × 486 and 480 × 470. The [driver](../scripts/native/theme/more.py) uses real key and pointer events and reads names and states through the Linux accessibility bridge. The Menus page passed in the same themes.

There are [240 captures](screenshots/README.md#desktop-examples) of the six pages. The additional 12 show cross-block selection in Text View. On the follow-up run, both drag directions copied the expected prose, tab-separated cells, link label and code to the private X11 clipboard at both widths and densities in each theme. The driver copied a different heading between gestures to guard against a stale clipboard. Only Text View was rerun for this change.

These windows found one gallery fault. Command Pages ignored every key in a real window, because the gallery blocked its events while a dialog was open. A test now drives it through the whole gallery.

## Speech

**Measured with Orca in dark regular windows.** These are synthesis commands. Physical playback was not monitored.

| Example | Spoken |
| --- | --- |
| Drag & Drop | “Move Drums to Shelf, position 2 of 3” |
| Dock | “Mix, tab 1” “Mix, tab 2” “Cancel” |
| Text View | “Heading” “Voice first, then music.” |
| Editor | “Mixer code, line 2. Check gain, line 2 entry.” |
| Command Pages | “Commands, 3 results, Mute audio, 1 of 3” “Audio output, opens page, 2 of 3” |
| Command palette | “New note, Ctrl+N, 1 of 15” “Open recent, Ctrl+R, 2 of 15” “Zoom in” |

Orca said nothing when the highlight moved in either command search. It does not repeat a description that changes while focus stays put. Both now announce the highlighted command.

## Replacing a search

In the command palette and Combobox, selecting all and typing could leave the end of the old search behind. Typing over “nothing here” kept its last two letters. A Blood 0.0.25 field with a description uses the description's length for its selection, so “No results” hid the end of a longer search.

Combobox, the command palette and Command Pages no longer describe the field. The two command searches link it to a separate note, and all three announce the text. Tests now replace a long search in each one. After this change the Combobox, Command Pages and Menus windows, their Orca runs and the consumer check passed again. The other windows ran before it.

## Cost

**Measured on Linux.** Redraw times are the median of three runs of 1,200 updates without a display. Idle is process CPU time over one 3-second sample per theme.

| Example | Median µs per redraw | Allocations per redraw | Idle ms, dark | Idle ms, light | Idle ms, contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drag & Drop | 47.882 | 0 | 0.311 | 0.333 | 0.526 |
| Title Bar | 58.538 | 0 | 0.392 | 0.316 | 0.409 |
| Dock | 56.424 | 0 | 0.279 | 0.333 | 0.491 |
| Text View | 54.783 | 0 | 0.277 | 0.318 | 0.507 |
| Editor | 66.463 | 0 | 0.287 | 0.305 | 0.358 |
| Command Pages | 37.661 | 0 | 0.386 | 0.429 | 0.274 |

**Text View follow-up, Linux, Blood 0.0.26.** With the additional code block and inline examples, three headless runs of 1,200 invalidated redraws at 820 × 486 after 60 warmups measured 59.809, 59.965 and 66.885 µs per redraw. The median was 59.965 µs, with zero heap allocations in the timed loops. The earlier 54.783 µs fixture above contained less content. The headless probe excludes image upload, window text preparation and GPU rendering. The private wide regular window recorded 0.252, 0.282 and 1.054 ms of idle CPU time in one three-second sample each for dark, light and high contrast. All three recorded zero presents and allocations.

Prompt measured 53.835 µs in the same runs, against 53.411 µs in the [earlier checks](picker-checks.md#cost).

No example drew a frame or allocated while idle. The plain gallery executable grew from 3,308,048 bytes at `06ba621` to 3,529,232, one build each.

## Reproduce

Run these under the shared Blood lock. Build with `scripts/native/build accessible`, then run `scripts/native/theme/check` with `--more`, `--more-speech` and `--menus-speech`. For the timings run `scripts/native/build more` and execute `build/native/more` three times.

## Compatibility

The working tree passed `blood check`, both lints and all 634 gallery tests on Linux. The [working-tree consumer check](../scripts/test-overlay) passed all 67 Input Overlay tests and the private offline demo. Windows was not checked.
