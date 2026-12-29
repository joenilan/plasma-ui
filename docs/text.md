# Text and font metrics

The [shared Linux layout](#shared-linux-layout) covers ordinary labels and fields in the staged gallery. The [prepared label](#prepared-labels) remains available for color textures and explicit line fitting. The original stock-host diagnosis follows.

## Reproduction

**Measured with Blood 0.0.24 on Linux.** The [small fixture](../scripts/native/text/fixture.blood) declares three plain text labels in the default 20 pt face. The [native test](../scripts/native/theme/metrics.py) ran an independent AT-SPI client and captured [dark](screenshots/text/stock-dark.png) and [light](screenshots/text/stock-light.png) windows at 480 × 210, 96 dpi, 1× on private Xvfb. All three names reached the client intact.

The [probe](../scripts/native/text/probe.c) calls the pinned SDK's width function and the actual internal shaping function used by the Linux renderer. Both resolved Noto Sans for the primary **and** reserve face on this host. The results in logical points were the same at backing scales 1× and 2×.

| Logical string | Measured width | Shaped advance | Missing glyphs | Visual Latin order | AT-SPI bounds at 1× |
| --- | ---: | ---: | ---: | --- | --- |
| Launch 🚀 | 85.578 | 85.578 | 1 | Launch | 86 × 28 |
| קיצורים · Shortcuts | 189.438 | 189.438 | 7 | stuctrohS | 189 × 28 |
| Shortcuts | 89.672 | 89.672 | 0 | Shortcuts | 90 × 28 |

The numeric agreement hid two defects. The rocket was a missing-glyph box. The mixed line reversed the English word and lost all Hebrew glyphs. The bounds are integer window coordinates returned by the bridge. The probe records advances, not ink extents.

## Host boundary

**Measured by source inspection.** At Blood revision `41b020de0f8213cccfbd1d538d937ca0eb4b9c1a`, `pkg/ui/linux/text_linux.c` lines 483–504 and `wgpu_linux.c` lines 2588–2605 shape the whole string in one HarfBuzz buffer with guessed properties. Both paths retry a missing glyph by scalar lookup in one alternate face. Neither analyzes the bidirectional runs of a paragraph or searches for another font that covers the whole grapheme. A single registered replacement face cannot correct run order.

A general fix for native fields belongs in Blood's shared shaping and measurement paths. It must preserve selection, composition and caret positions. Plasma can own a separate prepared static label with a single layout for metrics and rendering, preserving its complete logical text in Blood's accessibility tree. This leaves editable text and all unmodified `View.text` calls on the stock host. The SDK checkout and consumer snapshots stay untouched.

## Prepared labels

The opt-in [plasma.typeset package](../linux/typeset) is a separate Linux dependency used by the gallery. The [layout function](../linux/typeset/layout.c) uses Pango for script and font selection, bidirectional ordering and line breaking. Cairo paints the same fitted layout. Bounds include ink overhang and the logical line box. If necessary, the function shortens the last line at cursor boundaries and shapes the retained prefix with an ellipsis. The limit spans explicit paragraphs. A label narrower than the ellipsis returns an error.

The [Blood API](../linux/typeset/text.blood) keeps one window-owned texture and an optional set of logical metrics per prepared label. The view uses a fixed-size Text node with the original UTF-8 string, skips redundant host measurement and makes the host ink transparent. Blood's Linux text renderer skips zero-alpha runs. The node's image carries the visible glyphs. This preserves one logical label with the actual visual bounds. The integration depends on Blood 0.0.24's `View.decl.images` and `ui.engine.ImageAt` representation.

**Measured.** All 97 gallery tests passed. [Boundary tests](../examples/gallery/typography_tests.blood) compare 48 combinations of width, line count and sample text against Blood's grapheme iterator, covering combining accents, flags, skin tones and joined emoji. They also cover 1×, 1.5× and 2× backing scales, explicit line breaks, invalid sizes and reset. The [native resource check](../scripts/native/typebench.blood) confirmed identical measured and uploaded metrics for the three samples at all three scales, zero unknown glyphs, rejection of cross-window reuse, safe cleanup, and preservation of the prior label after a width failure. These checks exercise the installed fonts on this host. They cannot guarantee glyph coverage on another machine.

## Private gallery checks

Open **Text field → Typography**. Use Left or Right in the size control, Tab to Two lines and Space to switch line limits. Reset restores 100% and two lines independently of the editable source name. The [gallery implementation](../examples/gallery/typography.blood) prepares on the UI thread before the scene step and releases resources on exit. A draw callback during input processing never performs an upload.

**Measured in private Xvfb.** The [reader driver](../scripts/native/theme/metrics.py) found one label per sample at each scale and checked its bounds against the reported dimensions. At 100% the rocket line measured 97 × 28 pt, and the bilingual heading measured 163 × 28 pt. Inspection of the [captures](screenshots/README.md#text-and-font-metrics) confirmed a color rocket, readable Hebrew and the English word in forward order. The fixed test host provided both fonts. At 150% in a 480 × 470 window the rocket line measured 149 × 42 pt and the mixed line 247 × 42 pt. The paragraph shrank from 60 to 30 pt high as the line limit fell from two to one. The client still read the entire paragraph including the decomposed accent and joined emoji. Text size changed while the backing scale stayed 1×.

The measurement used dark Regular and light Compact on a private 1280 × 1024 display at 96 dpi. Both exposed the original Required hint next to Typography, retained keyboard focus across resize, restored the original size on reset and reopened the demonstration after releasing resources. Each three-second idle interval recorded zero presents, zero failures, one poll timeout and zero intercepted heap requests. At the original size the plain field remains available by turning Typography off. An independent reader regression initially stopped at Typography after Reset. The [native input sequence](../scripts/native/drive.c) and [AT-SPI assertion](../scripts/native/atspi/client.py) now check that stop and the following entry, including the original selection, validation and announcement checks.

**Measured.** The [raster ABI test](../scripts/native/text/raster.c) passed in a release build and with AddressSanitizer and UndefinedBehaviorSanitizer. Leak detection was disabled in the instrumented run. Five sample strings at three scales produced identical pixels in aligned and unaligned output buffers. The test also checked short buffers, sentinel bytes, alpha, malformed UTF-8, embedded NUL and invalid dimensions.

## Performance

**Measured with release builds on Blood 0.0.24.** The [probe](../scripts/native/typebench.blood) uses an actual private GPU window for uploads. The timed part invalidates the 480 × 470 gallery and steps it with a fake shell and outline text. It does not present. Five processes per case each warmed 20 updates and then ran 1,000 cached redraws or 100 line-limit changes. The table shows medians and ranges of the [five block means](text-updates.csv) in microseconds per scene update.

| Density | Cached | Toggle line limit |
| --- | ---: | ---: |
| Regular | 53.221 (50.420–124.772) | 332.238 (323.976–515.067) |
| Compact | 53.329 (51.031–95.900) | 310.090 (307.860–523.125) |

The initial probe recorded 100 Blood heap allocations for 20,000 bytes per 100 line changes. Reusing the existing label string alone left that count unchanged. Blood's `std.bytes.of_str` creates a new byte vector. The final code also reuses a UTF-8 scratch buffer and writes through the caller's pixel storage when its alignment permits. Across 10,000 cached redraws and 1,000 line-limit changes the final Blood heap deltas were zero calls and zero bytes. A new string, scratch growth and standalone measurement can still allocate. The timings varied substantially across processes, so the raw data retain all samples.

### Native process costs

The [native harness](../scripts/native/theme/check.py) compared the previous Localization binary with the updated gallery on the ordinary source field. Three alternating pairs typed and removed `x` ten times per process after warm-up. Three further runs switched the line limit 20 times with the prepared text visible. The probe waited for the expected pixels after each key. Startup ends at the first successful present on Appearance. RSS and CPU come from the gallery process during a five-second idle interval after opening the relevant example. Costs per operation include input, layout, rendering and presentation. The [native counter](../scripts/native/idle/count.c) intercepts successful nonempty malloc, calloc and realloc requests across the process. This includes the host libraries. It does not measure GPU memory, input-to-photon latency or physical scanout.

**Measured medians, three runs per column.** The [raw data](text-performance.csv) include the initial implementation, the buffer reuse change and the final pass with the required-field hint restored. Before and after refer to the same source field. The last column is the new example, with a different interaction.

| Measurement | Original field page | Current field page | Typography line switch |
| --- | ---: | ---: | ---: |
| Launch to first present | 1,100.040 ms | 2,196.326 ms | 607.083 ms |
| Resident memory | 232,080 KiB | 234,604 KiB | 244,556 KiB |
| Idle CPU, one core | 0.02475% | 0.02930% | 0.02425% |
| Idle presentations per second | 0 | 0 | 0 |
| Idle heap requests | 0 | 0 | 0 |
| Process CPU per operation | 11,854.11 µs | 12,210.77 µs | 11,081.36 µs |
| Intercepted requests per 20 operations | 2,413 | 2,413 | 6,908 |
| Requested bytes per 20 operations | 503,344 | 503,440 | 1,599,490 |

Every 20-operation block presented 20 frames. No presentation failed. The first implementation requested 3,021,890 bytes and 6,928 allocations per 20 line switches. The revised path saved 1,422,400 requested bytes per block, or 47.1%. It renders into the existing upload buffer when possible. Native shaping, buffers and presentation still incur costs. Use this API for labels that can retain their layout between changes.

**Measured variation.** The last set of three pairs included a 9,246.110 ms launch of the original binary and a 4,442.621 ms launch of the updated binary. Both were slow relative to earlier runs. The updated field page used 356.66 µs more CPU per edit at the median. Per-run values overlapped. It now draws a Typography toggle alongside the original Required hint. These samples cannot separate that extra work from system variation.

**Measured footprint.** The plain gallery grew from 1,669,584 to 1,690,064 bytes. The accessible build grew from 1,681,936 to 1,702,416 bytes. The ordinary field page's median RSS increased by 2,524 KiB. Opening the Typography example used another 9,952 KiB in the median. **Inferred.** The first difference is consistent with the new dynamic dependencies. The second includes font and texture setup. RSS includes shared pages and cannot attribute either change exactly. The core library's source digest is unchanged. These figures apply to the gallery that opted into the extension.

### Launch time

The first three field pairs gave 531.739 and 543.676 ms. After buffer reuse the medians were 542.857 and 849.426 ms. The same reference executable varied from 505.736 to 976.328 ms in that round. To check that spread, the [separate launch probe](../scripts/native/theme/metrics.py) reversed order on alternate pairs, after one untimed warm-up of each executable. It measured launch to first successful present on Appearance with the same one-millisecond polling loop, before the required-field caption was restored.

**Measured.** The [ten additional pairs](text-startup.csv) gave 519.672 ms before (471.178–977.818) and 508.503 ms after (495.065–832.173). Within pairs the median change was +5.995 ms. Five pairs got slower and five got faster. The same [ten-pair check on the final build](text-startup-final.csv) measured 723.155 ms before (529.997–889.418) and 784.753 ms after (534.740–1,004.882). The median paired increase was 37.107 ms. Six launches were slower and four faster.

**Inferred.** The final sample suggests a startup cost. The magnitude remains uncertain given the differences between pairs and between runs. The updated gallery links PangoCairo at launch and creates its first prepared layouts only after Typography opens. Isolate loader and first-present work under stable load before drawing a conclusion about the cause. The resident memory increase was more consistent.

## Repeat locally

Follow the [Linux prerequisites](../README.md#linux-prerequisites) and [bridge setup](semantics.md#repeat-locally). Use a local SDK checkout matching the lockfile. The rocket and mixed-script tests need fonts covering emoji and Hebrew. The gallery uses stock Blood plus a separate [Linux label package](api.md#prepared-linux-text). No SDK sources are modified.

```sh
source scripts/blood-env
lock="$HOME/.cache/blood-heavy.lock"
flock --close "$lock" scripts/native/text/probe
flock --close "$lock" ./run.sh --test
for name in plain accessible text-fixture typebench; do
    flock --close "$lock" scripts/native/build "$name"
done
flock --close "$lock" scripts/native/theme/check --text-fixture
flock --close "$lock" scripts/native/theme/check --text
flock --close "$lock" scripts/native/atspi/check
flock --close "$lock" scripts/native/text/bench
```

Save the previous plain and accessible binaries before rebuilding. Under the same lock, pass the previous accessible binary after `--text` to capture the baseline page. Run `scripts/native/theme/check --text-cost` and `scripts/native/theme/check --text-startup` with the previous plain binary as the final argument. Run the bench five times for a matching update series.

## Verification

**Measured on Blood 0.0.24.** The workspace check and all six lints passed with zero findings. The gallery passed all 97 tests. Both native releases, the private reader, keyboard and color checks, and the label resource probe passed. The core package remains unchanged from the Localization pass. Neither consumer was edited or repinned.

The local working-tree consumer passed all 67 tests and its private offline demo. A separate `scripts/test-package HEAD --native` run verified the frozen Git dependency, compiled the gallery and checked running, stopped and idle states at the earlier commit `4e9fd11a471a`. That commit predates `plasma.typeset`. The optional package was built from this workspace. It has no verified Git pin yet.

The stock Linux field still needs the [host fix](#host-boundary). Neither IME composition nor mixed-direction editing was repaired by the static-label API. No real display, physical GPU latency or automatic desktop font scaling claim follows from the private window tests.

## Staged symbol fallback

The first Blood 0.0.26 staging experiment tried an extra scalable symbol
face. It drew the rocket but still lost Hebrew and reversed the English
word. The [shared layout](#shared-linux-layout) replaces that experiment.
The stock host and the Input Overlay checkout remain unchanged.

## Shared Linux layout

The [Linux staging scripts](../linux/desktop/host/README.md) run on a
temporary Blood 0.0.26 copy. Run the gallery with `./run.sh` or
`./run.sh --accessible`. Importing the pure Plasma package alone does
not change a consumer's renderer. The host requires the PangoCairo
development files and installed fonts covering the scripts in use.

The [layout helper](../linux/desktop/host/text-layout.inc) uses the
resolved family, weight and quarter-pixel size for measurement, drawing
and editing. Basic Latin and Latin-1 stay on the original HarfBuzz path.
For complex single lines, Pango orders runs and selects a font per run.
[Glyph records](../linux/desktop/host/text-shape.inc) keep the logical
UTF-8 cluster offset. The [rasterizer](../linux/desktop/host/text-raster.inc)
uses that run's font and caches coverage in Blood's monochrome atlas.
The prepared-label path remains appropriate for full-color emoji and
paragraph wrapping. Fonts are supplied by the system.

Each window keeps up to eight recent grapheme maps for lines up to
4,096 bytes. The key includes the text, byte boundaries, size, face and
scale. Font registration, scale changes and teardown release the maps.
The staged probe repeated 1,000 reads at each scale, checked every
returned coordinate, confirmed no cache replacement and rejected an
invalid offset inside a Hebrew scalar.

The [field path](../linux/desktop/host/field-geometry.inc) keeps a strong
caret at each grapheme boundary and both visual edges of each selectable
grapheme. The [scene path](../linux/desktop/host/scene-runs.inc) stores these
edges with the frame's pointer routes. Preedit has a separate temporary
map. Logical selection, revision, clipboard and accessibility offsets
stay in text order. A selection across runs may paint more than one
rectangle. The disposable package extends its internal glyph stops, so
build its UI and authority packages from the same stage.

**Measured on 2026-12-29.** One stock run and one staged run of the
[Linux probe](../scripts/native/text/probe.c) at 20 pt. The earlier probe
used 16 units per point for drawing. Blood uses 64. Both paths now use
the same size. The seven missing Hebrew glyphs fell to zero at each
scale. The visual Latin sequence changed from `stuctrohS` to `Shortcuts`.
The probe checks each Hebrew cluster in visual order, a separate Latin
control, missing glyphs and agreement within 0.01 pt.

| Scale | Stock mixed, pt | Staged mixed, pt | Staged Launch with rocket, pt | Latin control, both, pt |
| --- | ---: | ---: | ---: | ---: |
| 1 | 189.438 | 165.001 | 98.483 | 89.672 |
| 1.25 | 189.450 | 165.001 | 98.483 | 89.688 |
| 2 | 189.438 | 165.000 | 98.482 | 89.672 |

The [editable fixture](../scripts/native/text/field.blood) checks Latin
and Hebrew hits, caret order, disjoint selection coverage, preedit
underline, UTF-16 replacement range, IME position, combining accents and
a joined emoji. **Measured** in a private Xvfb release process, 64 warm
layout, paint, stop and hit checks made zero additional Blood heap
allocations. This excludes native font lookup and rasterization on
cache misses.

Run the following from the project root under the shared build lock.
Each step uses a private display when a window is needed.

```sh
scripts/native/text/probe
scripts/native/text/probe --staged
scripts/native/text/field
scripts/native/build text-fixture
scripts/native/theme/check --text-fixture
scripts/native/build accessible
PLASMA_ORCA=1 scripts/native/atspi/check dark
scripts/native/atspi/check light
scripts/native/theme/check --text
```

### Linux host cost

**Measured** on private Linux Xvfb, Blood 0.0.26. In one run per theme,
the [plain labels](screenshots/README.md#text-and-font-metrics) exposed
165 × 28 window pixels for the mixed heading in dark, light and high
contrast. The external AT-SPI client read the original logical name.
The [field driver](../scripts/native/drive.c) pasted mixed text and used
Shift+Right through a direction boundary. The [reader](../scripts/native/atspi/client.py)
returned scalar offsets 1–4 and the caret at 4 in both dark and light.
A pixel check measured two highlighted bands separated by 14 pixels
in each theme. The first implementation passed direct field tests but
drew a single band through intervening letters in the gallery. Testing
the separate declared-field paint path exposed that regression.

**Measured** in one release run of the [prepared-label bench](../scripts/native/typebench.blood)
per density. After 20 warm-ups, 1,000 cached redraws averaged 54.802 µs
Regular and 55.304 µs Compact. A further 100 line-limit changes per
density averaged 357.222 µs and 319.857 µs respectively. Each timed loop
recorded zero Blood heap allocations. These scene steps exclude native
presentation. The separate Typography window checks recorded no
presentations or failures in a three-second idle sample per theme.

The working-tree Input Overlay on Blood 0.0.25 passed 67 tests and the
private offline demo. It does not inherit the staged host. These checks
exclude physical input devices, other font installations, platform IME
candidate panels, Windows and macOS. Preedit was supplied to the editor
through its public API.

**Measured** against the local 152-capability Linux build with the
earlier symbol fallback. One matched pair of three-second home-page
idle samples on private Xvfb, using the plain release. The executable
grew from 3,676,704 to 3,684,896 bytes. RSS was 236,196 and 236,156 KiB.
Process CPU was 0.00642% and 0.00644% of one core. Both recorded zero
presentations, zero failures and two poll timeouts. The accessible
release grew from 3,746,400 to 3,758,688 bytes. **Inferred** from the
sample size, the idle measurements cannot establish a performance trend.

**Verification on 2026-12-29.** One gallery invocation aborted with a
Blood SIGABRT before it reported any test results. All 667 tests passed
with `BLOOD_JOBS=1` and all 667 passed again with normal parallelism
and `BLOOD_NO_VERDICT_CACHE=1`. The abort was not reproduced and its
cause is unknown. A separate staged run of the C text probe passed with
Clang AddressSanitizer and UndefinedBehaviorSanitizer enabled. Leak
detection was disabled. The workspace check and six lints passed with
one existing argument-order advisory in `plasma/button.blood`.
