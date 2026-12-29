# Controlled in-window drag and drop

[Public API](api.md#in-window-drag-and-drop) · [Board](../examples/drag/board.blood) · [Tests](../examples/drag/board_tests.blood) · [LinX handoff](PROGRESS.md#linx-handoff)

Sound Map is the first LinX use case for [collection interactions](PARITY.md#52-collection-interactions), ahead of the application picker. This working-tree trial uses Plasma 0.2.0 on Blood 0.0.24. A separate native example keeps its test data, window and performance measurements independent of the main gallery.

## Try the board

Using the [local prerequisites](../README.md#verify), run these commands from the Plasma checkout. The first builds the example and runs the release tests. The second runs the private Xvfb checks and closes the test window.

```sh
flock "$HOME/.cache/blood-heavy.lock" ./scripts/native/build drag
flock "$HOME/.cache/blood-heavy.lock" ./scripts/native/idle/run \
  --gallery build/native/drag --drag docs/screenshots/drag --seconds 3
```

For a manual trial, launch `build/native/drag`. Select a source, add another with Control or Shift, and drag either selected source onto the circle or rectangle. Cyan shows a valid target. A successful release turns it green and increments Drops. Try Escape and dragging outside the window. Draw a box in either direction to select by center. A short empty click increments Dismissals so the scene stays open for testing. Middle-click changes a source dot and the wheel updates a separate counter.

| Private Xvfb | Dark | Light |
|---|---|---|
| Box selection | [![Dark box](screenshots/drag/dark-box.png)](screenshots/drag/dark-box.png) | [![Light box](screenshots/drag/light-box.png)](screenshots/drag/light-box.png) |
| Group over a valid destination | [![Dark group](screenshots/drag/dark-group.png)](screenshots/drag/dark-group.png) | [![Light group](screenshots/drag/light-group.png)](screenshots/drag/light-group.png) |

## Consumer contract

Use a single stable capture owner around the interaction plane. Hit-test sources before the background. One press starts one gesture, so a source press never also starts background selection. Blood's `View.on_input` supplies window-relative geometry through `rect` plus local coordinates. `plasma.drag_input` combines them into a logical window point. The board subtracts its own origin once for canvas-local drawing and hit tests. When multiple views share a plane, transform every point with the same plane origin.

The Rust Sound Map in `beacn-link-linux/app-gpui/src/sound_map.rs` (mouse handlers at lines 906–1002) supplied the behavior for selection and release. The board uses three stable, one-bit IDs to make the snapshot easy to inspect. Real applications can map arbitrary durable keys to unique integers, including zero. Keep the selected ID set and the grabbed snapshot separate. If a modified press deselects the pressed source, drag only that source. A plain press within the selection retains the group. A box includes source centers on its edges.

Pass current hit IDs into `DragSession.route` on every event. Recompute the destination from the release point after refreshing layout. Use the same revision for a reorder that preserves identities. Increment it for removal, replacement or any change that invalidates the group or target. Cancel immediately when the owner goes away or the list becomes invalid, clearing the app's snapshot as well. The revision check is a second guard against a late release. Check that all members and the target still exist before applying a drop. Never use the prior hover as authority.

LinX owns the orbital layout, icons, lanes, shortcuts, assignment policy, device discovery, Everything, remembered Studio routes, Not linked, volume steps, mute and Undo. The [LinX trial](#linx-sound-map-trial) uses synthetic apps and devices. Live audio and OS file transfer are outside this trial.

## Host limits

**Measured in Blood 0.0.24 source.** In `pkg/ui/window/core.blood`, the Linux primary modifier decodes into `mods.cmd`. Plain `Scene.input_with` supplies default metadata for pointer events. The private native test exercises actual X11 button and modifier delivery. The single raw input grip in `pkg/ui/step.blood` cancels the previous capture on another button down. Do not require simultaneous independent button captures. Handle `Cancel`, `Blur` and teardown. An unmounted node may no longer receive a callback. A pointer crossing the source boundary during capture is normal.

The scene exposes an image description, cancellation by Escape and keyboard-accessible Reset and theme buttons. It does not expose per-source accessible actions or a keyboard equivalent for moving a group. For the current gallery, see [keyboard drag and drop](api.md#keyboard-drag-and-drop), [typed transfers](components/item-transfer.md) and [external files](components/item-transfer.md#external-files). These examples cover the [collection interactions milestone](PARITY.md#52-collection-interactions).

## Evidence

**Measured locally on 2026-12-26.** All eight release tests passed. The [headless probe](../examples/drag/probe_tests.blood) alternated the pointer between the two targets while holding one source. After 20 warm-ups, 1,000 updates averaged 22.901 µs each on the final build. The first trial averaged 19.951 µs under the same protocol. Both recorded zero Blood heap calls and zero bytes. These are individual runs of the new scene. There is no equivalent pre-change board baseline. Each update includes Blood input routing, geometry, model changes, drawing, text and the scene step. The probe excludes OS delivery, native allocations and GPU presentation.

**Measured native checks.** The 1,280,464-byte release executable opened a 520 × 360 window on private Xvfb at 1×, 1280 × 1024 and 96 dpi. XTest exercised both themes, Control and Shift, wheel, middle-click, a second button interrupting a drag, Escape, focus loss, invalid release, capture outside the window and back, box and group selection, valid drop and background dismissal. An initial assertion sampled the center dot after middle-click changed its color. The final check samples the selection ring separately. The window closed after the run.

| One interval per state | Seconds | CPU, percent of one core | RSS in KiB | Successful or failed presents | Main poll timeouts |
|---|---:|---:|---:|---:|---:|
| Before input | 3.00021 | 0.00520 | 224,384 | 0 | 2 |
| After dark drop | 3.00020 | 0.01624 | 224,516 | 0 | 1 |
| After light drop | 3.00022 | 0.01218 | 224,216 | 0 | 1 |

The [private runner](../scripts/native/idle/check.py) reads process CPU time and Linux RSS. Its [interposer](../scripts/native/idle/count.c) counts surface presents and blocking main-thread polls. The two-second host wait remains active. These short idle samples do not establish frame latency, desktop performance, a Wayland result or LinX audio behavior.

**Measured compatibility.** Blood check and lint passed for the workspace and its controls and examples. The main gallery passed 72 tests. An isolated Input Overlay copy passed 67 tests and the private demo. A separate copy of the existing LinX console passed check, lint and all six tests using this digest. These compatibility runs do not exercise a LinX Sound Map port.

**Measured package identity.** The local trial digest is `230a848f588e79e5744f183339d02226dc5433356dc44c63e4ae125902199daf`, from `(cd plasma && sha256sum *.blood | sha256sum)`. This digest identifies the local working tree. The committed Git package at `4e9fd11a` predates the drag API.

## LinX Sound Map trial

**Measured on 2026-12-26.** The LinX release recorded the same Plasma digest as the board. Plasma independently checked the console files against the LinX build manifest, then ran check, lint and all 14 tests in an isolated copy of `beacn-link-linux/experiments/blood-console` on Blood 0.0.24. Check passed, lint found no issues and all tests passed. The earlier six-test console run above predates Sound Map.

Orbit and Minimal share one stable `View.on_input` plane. The model uses four synthetic applications and two devices. Reordering keeps the captured IDs and release resolves the current hit once. Losing either group member, replacing a device at the same position with the same name, disconnecting and reconnecting, or tearing down the plane cancels the gesture. Tests also cover grouping, wheel, mute, keyboard routing and Undo.

**Measured by LinX.** The private Xvfb run recorded zero presents during one three-second idle interval. Plasma compared the stored selection PNG byte for byte with the results after replacement, reconnection, Escape and focus loss. All four matched. The native run also exercised Control group drop, wheel, middle-click, Shift shortcuts and Ctrl+Z.

| LinX headless layout | Captured moves after 20 warm-ups | Mean time per move | Blood heap calls | Bytes |
|---|---:|---:|---:|---:|
| Orbit | 1,000 | 41.371 µs | 0 | 0 |
| Minimal | 1,000 | 48.251 µs | 0 | 0 |

The LinX benchmark alternated between two destinations in an 840 × 548 scene with fallback labels. These figures come from the consumer's recorded run of `bench.blood`. They exclude GPU presentation, native icon uploads and audio. Real device behavior remains unverified. The consumer implements its own shortcuts, so the framework still needs a reusable accessible alternative to dragging.
