# Input methods

Open **Text field → Inputs** and type in Track name or Session notes with an input method such as Japanese or Korean. The unfinished text is underlined, and the candidate window opens below it. Enter commits. Escape cancels.

**On Linux this needs Wayland and a build that includes the [bindings](#linux-build).** Stock Blood 0.0.25 packages have no input-method support on Linux.

## Behavior by field

| Field | While composing | Commit |
| --- | --- | --- |
| Input, Field, Input Group, search | Drawn by Blood, with the candidate window at the caret. | One edit, and Undo removes it whole. |
| Textarea | Drawn by Plasma, across wrapped lines. `value()` leaves unfinished text out. | Replaces the selection. Textarea has no Undo yet. |
| Password, shown | As in Input. | Works. |
| Password, hidden | Input method off, because a preview would be readable. | Keys go in as typed. |
| Input OTP, Number Input | Input method off, so digits go in at once. | Full-width digits, signs and separators also work. |

Moving focus away from a Textarea drops the unfinished text and brings back what it replaced. While text is unfinished, editing keys belong to the input method. Tab still moves focus.

## Host loop

Blood draws no caret, selection or composed text in a multi-line editor, and leaves the input method off there. `settle` adds them. It has to run between the step and its encode:

```blood
let kind = scene.step_host_with_deferred(state,mut window,draw)
let text = window.host_text()
let changed = notes.settle(mut scene,notes_id,window.ui_scale(),palette,
    { font,bytes,at,len => text.line(font,bytes,at,len) })
if changed || !(kind is .Idle) { window.encode(scene,kind) }
```

With the ordinary `step_host_with` the frame is already encoded, so the marks would arrive too late. Forward `EV_PREEDIT` to `Textarea.input` along with key, text and commit events.

Call `plasma.direct_input(mut scene,id)` at the same point for each code, number or hidden password field. It turns the input method off while that field has focus. Hidden passwords also need [`guard`](password.md#wiring). The gallery does all of this in [`settle_inputs`](../examples/gallery/inputs.blood).

## Linux build

Blood ships its Wayland input-method code but not the generated protocol files it needs, so the compiler skips it. The [launcher](../scripts/blood-env) runs `wayland-scanner` on the [protocol](../linux/ime/text-input-unstable-v3.xml) and adds the result to its temporary copy of Blood. If `wayland-scanner` is missing, it prints a warning and builds without input methods. This step can go once Blood ships the files.

An application that builds from the stock packages needs the same step. Input Overlay does not have it, so its fields still take no input method.

## Compared with Blood and the reference

| | Blood 0.0.25 | GPUI Base 1.0.0 | Plasma |
| --- | --- | --- | --- |
| Single-line composition | Yes | Yes | Blood's |
| Multi-line composition | No | Yes | Yes |
| Undo after a commit | One edit | One edit | One edit, single-line only |
| Linux Wayland | Bindings missing | Yes | Yes, with the added bindings |
| Linux X11 | No | Yes, through XIM | No |

## Limits

- No input method on X11, or through XWayland.
- Stock Blood picks one fallback font for the whole window. The [staged Linux host](text.md#shared-linux-layout) selects fonts per run for complex single lines. Japanese text still needs a font with Japanese glyphs.
- Textarea still has no pointer selection, Up and Down or Undo.
- An on-screen keyboard that relies on the same protocol won't open for code, number or hidden password fields.
- Windows and Chinese input methods were not checked.

## Reproduce

Needs KWin, IBus with the Anthy and Hangul engines, and `wayland-scanner`. Run these under the shared Blood lock. Build with `scripts/native/build plain`, then run `scripts/native/ime/check` for the window checks and `scripts/native/ime/check --cost` for the frame counts. For the headless timings run `scripts/native/build ime` and execute `build/native/ime` three times.

## Private checks

**Measured on 2026-12-28.** The [49 private captures](screenshots/README.md#input-methods) come from a private KWin session with a real IBus. All 12 combinations of dark, light and high contrast, regular and compact density, and 820 × 486 and 480 × 470 passed. The [driver](../scripts/native/ime/check.py) reads the Wayland messages between the gallery and the compositor.

- Japanese in Track name and Session notes composed, converted and committed once, with the reported caret on the right line.
- Clicking another field dropped the unfinished text and kept the input method on for the new field.
- The hidden password turned it off, and typing sent it nothing.
- Korean ran in one dark regular window. A finished letter moved to the next syllable while typing.

**Measured by the tests.** They cover replacing and restoring a selection, a joining accent, focus changes, scrolling, long text without spaces, Undo in a single-line field and full-width digits.

## Cost

**Measured in one wide regular window per theme.** Three idle seconds with unfinished text on screen drew no frames and used no measurable CPU (10 ms resolution). Forty composing keys drew 82 frames, two for each key and two more, and used 40 to 90 ms of CPU. Protocol logging was on.

**Measured on Linux with Blood 0.0.25.** The [headless release probe](../scripts/native/ime.blood) uses an 820 × 486 fake shell with fixed text widths. After warm-up, each of three runs measured 1,200 updates per path. Times exclude the input method, native text measuring, presentation and GPU time.

| Path in Session notes | Median µs per update | Blood heap allocations per update |
| --- | ---: | ---: |
| Change unfinished text | 56.987 | 3 |
| Change unfinished text in 5,800 bytes of notes | 90.433 | 3 |
| Move the caret | 55.614 | 0 |
| Move the caret in 5,800 bytes of notes | 87.175 | 0 |
| Redraw with `settle` | 55.539 | 0 |
| Redraw without it | 54.940 | 0 |

The plain gallery executable grew from 2,386,384 bytes at `fb0b1c1` to 2,411,024 bytes, one build each.

## Compatibility

The working tree passed `blood check`, both lints and all 387 gallery tests on Linux. The [working-tree consumer check](../scripts/test-overlay) passed all 67 Input Overlay tests and the private offline demo. The [bridge checks](../scripts/native/atspi/check) and the dark window checks for [labeled inputs](inputs.md), [channel form](number.md), [sign-in code](otp.md), [password](password.md), [text selection](text-selection.md) and [history](history.md) also passed on X11. Windows was not run. The consumer snapshot stayed unchanged.
