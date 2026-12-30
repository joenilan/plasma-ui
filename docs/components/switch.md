# Switch

Use a switch when the setting takes effect immediately. Pair the track and thumb with a stable label and, when needed, a short explanation.

## In a view

```blood
namespace demo

pub enum Msg { Flip }

pub fn draw(mut v: ui.View<Msg>, auto: bool, locked: bool, p: plasma.Palette) {
    let spec = plasma.SwitchSpec { checked: auto, disabled: locked }
    plasma.switch_row(mut v, "save", "Auto save",
        "Save after every edit", spec, p, .Flip)
}
```

## API and states

`switch_row` takes a key, label, detail, `SwitchSpec`, palette and message. `checked` and `disabled` default to false. `height` defaults to `0.0`, which follows density. A positive height respects the [minimum for the row](../../plasma/density.blood). `position` is an optional `f32` and defaults to `.None`. `setting_row` takes a detail and optional availability. For an inline switch with sizes and label placement, use the [standalone switch](../switch.md). Update the Boolean on `.Flip` and draw again. `setting` omits the detail and uses an enabled switch. A disabled switch is an outlined rail with a gray knob and no fill, in every theme. The knob still shows whether it is on.

`SwitchSpec.position` controls only the knob position. The value is clamped to `0.0` through `1.0` and moves the knob across its 12-point travel. A nonfinite value falls back to the checked endpoint. Omitting the position moves the knob straight to the checked endpoint. `checked` always controls the accessible value, colors and interaction.

## Motion

`plasma.Transition` supplies the position. `Transition.rest(open)` starts at `0.0` or `1.0`. `advance(open, timing, pref, now_ns)` takes the logical state, a `Timing` of `.Control` or `.Panel`, a `ui.MotionPref` and monotonic nanoseconds. `.Control` travels in 125 ms and `.Panel` in 250 ms. `advance` returns true when the displayed position changed, polled at most once every 16,666,667 nanoseconds. Reduced and instant preferences settle at the endpoint immediately. `value()` returns the eased position. `wakeup()` returns `.Idle` or `.At` with the next deadline. `cancel(open)` ends the transition at the supplied state. The application owns the clock and feeds `position: .Some(knob.value())` to `SwitchSpec`.

```blood
namespace demo

pub enum Msg { Flip }

pub struct AutoSave {
    checked: bool = false
    knob: plasma.Transition = plasma.Transition.rest(false)
}

pub fn advance(mut state: AutoSave, now_ns: u64, pref: ui.MotionPref) {
    let _ = state.knob.advance(state.checked, .Control, pref, now_ns)
}

pub fn draw(mut v: ui.View<Msg>, state: AutoSave, p: plasma.Palette) {
    let spec = plasma.SwitchSpec {
        checked: state.checked,
        position: .Some(state.knob.value())
    }
    plasma.switch_row(mut v, "save", "Auto save",
        "Save after every edit", spec, p, .Flip)
}
```

## Keyboard

| Key | Result |
| --- | --- |
| Tab / Shift+Tab | Reach or leave an enabled row. |
| Enter / Space | Send Flip once on activation. |

## Accessibility

The row button owns the switch description and checked state. The track is decoration. Avoid adding a second focus stop for the thumb.

**Use** “Auto save” in both states. **Avoid** changing the name to “Turn off auto save”.

[Switch source](../../plasma/controls.blood) · [Semantics](../semantics.md)
