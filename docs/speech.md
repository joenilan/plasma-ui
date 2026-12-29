# Speech

The application owns the microphone, recognizer, output queue and permission
dialog. Plasma supplies controls, a session token and a single-edit handoff to
a Blood text field. The gallery's Speech page uses a scripted, offline
provider. It neither captures nor plays audio.

## Input

Keep `plasma.Speech.new()` alive for as long as its provider can call back.
Call `ask(now_ns)` only for an explicit user action. Pass the returned token
to the provider and back to each operation. A second start while busy fails.
Use `permission(id, .Allow)`, `.Deny` or `.Unavailable`. Denial leaves a
retry action. `partial(id,text,level)` replaces the preview without editing
the prompt. Levels are clamped. Pause suppresses partial results. A second
pause resumes. `finish(id)` stops accepting partials while a final is pending.

`commit(id,text,mut field)` replaces the current selection with a single
undoable edit. It ignores duplicate, stale and paused results. A read-only
field or active preedit fails the session without changing the field.
Each partial and final is limited to 4,096 UTF-8 bytes. This is a
single-line field, with the same newline behavior as paste.

## Output and cleanup

`read(now_ns,count)` starts an application-owned queue of 1–1,024 sentences.
Highlight `current_sentence()` in the immutable source text. Acknowledge
each completed index with `spoken(id,index)`. Late and out-of-order replies
cannot skip ahead. Cancel output before starting input.

Use the same monotonic nanosecond clock throughout. Join `wakeup()` into
the host wait and call `expire(now_ns)` before accepting provider replies.
The two-minute limit includes permission, pauses and finalization.
`cancel()` and expiration return the token to stop at the provider.
On provider failure call `fail(id)`. Stop any remaining resource on every
terminal transition. Cancel on Escape, hide, page change or unmount. The
gallery also cancels on blur. Never discard the controller and reuse a
session number while an old callback can still arrive.

## Interaction

`controls` renders a named primary action, the current state, a passive
level meter and the applicable secondary actions. Enter and Space activate
buttons. The gallery moves focus to permission, back to the main control on
denial or cancellation and into the edited prompt on Finish. Announce state
changes through the application's root. No level sample is a live region.
The sample steps through output sentences by button so it works without a
speech service, timer-driven animation or a network.
