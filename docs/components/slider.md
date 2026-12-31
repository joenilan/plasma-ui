# Slider

Use a slider to adjust one bounded value. Keep the rail, thumb and formatted value in sync as the person moves through the range.

## In a view

```blood
namespace demo

pub enum Msg { Gain(f32) }

pub fn draw(mut v: ui.View<Msg>, gain: f32, p: plasma.Palette) {
    let spec = plasma.SliderSpec { min: -60.0, max: 0.0, step: 1.0, vertical: true }
    plasma.slider(mut v, "gain", "Voice", gain, "$gain dB",
        spec, p, { value => .Gain(value) })
}
```

## API and states

`slider` accepts a key, name, value, formatted text, `SliderSpec`, palette and change mapper. The default range is `0.0` to `1.0`. Step `0.0` gives continuous pointer input and one-percent key steps. Length defaults to 160 logical points. `vertical` and `disabled` default to false. Drag the thumb or click the rail. Wheel movement changes one step, with horizontal scrolling mirrored in right-to-left layouts. Inside a scroll area or list the wheel scrolls the page instead. `wheel` takes `.Auto` (default), `.Value` or `.Scroll`. `normal` marks a usual value, such as 0 dB, and a double press returns to it. An invalid range disables the slider. `slider_travel` measures the distance between thumb stops.

`SliderSpec.style` takes a `SliderStyle`. `round` defaults to false and selects the round thumb. `rail`, `fill`, `thumb` and `detail` are optional `u32` colors and default to `.None`. `.None` uses `p.track` for the rail, `p.accent` for the fill, `p.text` for the thumb and `p.surface` for the detail. `detail` draws the grip stripe on the rectangular thumb or the rim of the round thumb. Disabled sliders keep `round` and use the disabled palette colors instead of the style colors. The style does not change input or travel.

## Styles

```blood
namespace demo

pub enum Msg { Balance(f32) }

pub fn draw(mut v: ui.View<Msg>, balance: f32, width: f32, p: plasma.Palette) {
    let n = balance.to_i32()
    let display = if n == 0 { "Center" } else if n < 0 { "L ${-n}" } else { "R ${n}" }
    let style = plasma.SliderStyle {
        round: true, fill: .Some(p.text), detail: .Some(p.background)
    }
    plasma.slider(mut v, "balance", "Balance", balance, display,
        plasma.SliderSpec {
            length: width - 142.0, min: -50.0, max: 50.0, step: 1.0, style
        }, p, { value => .Balance(value) })
}
```

## Keyboard

| Key | Result |
| --- | --- |
| Up / Down | Increase / decrease one step. |
| Right / Left | Increase / decrease. Horizontal sliders reverse these keys in right-to-left layouts. |
| Page Up / Page Down | Move ten steps. |
| Home / End | Jump to a bound. |
| Enter / Space | Propose one increment. |
| Backspace | Return to `normal`, if set. |

## Accessibility

The SDK marks the range, but the [desktop tree](../slider.md#desktop-accessibility) reports a button with formatted text. There is no second thumb. Focus it with `slider_id(root)`. A disabled slider rejects changes and leaves the tab order.

**Use** a unit in the formatted value. **Avoid** rounding the stored value just to shorten its label.

[Slider source](../../plasma/slider.blood) · [Gallery checks](../slider.md)
