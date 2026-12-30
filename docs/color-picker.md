# Color picker

The working tree also supports a [color wheel and named swatches](components/appearance.md#wheel-and-swatches) on the same model.

Place the inline picker in a panel or popover that can spare its `width`, 352 points by default and never less than 280. The host owns the color and draft fields. Forward accepted events to `handle`, read `value()` for the latest valid RGBA color and call `set` to replace it. Pass eight distinct RGB swatches and the opaque background under the chosen color. Call `against` when that background changes.

The [gallery example](../examples/gallery/color_picker.blood) uses this message flow, exercised in the [headless tests](../examples/gallery/color_picker_tests.blood).

```blood
namespace demo

pub enum ColorDemoEvent { Pick(plasma.ColorEvent) }

pub struct ColorDemo {
    picker: plasma.ColorPicker = plasma.ColorPicker.new(plasma.Rgba.rgb(0x00e5ff,192u8),0x121212,
        [0x00e5ff,0xa99cf4,0xff93a7,0xebb873,0x91d7ba,0xffffff,0x808080,0x000000])
}

pub fn color_demo_handle(mut s: ColorDemo, move event: ColorDemoEvent) {
    match move event { .Pick(change) => s.picker.handle(move change) }
}

@inline
pub fn color_demo_view<Msg>(s: ColorDemo, mut v: ui.View<Msg>, p: plasma.Palette, send: |move ColorDemoEvent| -> Msg) {
    s.picker.render(mut v,"picker",p,{ move event => send(.Pick(move event)) })
}
```

## Input and accessibility

- Drag in the plane or use Left and Right for saturation and Up and Down for value. Each arrow moves one percentage point. The plane reports both values and remembers hue at gray or black.
- Hue and alpha use [slider](../plasma/slider.blood) keys including Home, End and Page Up/Down. Set `show_alpha = false` to hide the slider. Alpha remains editable in the fields.
- Enter `#RGB`, `#RRGGBB`, `#RRGGBBAA` or decimal channels from 0 to 255. Valid edits apply immediately, including a complete shorthand prefix. Hex without alpha means opaque. Invalid text marks the field and leaves the last accepted color intact. Another valid edit resets the other drafts.
- Tab visits the swatch row once. Left and Right wrap, Home and End jump to the extremes, and activation advances. Swatches retain alpha. A bar marks the selected RGB sample. The row reports its position and hex value or a custom color. Horizontal controls mirror in RTL.
- Set `disabled` to prevent input. The preview pairs a checkerboard with text giving the color and WCAG contrast after blending in sRGB. Use `Rgba.contrast` for unrounded comparisons.

## Headless checks

**Measured on 2026-12-28** with Blood 0.0.25 on Linux. All 407 gallery tests passed, including nine picker tests. With the default dark palette in a 440 × 400 fake shell using outline text, the Blood heap allocation counter stayed at its baseline across 100 forced redraws after 20 warm-ups. This excludes edits.

## Limits

Blood exposes the plane and swatch row as named buttons with values. The gradient is sampled. The example uses a fixed contrast reference. See the [shared window, speech and cost checks](example-checks.md). Windows was not checked.
