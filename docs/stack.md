# Overlay and dialog stack

## Ownership

**Measured from the starting source.** [Root View](../plasma/root.blood) owns a window's focus scopes and announcements. [FocusScopes](../plasma/scopes.blood) stores an opener and fallback position per modal. [Portal](../plasma/portal.blood) draws only in a matching root, after its source. [Dismissable Layer](../plasma/layer.blood) carries an owner's lifetime, panel, policy and reason through input dispatch. The Focus trap sample used an independent boolean for its tip and chose the restoration target in its own handler.

The ordering contract uses the window root as the only owner.

- Nonmodal panels are peers in insertion order above the base. The last panel has first refusal on dismissal. Base actions remain available. Opening a modal suspends these panels without losing the opener.
- A modal wins over the page and its panels. A panel opened inside the modal belongs to it, sits above it and closes first. Nested dialogs keep the parent's state and return address. Only the innermost dialog renders above the base and participates in focus, hit testing and reading order. Its scrim blocks the base. A rejected dismissal never falls through.
- Replacement validates the new key and initial focus before changing the current dialog. It preserves the original return address and issues a fresh lifetime even when the key is reused.
- Ordinary close rechecks the top lifetime. Deliberate removal of a modal owner also retires its descendants and restores once. The app supplies the surviving focus order so a disabled or removed target falls back safely. A departing nonmodal peer can be retired without stealing focus from the destination.
- Closing the window retires every lifetime and posts no commands. Reopening requires a new window ID. An application still owns which actions commit and when an origin disappears. No polling or global registry is involved.

## Scene tests

**Measured on Blood 0.0.24.** The gallery passed 138 tests, up from 133 at the Dismissable Layer baseline. The first lint identified the risk of swapping positional boolean flags. The [public API](api.md#overlay-and-dialog-stack) now takes a named `OverlayPolicy`. Blood check and the library, gallery, accessible example and Linux bridge lints passed with zero findings on the updated code. The combined gallery tests passed again.

The [five new cases](../examples/gallery/stack_tests.blood) exercise two peers at the same coordinates, owner removal, foreign windows, top-only rejection, nonmodal policy and focus departure, atomic replacement and disabled targets, suspension and window teardown. The same mouse point activates the top peer first and the remaining peer after removal. Replacement preserves the original opener and sends one focus command. A failed replacement sends none. Reopening the same ID rejects old requests. These lifetimes last until removal or replacement. Merely covering a peer suspends it.

The gallery test drives the tip through three levels of dialogs in all three palettes and both densities at 480 × 470. It checks accessible isolation, initial Cancel focus, stale confirmation, the changed action name, restoration through every opener, reset and quiescence. The application stores the pinned group. Plasma owns the ordering and return addresses.

## Private windows

**Measured on 2026-12-27.** The initial native checks passed. Reviewing the first screenshots caught an overlap between the tip and the inline counter on the wide window. The gallery now uses the shared adaptive container to put the actions side by side when they fit. The [additional regression test](../examples/gallery/stack_tests.blood) checks 480, 767, 768 and 820 logical points in both densities. All 139 tests passed on the corrected tree with Blood check and zero findings across four lint targets.

The [private XTest and AT-SPI run](../scripts/native/theme/stack.py) passed again at 96 dpi and 1×. The [32 screenshots](screenshots/README.md#overlay-and-dialog-stack) include the old and new pages, tips, group details and new confirmation and return states. The gallery ran at 820 × 486 and 480 × 470, dark Regular and light Compact. All after images were recaptured after the layout fix. No test used the owner's display or application data.

The test verified that the keyboard can reach See groups from Dismiss tip, that the tip disappears from the reading order, that the dialog exposes only its own actions and that Cancel receives initial focus. Shift+Tab wrapped from Close to Pin. An outside click over the workspace restored Pin group. Cancelling by keyboard left the pin unchanged. Applying the change focused Unpin group. Unpin reversed the change. Escape restored Navigation, then See groups, then Show tip. Opening the dialog directly from the background replaced the tip, so the final return went to Open shortcuts.

## Reader verification

**Measured in private Orca, Speech Dispatcher and AT-SPI runs.** The first confirmation used “Pin this group?” and showed the group name in separate text. Orca announced the question and Cancel but omitted the group. Using “Pin Navigation?” and “Pin Workspace?” in the title made the target audible. A stricter direct AT-SPI name check then failed even though the spoken words were correct.

**Measured in the matching Blood source.** The focus panel calls `describe_dialog()` and `describe(0u8,title)`. Blood stores this text as a semantic value. For an unnamed panel, the [Linux tree](../linux/atspi/tree.h) mapped that to a description and left the accessible name empty. The [optional bridge](../linux/atspi/bridge.blood) now promotes this value in its packed copy when it byte-matches the panel's title heading and the label is empty. An existing name, another role, an unrelated value or a missing heading does not qualify. It reuses the bytes without changing the SDK or Blood scene. Dialog layout, the full title and description API and alert semantics remain separate roadmap items.

The [speech test](../scripts/native/theme/stack.py) reads the commands sent to the eSpeak NG output module in an isolated session with a private file sink. The updated run announced “Pin Navigation?”, “dialog”, the summary explanation, “Cancel” and “button” in that order. Each of the 11 keyboard steps produced the expected focused name once. Escape restored Pin group, Navigation, See groups and Show tip. This measures software speech output only. The [independent reader suite](../scripts/native/atspi/check) also passed with Orca, including the ATK tree checks, validation and announcement tests.

The final gallery checks also verified that the named Pin and Unpin dialogs have no duplicate AT-SPI description. The separate Confirmation page exposed “Start a test session?” as its accessible name through the direct title path. One combined run was interrupted during the light resize and could no longer find Show tip. A fresh private light session completed both widths and the confirmation check with the same binary. The recorded measurements use the completed dark and light sessions. All after images postdate that binary.

## Native costs

**Measured in the accessible release.** The baseline is the immediately preceding local Dismissable Layer release. The [native samples](stack-native.csv) use one three-second idle interval per state, revision and theme on private Xvfb at 820 × 486. Each sampled interval had one poll return, zero presentations, zero failed presentations and zero successful nonempty allocation requests counted by the [glibc probe](../scripts/native/idle/count.c). This probe observes process-wide malloc, calloc and realloc calls. It cannot isolate the bridge or the GPU.

| Measurement with the parent open | Dark Regular before → after | Light Compact before → after |
| --- | --- | --- |
| Idle CPU, % of one core | 0.01711 → 0.01959 | 0.01761 → 0.01631 |
| Resident memory, KiB | 237,888 → 238,052 | 237,808 → 238,188 |
| Process CPU, ms per key | 12.038 → 12.403 | 11.960 → 12.082 |
| CPU inside presentation, ms per key | 8.084 → 8.266 | 8.030 → 8.055 |
| Native allocation requests over 15 keys | 105,707 → 106,764 | 105,803 → 106,860 |
| Bytes requested over 15 keys | 2,401,520 → 2,422,579 | 2,403,217 → 2,424,324 |

The matched sequence repeated Tab, Enter, Escape, Escape and Enter three times. It produced one presentation per key with no failures. The native request counts changed by +1,057 in dark and +1,057 in light. **Inferred.** The new group action adds another accessible control on each visit to the detail page. A single sample cannot assign all the added cost to that button or establish a stable CPU change. These are process timings and include software outside Plasma.

**Measured on the new confirmation.** Idle CPU was 0.00549% of one core in dark Regular and 0.00585% in light Compact. Three Tab and Shift+Tab pairs produced six presentations without failures in each theme. The native probe recorded 1,110 requests for 137,020 bytes in dark and 1,110 for 137,020 bytes in light. The previous gallery had no equivalent path.

## Release probes

**Measured.** The plain release grew from 1,710,544 to 1,726,928 bytes. The accessible release grew from 1,743,376 to 1,751,568 bytes. [Ten paired accessible launches](stack-startup.csv) after a discarded warm-up pair alternated which build ran first. Median time from process launch to the first observed successful presentation changed from 517.982 to 520.804 ms. This includes startup and the private host. It does not measure display latency.

**Measured in the headless release.** Each path used the gallery scene at 820 × 486, 20 warm-up cycles and five batches of 1,000 cycles in each theme. Every [measured cycle](stack-cycles.csv) recorded zero Blood heap requests and zero bytes. The stack path sends 12 keys per cycle, opens the tip, goes through three modal levels, alternates pinning and unpinning, verifies focus on return and ends without a pending frame. These medians cover all input, scene, layout and focus work in that cycle. They exclude AT-SPI, rasterization and presentation.

| Path | Dark Regular, µs per cycle | Light Compact, µs per cycle |
| --- | ---: | ---: |
| [Full stack](../scripts/native/stack.blood) | 500.011 | 521.801 |
| [Outside dismiss](../scripts/native/layer.blood) | 98.771 | 102.068 |
| [Open and dismiss the tip](../scripts/native/portal.blood) | 101.163 | 99.562 |

**Measured on the existing keyboard paths.** [Alternating paired releases](stack-headless.csv) ran the same inputs on both builds. All 60,000 cycles recorded zero Blood heap requests. Values are medians over five batches of 1,000 cycles per path and revision. The modal path now draws the new pin action during its detail visit. The median modal cycle took 16.584 µs more, a 6.6% increase. The new control changes how much UI gets built and traversed. These paired measurements cannot isolate stack bookkeeping from that additional work.

| Keyboard path | Before, µs per cycle | After, µs per cycle |
| --- | ---: | ---: |
| Modal | 250.905 | 267.489 |
| Inline | 196.562 | 194.595 |
| Cancel | 231.863 | 229.717 |
| Disable | 186.541 | 183.335 |
| Delete | 108.493 | 106.997 |
| Remove | 251.044 | 254.301 |

## Compatibility

**Measured.** The offline Git dependency check resolved the frozen Plasma 0.2.0 package at `4e9fd11a471af02175bb52bb55af2bf39d815fab`. The matching gallery built, showed six active presentations and none in the idle and stopped samples under private Xvfb. That committed version predates the stack.

**Measured separately.** The [isolated overlay harness](../scripts/test-overlay) staged the current local Plasma source with the consumer's locked Blood 0.0.24 dependencies. All 67 tests, the native build and the private offline demo passed. No consumer pin, working tree or verified executable changed. No LinX build, audio session, physical display or real device test was part of this run.

## Repeating the checks

Use the [local prerequisites](../README.md#verify) and a private X11 test environment. Keep the shared lock acquisition outside scripts. At the baseline revision, build and preserve `plain`, `accessible`, `focus` and `management` in a separate directory. Pass that directory as `before` at the candidate revision. The gallery comparisons are between local builds on the same machine.

```bash
source scripts/blood-env
lock="$HOME/.cache/blood-heavy.lock"
flock --close "$lock" blood check
for path in plasma examples/gallery examples/accessible linux/atspi; do
    flock --close "$lock" blood lint "$path"
done
flock --close "$lock" ./run.sh --test
for mode in plain accessible stack portal layer focus management; do
    flock --close "$lock" scripts/native/build "$mode"
done
flock --close "$lock" scripts/native/theme/check --stack "$before/accessible"
flock --close "$lock" scripts/native/theme/check --stack
flock --close "$lock" scripts/native/theme/check --stack-speech
PLASMA_ORCA=1 flock --close "$lock" scripts/native/atspi/check
flock --close "$lock" scripts/native/theme/check --layer-startup "$before/accessible"
flock --close "$lock" scripts/native/compare-root "$before"
for probe in stack portal layer; do
    flock --close "$lock" "build/native/$probe"
done
flock --close "$lock" ./scripts/test-package HEAD --native
flock --close "$lock" ./scripts/test-overlay
./scripts/check-parity
```
