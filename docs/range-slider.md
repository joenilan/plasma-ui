# Range slider

Use `plasma.range_slider` to edit an interval. The application supplies both values and decides whether to accept each proposed pair. Give each thumb a distinct, nonblank name and its own formatted value. Reserve the full [slider](slider.md) length and keep it fixed during a drag.

## Playback loop

The [tested gallery example](../examples/gallery/range_slider.blood) uses this code in `RangeDemo.view`. Its pure `send` callback wraps `RangeEvent` in the application message type.

```blood
let lower = plasma.RangeThumb { label: "Loop start",value: s.start,formatted: "${s.start.to_i32()} s" }
let upper = plasma.RangeThumb { label: "Loop end",value: s.end,formatted: "${s.end.to_i32()} s" }
plasma.range_slider(mut v,"time-range",lower,upper,s.gap,s.spec,p,{ a,b => send(.Loop(a,b)) })
```

The demo starts at 25–75 seconds. Its `SliderSpec` covers 0–100 in one-second steps. `gap` keeps the endpoints at least five seconds apart. The gap boundary is a stop even between ticks. The callback runs during drawing and input probes, so update state only in the message handler.

## Input

- Tab visits lower then upper horizontally, upper then lower vertically. Shift+Tab reverses that order. Arrows and wheel move one step, Page Up and Page Down ten. Inside a scroll area or list the wheel scrolls instead, as for a [slider](components/slider.md). `SliderSpec.wheel` chooses. Home and End reach the focused thumb’s current limits. Activation advances one step. A thin `focus` edge surrounds the thumb being moved.
- Horizontal RTL reverses Left, Right and horizontal wheel. Up always increases. A zero step gives continuous pointer input and one-percent key steps.
- Press picks the nearest center and captures that thumb through release. The exact midpoint belongs to the right or bottom target. Coincident thumbs split there too. At either extreme the split moves one point toward the outer edge so pressing the shared center moves the thumb that can travel. The remaining outer margin still targets the stationary thumb.

## Accessibility and limits

Use `plasma.range_thumb_id(root,false)` for lower and `true` for upper. Each focus target has its own slider mark. Both report the full rail as their range, so a percent means the same on each thumb. Orca computes percent without subtracting the minimum, so a rail that starts above or below zero reads a misleading percent. The formatted value is still correct. Disabled targets remain readable. Invalid bounds, impossible or nonfinite gaps, and inconsistent endpoint values disable input. For inconsistent values the rail shows the full safe span. The supplied descriptions remain application-owned.

The [Linux bridge](slider.md#linux-slider-reader) reads the marks. The optional bridge now queues [numeric requests](slider.md#numeric-requests) separately from Blood's ID-only actions. Each thumb uses the current opposite value and minimum gap. The accessible gallery routes the proposal through the same change callback as ordinary input. Applications that do not drain the queue stay read-only.

**Measured** with the [headless tests](../examples/gallery/range_slider_tests.blood) on Blood 0.0.25. The default 320 × 240 fake shell with outline text recorded zero additional Blood heap allocations over 100 forced redraws after 20 warm-ups. See the [shared window, speech and cost checks](example-checks.md). LinX, Windows and process memory were not checked.
