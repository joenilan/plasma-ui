# Reading direction

## Baseline

**Measured by source inspection on Blood 0.0.24.** `pkg/ui/view.blood` resolves the current container in `View.rtl` and inherits direction at attachment in `directed_slot`. At the root, inherit means left to right. In a right-to-left scope Blood swaps leaf insets and aligns default text to the right. `pkg/ui/slab/layout.blood` reflects each direct child before descending. The setting rail, its thumb, the checkbox mark and the picker chevron already use logical placement through those boxes. Keep the larger end inset on the declared right. Manually swapping that padding a second time would leave the glyph on top of the label.

The [previous keyboard example](keyboard.md) reversed the tool declaration order itself. That changed accessibility order while the rest of the sample stayed left to right. [Slider](../plasma/slider.blood) already reads the enclosing direction for its horizontal gestures. Segmented options always bound Left to the preceding index. No shared anchor alignment existed. Time-series plots and level meters have physical axes. Switching reading direction leaves their sampled data intact.

The comparison uses the local Density checkout with the same timing loop from the [direction probe](../scripts/native/direction.blood) in each build. The original plain and accessible releases were saved before editing the library and gallery.

## Shared direction

Use [direction_style](../plasma/direction.blood) on the existing root or any nested box. The [gallery](../examples/gallery/keyboard.blood) keeps its settings and code left to right while the sample, heading, hints and shortcut labels follow its own direction. Keep logical declaration order and derive navigation from the same explicit value. A custom child can read its resolved direction with `reading_direction(v)`. Capture that value at a trigger for a separately mounted layer. `inline_x` aligns to Start, Center or End. `align_popup` also fits horizontal bounds and leaves vertical placement to the caller. Overlay hosting, dismissal and collision policy belong to milestone 2.

**Measured.** The first 86 gallery tests passed including [nested scope, pointer, placement and arrow checks](../examples/gallery/direction_tests.blood) and the [slider gesture suite](../examples/gallery/slider_input_tests.blood). Tests cover two levels of inheritance, both explicit directions, switch travel, the picker arrow, checkbox mark, segmented wrap, oversize panels and nonzero origins.

## Keyboard and assistive bounds

**Measured on private Xvfb.** The [external AT-SPI client](../scripts/native/theme/direction.py) visited Keyboard navigation in dark Regular and light Compact. With the former implementation the RTL tree listed Draw, Erase, Move, Select. In the updated gallery both directions export Select, Move, Erase, Draw. In the 820 × 486 dark window the left edge of Select changed from 193 to 654 points. Draw changed from 654 to 193. The narrow 480 × 470 window swapped 165 and 395. Erase remained disabled. Clicks used the reader's screen rectangles. The forward arrow moved to Move and then to Draw. Tab reached Horizontal and Shift+Tab returned to Draw. Alt+S restored Select. The [scene checks](../examples/gallery/direction_tests.blood) also change direction with Move focused, including high contrast, and verify both font availability paths.

The previous [pixel test](../scripts/native/idle/check.py) sampled the orientation button at y = 169 on the saved Density build. Its top focus border is at 168. The test now checks that border and the mirrored edge of Focus tools. Vertical Up and Down, automatic selection, bounded navigation, mnemonic keys, the visible focus ring and the disabled item passed in both themes.

## Mixed text on Linux

The original [failed rendering](screenshots/direction/single-run-repro.png) had correct logical text in the reader. The [staged Linux host](text.md#shared-linux-layout) now handles the single label. To reproduce the old defect with the stock host, replace the gallery's bilingual row in an RTL container with a single default-face label.

```blood
v.text("keys","קיצורים · Shortcuts",label)
v.describe_heading()
```

**Measured.** Blood 0.0.24's Linux host adds the entire span to one HarfBuzz buffer in `pkg/ui/linux/text_linux.c`, guesses one direction, and shapes once. The equivalent measurement code is in `wgpu_linux.c`. Each checks one fallback face. Here Fontconfig resolved the default and fallback to Noto Sans. The Latin word appeared backward and the Hebrew letters were missing. The generic scene test helper `Access.speak` independently replaces non-ASCII bytes with question marks. The test decodes the actual UTF-8 label bytes and the native client checks both names.

The gallery now emits two explicit text runs with locale tags and a single heading. On first use the window tries Noto Sans Hebrew, DejaVu Sans and Liberation Sans in that order. If all fail it keeps the English heading. A successful registration invalidates the staged input draft once. Without that invalidation the new run appeared only after another input. No font is bundled. The direction API deals with layout. General mixed-script shaping inside an arbitrary string, automatic fallback and reader voice selection remain unverified under Text and font metrics.

## Private screenshots

The [before and after gallery](screenshots/README.md#direction) contains both directions at 820 × 486 and 480 × 470, at 1× on a 1280 × 1024 private Xvfb display with 96 dpi. The app, desktop bus, home directory and accessibility registry were test-owned. The first block uses dark Regular and the second light Compact. Use the same theme for comparisons.

| Mode | Left to right | Right to left |
| --- | --- | --- |
| Dark | [![Left to right](screenshots/direction/ltr-dark.png)](screenshots/direction/ltr-dark.png) | [![Right to left](screenshots/direction/rtl-dark.png)](screenshots/direction/rtl-dark.png) |
| Light | [![Left to right](screenshots/direction/ltr-light.png)](screenshots/direction/ltr-light.png) | [![Right to left](screenshots/direction/rtl-light.png)](screenshots/direction/rtl-light.png) |

## Direction update costs

**Measured with the [headless probe](../scripts/native/direction.blood).** Each release binary ran on a 480 × 470 gallery scene with a fake shell and outline text. Each case switched reading direction 20 times to warm up and then 1,000 times for timing. Both experiments used five rounds in A, B, B, A order. The [raw data](direction-updates.csv) record 10 runs per cell. The table shows the median of the block means in microseconds per change. All 160,000 measured changes across both experiments recorded zero Blood heap allocations and zero bytes. Each case finished with an idle step.

| Density and axis | Before | After | New layout with prior button | New layout with Toggle |
| --- | ---: | ---: | ---: | ---: |
| Regular horizontal | 49.139 | 52.365 | 51.809 | 52.092 |
| Regular vertical | 48.348 | 51.771 | 50.731 | 51.783 |
| Compact horizontal | 49.463 | 52.554 | 51.962 | 52.727 |
| Compact vertical | 48.941 | 52.441 | 51.612 | 52.588 |

**Inferred.** The full gallery now takes about 3.1 to 3.5 µs longer to switch direction. The example used to reverse just the order of four buttons. It now mirrors a whole subtree, keeps nested LTR scopes, adds a second text run with its own metadata and exposes a named, checked Toggle. In a separate disposable build replacing just the Toggle with the old button saved 0.3 to 1.1 µs. The rest of the difference cannot be assigned to a single operation. The headless test includes message dispatch, layout and the semantic tree. It excludes font registration, native input, the desktop bridge, shaping on the host and presentation.

## Release measurements

**Measured on Linux with Blood 0.0.24.** The baseline was the previous local Density build. The [native harness](../scripts/native/theme/direction.py) alternated before and after for three pairs of plain releases on private Xvfb. The [raw measurements](direction-performance.csv) include the time from process launch to the first successful present on Appearance. After opening Keyboard navigation and warming both directions, each run measured a five-second interval on the RTL sample followed by 20 changes via Space. It checked the selected border at the opposite edge on every change. CPU and allocation counters cover only the gallery process. CPU per change includes input, rendering and presentation. The figures below are medians.

| Measurement | Before | After |
| --- | ---: | ---: |
| First present | 495.932 ms | 491.826 ms |
| Resident memory | 231,912 KiB | 231,988 KiB |
| Idle CPU, one core | 0.01066% | 0.00980% |
| Idle presentations per second | 0 | 0 |
| Idle intercepted heap requests | 0 | 0 |
| CPU per direction change | 9,596.42 µs | 9,353.53 µs |
| Plain release | 1,620,432 bytes | 1,620,432 bytes |
| Release with opt-in bridge | 1,632,784 bytes | 1,632,784 bytes |

Each plain interval showed two blocking poll returns. Every 20-change block presented exactly 20 frames and made 2,406 intercepted allocation requests for 498,560 bytes. There were no failed presentations. Separately, the accessible builds each stayed at zero presentations during one three-second observation per theme with the private reader connected. The dark interval recorded no allocations in either build. Light recorded two requests for 56 bytes in each. Their exact source was not isolated.

**Inferred.** The measurements show no increase in presentation count or native allocation volume. The 76 KiB median RSS increase is inside the observed variation. Three pairs cannot establish a consistent startup or CPU improvement. Neither the Xvfb test nor the headless test measures physical input latency, GPU time or native Wayland presentation.

## Repeat locally

Use the [Linux prerequisites](../README.md#linux-prerequisites) and [accessibility setup](semantics.md#repeat-locally). The bilingual native assertion requires Noto Sans Hebrew, DejaVu Sans or Liberation Sans with Hebrew coverage. Save the trusted prior release binaries before rebuilding. The baseline predates the `hebrew` field, so omit only that initializer when building the same headless loop against it.

```sh
source scripts/blood-env
lock="$HOME/.cache/blood-heavy.lock"
flock --close "$lock" ./run.sh --test
flock --close "$lock" scripts/native/build plain
flock --close "$lock" scripts/native/build accessible
flock --close "$lock" scripts/native/build direction
flock --close "$lock" build/native/direction
flock --close "$lock" scripts/native/theme/check --direction
flock --close "$lock" scripts/native/idle/run --gallery build/native/plain --keyboard build/direction/keys --seconds 3
flock --close "$lock" scripts/native/atspi/check
flock --close "$lock" scripts/test-overlay
```

Append a saved Density accessible executable to `--direction` for the before captures. To compare native process costs, use `scripts/native/theme/check --direction-cost` followed by the path to the previous plain release under the same lock.

## Verification

**Measured on Blood 0.0.24.** The workspace check and five lints passed with zero findings. The gallery passed all 87 tests, including the palette contrast suite. Plain and accessible release builds, native keyboard checks, the external AT-SPI client, the independent accessibility suite and both themes passed. The stock Linux host still reports `CAP_A11Y=0`. The reader used the opt-in bridge.

The local working-tree library passed all 67 isolated Input Overlay tests and its private offline demo. The frozen Git dependency check passed separately on the older committed core at `4e9fd11a471a`. Direction remains local. Neither consumer was edited or repinned. The current core digest from `(cd plasma && sha256sum *.blood | sha256sum)` is `d0cd6ee163dbafc1adf017026fa7fa3b39663dee7282ba64ab0dab31777612fc`.
