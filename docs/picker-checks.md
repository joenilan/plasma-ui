# Checks for selects, dates, times and charts

These checks cover [Select](components/select.md), [Combobox](components/combobox.md), [Date Picker](date-picker.md), [Time Field](time-field.md), [Chart](components/chart.md) and [Plot](components/plot.md).

## Windows

**Measured on 2026-12-29.** All 29 pages behind More passed in dark, light and high contrast. That is 87 private Xvfb windows. Each window covers regular and compact density at 820 × 486 and 480 × 470. The [driver](../scripts/native/theme/more.py) uses real key and pointer events and reads names and states through the Linux accessibility bridge. The Menus page passed in the same themes.

There are [288 captures](screenshots/README.md#pickers-and-charts) of the five new pages. Plot has no page of its own. Chart draws with it.

The first narrow run found a gallery fault. Tab and a screen reader could not reach a control scrolled fully out of sight, because Blood does not scroll to a control that gains focus. The gallery now calls [`reveal_focus`](api.md#keep-focus-in-view), and tests walk every example in a short window in both directions.

## Speech

**Measured with Orca in one dark regular window per page.** These are synthesis commands. Physical playback was not monitored.

| Example | Spoken |
| --- | --- |
| Select | “Speakers, Desk button. 1 of 6.” “Headphones, Desk button. 3 of 6.” |
| Combobox | “Loading results” “Results, Drums, not selected, 3 of 4” “Drums selected” |
| Date Picker | “February 2024, table with 5 rows 7 columns” “Wednesday column header, February 28, 2024” (updated 2026-12-29) |
| Time Field | “Reminder, hour entry.” “Reminder, second entry.” |
| Chart | “Daily levels image Tue, Input 42 dB, Output 24 dB, 2 of 7” “Wed, Input 36 dB, Output 28 dB” |

The Linux bridge did not let a screen reader focus a chart. It now treats an image with samples to choose as focusable. The bridge's own tests cover this.

## Cost

**Measured on Linux.** Redraw times are the median of three runs of 1,200 updates without a display. Idle is process CPU time over one 3-second sample per theme.

| Example | Median µs per redraw | Allocations per redraw | Idle ms, dark | Idle ms, light | Idle ms, contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| Time Field | 55.603 | 0 | 0.350 | 0.369 | 0.307 |
| Select | 48.494 | 0 | 0.409 | 0.340 | 0.342 |
| Combobox | 41.108 | 0 | 0.383 | 0.316 | 0.336 |
| Date Picker | 51.922 | 0 | 0.389 | 0.400 | 0.386 |
| Chart | 55.622 | 0 | 0.359 | 0.360 | 0.359 |

Prompt measured 53.411 µs in the same runs, against 53.449 µs in the [earlier checks](settings-checks.md#cost).

No example drew a frame or allocated while idle. The plain gallery executable grew from 3,123,728 bytes at `a96ac80` to 3,308,048, one build each.

## Reproduce

Run these under the shared Blood lock. Build with `scripts/native/build accessible`, then run `scripts/native/theme/check` with `--more` and `--more-speech`. For the timings run `scripts/native/build more` and execute `build/native/more` three times.

## Compatibility

The working tree passed `blood check`, both lints and all 583 gallery tests on Linux. The [working-tree consumer check](../scripts/test-overlay) passed all 67 Input Overlay tests and the private offline demo. Windows was not checked.
