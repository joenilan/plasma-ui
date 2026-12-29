# Desktop and speech checks

**Measured on 2026-12-29.** Linux, Blood 0.0.26, local working tree.
The [temporary host](../linux/desktop/host/README.md) is part of this
configuration. Its capabilities do not follow from importing the pure
Plasma library alone. The tests ran sequentially under the shared build
lock. All interactive windows used private Xvfb or virtual KWin and
isolated data.

**Measured** in the combined check run and targeted retests. Blood check
and both lints passed with an existing argument-order advisory on
`button_face`. All 667 gallery tests passed, up from 648. All three
desktop host tests and five bridge tests passed. Input Overlay passed
67 tests and the private offline demo on Blood 0.0.25. The shared library
recognizes the 0.0.26 hide event by its ABI number because 0.0.25 has no
symbol for it. The consumer pin and source remain unchanged.

## Evidence

| Capability | Exercise | Boundary |
| --- | --- | --- |
| [Platform](platform.md) | [Tests](../examples/gallery/platform_tests.blood) check capability failures, menu IDs, nested disabled commands, scale, display changes and close policy. [Notifications](../linux/desktop/notification_tests.blood) use the in-memory host. X11 changed zoom from 100% to 125% and back, unmapped, remapped and refused one close. | Blood exports menu data without an OS application-menu installer. Use the in-window Menubar. The Linux notification stub and global shortcuts report unavailable. |
| [Title Bar](components/title-bar.md) | [Native fixture](../scripts/native/window/check) exercises a bare X server and both Xwayland and Wayland under KWin. It checks decoration changes, movement and the synthetic release, maximize, restore and minimize. | Verify the system-menu request where advertised. The fixture does not assert what appears inside the system menu. The gallery retains simulated controls. |
| [External files](components/item-transfer.md#external-files) | [Native senders](../scripts/native/drop/check) exercise XDND v3–5, incremental transfer, malformed and interrupted offers and Wayland delivery. [Gallery tests](../examples/gallery/file_drop_tests.blood) check routing and validation. | The offline Browse action supplies sample paths. No file contents are opened. The Linux SDK file chooser is unavailable. |
| [Context Menu](semantics.md#context-menu-input-on-linux) | [Input checks](../scripts/native/input/check) exercise Menu, Escape and focus return, a mouse hold and virtual Wayland touch. A secondary press arrived at 500.6 ms in one hold. Lift and item selection worked. Motion, cancellation and second contact disarmed the hold. | XTEST supplied keyboard and pointer input. No physical touchscreen or XInput touch device was tested. |
| [Slider](slider.md#numeric-requests) | [Independent client](../scripts/native/atspi/values.py) wrote single and two-thumb sliders, a splitter and a spin button over AT-SPI. Voice rounded −17.4 to −17 and clamped −100 to −60. Disabled Monitor stayed at −36. Loop start stopped at 70 for an end of 75. [Platform checks](../scripts/native/atspi/platform_checks.py) covered fractional RTL and stale writes. | Applications must consume numeric requests and decide whether to apply them. A read-only client remains usable. |
| [Speech](speech.md) | [Tests](../examples/gallery/speech_tests.blood) and the offline gallery exercise permission denial, retry, pause, cancellation, stale results, editing, expiration and sentence order. | The application supplies permission dialogs, audio and provider callbacks. No microphone, network recognizer or speech synthesizer is needed for this demo. |

The first Wayland run expected a fixed 400 × 220 frame. After decoration
changes KWin reported a 400 × 266 frame and a 400 × 266 client on retest.
Xwayland reported 400 × 220 for both. The fixture checks that the client
fills the frame and that Restore returns to this observed size after
maximizing to 960 × 720. Both backends passed in one private run.

The dark Menus regression check passed at both widths and densities.
The [narrow gallery](screenshots/menus/dark-narrow-regular-ready.png)
fits the context-menu hint on one line.

The [private window driver](../scripts/native/theme/more.py) uses
Platform, Speech and File Drop. Orca read the zoom and hide buttons,
Dictate, Allow, Cancel and the two named Browse buttons. This checks
reader output independently of the gallery's scripted speech provider.

**Measured** with [36 captures](screenshots/README.md#desktop-and-speech).
Each page ran in dark, light and high contrast at both widths and both
densities. Each of the nine wide Regular idle samples ran for three
seconds with zero presentations or failures. Native allocation counters
on Speech recorded 91 calls (5,120 bytes) each in dark and light and
300 calls (21,808 bytes) in high contrast. The cause was not isolated.
Platform and File Drop recorded zero calls. During six additional
0.8-second hidden intervals, Platform presented no frames and each wait
returned at most once.

## Release cost

**Measured** with the saved pre-change gallery and the combined release
on the same Linux machine. The cost samples preceded a shorter menu hint
and a source-compatible spelling of the same hide event. One [headless run](../scripts/native/more.blood)
per binary, 820 × 486, fake shell and outline text, 60 warm-ups then
1,200 forced updates per page. Times are means in µs per update. Each
listed sample recorded zero Blood heap allocations during its timed loop.

| Page | Before | After |
| --- | ---: | ---: |
| Range Slider | 39.180 | 40.997 |
| Title Bar | 61.636 | 60.110 |
| Drag & Drop | 49.434 | 49.471 |
| Platform | — | 51.012 |
| Speech | — | 43.159 |
| File Drop | — | 41.322 |

**Measured** in one private Xvfb home-page idle sample of three seconds
per plain release. The executable grew from 3,615,264 to 3,676,704 bytes.
Resident memory went from 236,324 to 236,220 KiB. Process CPU went from
0.00623% to 0.00621% of one core. Both recorded two poll timeouts,
zero presentations and zero failures. **Inferred** from the small sample,
these figures cannot establish a CPU or memory trend. The headless
loop excludes native protocol processing, GPU and assistive technology.

## Repeat locally

Run each command separately under the lock described in the [project
instructions](../AGENTS.md). Build the native fixtures before driving them.

```sh
source scripts/blood-env
blood check
blood lint plasma
blood lint examples/gallery
./run.sh --test
scripts/native/build accessible
scripts/native/build plain
scripts/native/build windows
scripts/native/atspi/check
scripts/native/atspi/platform
scripts/native/drop/check
scripts/native/input/check
scripts/native/theme/check --menus-dark
scripts/native/window/check
for mode in dark light contrast speech; do
    scripts/native/theme/check "--more-$mode" Platform Speech 'File Drop'
done
scripts/native/build more
build/native/more
scripts/native/idle/run --gallery build/native/plain --home-only --seconds 3
scripts/test-overlay
```

These results exclude macOS, Windows, physical desktop input, actual
microphone and speech services, and resolution from a new Git revision.
The subsequent [shared Linux layout](text.md#shared-linux-layout) addresses the mixed-direction field defect and has a separate performance baseline.
