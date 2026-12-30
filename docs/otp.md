# Input OTP

Open **Text field → Inputs → Sign-in code**. Type 246810, or paste it with spaces or dashes. The sixth digit checks the code. A wrong code shows an error and selects every digit, so the next digit starts over. An accepted code disables the slots and moves focus to Start over. Hide digits switches the mask. Done closes the example, drops the digits and returns focus. The code is a fixed local sample. Nothing is sent.

## Contract

```blood
let spec = plasma.OtpSpec { length: 6,group: 3,masked: false,required: true }
let .Some(code) = move plasma.InputOtp.new(spec) else { return }
```

Keep the [control](../plasma/input_otp.blood) in application state. A length of 1 to 12 is valid. `group` sets off every nth slot with a wider gap, and zero turns that off. ASCII and full-width digits count. `code()` returns a copy of the digits, and `complete()` tells whether every slot is filled. `reset()` overwrites the digits and works while the control is disabled.

| Input | Effect |
| --- | --- |
| Digit | Fills or replaces the active slot, then moves on. After the last slot, more digits are ignored until a slot is chosen. |
| Paste | Drops whitespace and dashes. A full code replaces everything from any slot. A shorter run starts at the active slot and must fit. |
| Anything else | Rejected as a whole. The digits and active slot stay as they were. |
| Backspace | Removes the active digit, or the one before an open slot. Later digits close the gap. |
| Delete | Removes the active digit and stays. |
| Ctrl+Backspace, Ctrl+Delete | Clears the code. |
| Left, Right, Home, End | Moves between the first slot and the first open one. |
| Ctrl+A | Selects the code. The next digit or deletion replaces all of it. |
| Click | Chooses that slot, or the first open one if it is further left. |
| Enter, Tab, Escape | Stay with the application. |

Edits return `OtpResult`. `Completed` marks the step from a partial code to a full one, or a pasted full code. Correcting one slot of a full code returns `Edited`, so offer a Verify button as well. `Rejected` means the text was malformed or too long. Undo and Redo do nothing, so an earlier code cannot come back.

## Wiring

Render with a visible name and send changes to `change`. Call `route` in the window's event filter before normal dispatch, apply the action, then focus `input_editor_id(root)`. Without `route`, arrows and clicks move a hidden caret instead of the active slot. The [sign-in example](../examples/gallery/code.blood) and its [filter](../examples/gallery/inputs.blood) show the full path.

```blood
if code.route(scene,id,input) is .Some(action) { /* dispatch code.action(action), then focus id */ }
```

The application owns the server call, attempt limits, resend timer and expiry. Call `disable(true)` while a check is pending. On failure, call `validity(true,note_id)` with the ID of the visible message and `action(.All)` to select the code for another try.

## Masking and screen readers

The slots are one text field with one name. The drawn digits are hidden from the accessibility tree. With `masked` on, the slots show dots and the native field holds only asterisks. Copy and Cut do nothing, so neither the digits nor the asterisks reach the clipboard. The optional [AT-SPI bridge](../linux/atspi/tree.h) reports password text. Switching the mask keeps the same accessible object and focus, and hiding sends no text-removal signal that would repeat the digits. Hosts without the bridge see an ordinary text field with asterisks.

Showing the digits makes them readable by a screen reader and by Copy. `reset` overwrites the control's digits, but copies from `code()` and buffers inside Blood, the clipboard and the reader are not scrubbed.

## Limits

- The active slot has the palette's `focus` edge while the keyboard is in the field. Blood tells a view nothing about focus, so the slot carries a layer with the field's ID, which Blood colors for it.
- Input methods stay off here when the host calls [`direct_input`](ime.md#host-loop). Without it, text being composed is not drawn.
- Codes with letters are not supported.
- Slots read left to right in every layout direction.

## Reproduce

Run these separately under the shared Blood lock. Build with `scripts/native/build accessible`, then run `scripts/native/theme/check --otp`, `scripts/native/theme/check --otp-speech` and `scripts/native/atspi/check`. For the headless timings run `scripts/native/build otp` and execute `build/native/otp` three times.

## Private checks

**Measured on 2026-12-28.** The [60 private screenshots](screenshots/README.md#sign-in-code) cover the empty, partial, mismatched, masked and accepted states. All 12 combinations of dark, light and high contrast, regular and compact density, and 820 × 486 and 480 × 470 passed. The [driver](../scripts/native/theme/otp.py) uses real key, pointer and clipboard events. It checks replacement, both deletions, slot clicks, a malformed paste that keeps the digits, a full paste, error and recovery states, Undo, masked Copy and Cut, focus after acceptance and on Done, slot edges and the position of the focus ring.

**Measured with Orca in one dark regular window.** Verify with two digits spoke “Enter all six digits” and “invalid entry”. After Hide digits, focus spoke “Six-digit code”, “password text” and “required”. Typing another digit spoke no digits. These are synthesis commands. Physical playback was not monitored.

**Measured in one wide regular reader window per theme.** The probe compared three idle seconds with eight alternating Left and Right keys. Process CPU includes presentation. Native allocation counts include the host and its libraries.

| Theme | Idle frames | Idle wakes | Idle allocations | Active frames | CPU ms per move | Present ms per move | Active allocations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dark | 0 | 1 | 0 | 8 | 14.184 | 12.772 | 1,459 |
| Light | 0 | 1 | 0 | 8 | 10.744 | 9.590 | 1,457 |
| High contrast | 0 | 1 | 0 | 8 | 11.866 | 10.486 | 1,459 |

The machine was busy with other work, with a one-minute load average near 30. Treat the times as upper readings for this machine, not as a comparison between themes.

## Cost

**Measured on Linux with Blood 0.0.25.** The [headless release probe](../scripts/native/otp.blood) uses an 820 × 486 fake shell with outline text. After 60 warm-up updates per path, each of three runs measured 1,200 updates. Times cover message dispatch and the scene step. They exclude platform input, live announcements, speech, presentation and GPU time.

| Path | Median µs per update | Blood heap allocations in 3,600 updates |
| --- | ---: | ---: |
| Move the active slot | 53.797 | 0 |
| Switch the mask | 51.393 | 0 |
| Select the code | 49.058 | 0 |
| Replace a digit | 49.977 | 0 |

Replace alternates between moving to the first slot and typing over it. The plain gallery executable grew from 2,292,176 bytes at `e93fcb1` to 2,316,752 bytes, one build each. That includes the example. CPU and memory of the plain gallery were not compared.

## Compatibility

The working tree passed `blood check`, both lints and all 358 gallery tests on Linux. The [working-tree consumer check](../scripts/test-overlay) passed all 67 Input Overlay tests and the private offline demo. The [bridge checks](../scripts/native/atspi/check) and the [channel form](number.md) window checks also passed. Windows was not run. The consumer snapshot stayed unchanged.
