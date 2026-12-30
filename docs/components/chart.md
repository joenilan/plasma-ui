# Chart

`Chart` draws lines, areas, grouped bars, pies, donuts and candlesticks. Point at a sample or use the arrow keys to read its values. Open **Slider & Toggle → More → Chart**, or read the [demo](../../examples/gallery/chart.blood).

## In a view

```blood
namespace demo

pub enum Msg { Inspect(plasma.ChartEvent) }

pub fn levels() -> plasma.Chart {
    let monday = plasma.ChartSample { label: "Mon" }
    monday.values[0] = .Some(plasma.ChartValue { close: 30.0 })
    monday.values[1] = .Some(plasma.ChartValue { close: 18.0 })
    let tuesday = plasma.ChartSample { label: "Tue" }
    tuesday.values[0] = .Some(plasma.ChartValue { close: 42.0 })
    plasma.Chart.prepare("Daily levels", .Line, "dB", ["Input", "Output"], [monday, tuesday])
}

pub fn draw(mut v: ui.View<Msg>, chart: plasma.Chart, active: u64, p: plasma.Palette) {
    chart.draw(mut v, "levels", 420.0, active, false, p, { e => .Inspect(e) })
}

pub fn update(chart: plasma.Chart, mut active: u64, e: plasma.ChartEvent) {
    if chart.pick(e) is .Some(i) { active = i }
}
```

## API and states

Call `prepare` when the data changes, not on every redraw. It takes the name, kind, unit, series names and samples. A chart holds up to three series and 20 samples. Anything larger gives an empty, disabled chart.

- Leave a value as `.None` when it is missing. It shows as a gap and reads as “missing”. Never pass zero for an unknown value.
- For `.Candle`, set `open`, `high`, `low` and `close`. A falling candle is split down the middle.
- Pie and donut charts draw one ring per series. A negative value counts as missing.

`readout(i)` returns the text for one sample. The application keeps the active index.

## Keyboard

| Key | Result |
| --- | --- |
| Tab | Focus the plot. A cyan edge marks it while the keyboard is in use. |
| Left / Right | Previous or next sample. Right-to-left layouts reverse them. |
| Up / Down | Previous or next sample. |
| Home / End | First or last sample. |

## Accessibility

The plot is an image whose description holds the active sample and its position, such as “Tue, Input 42 dB, Output 24 dB, 2 of 7”. Orca does not repeat a changed description, so [announce](../api.md#live-announcements) `readout(i)` when the sample changes. Series differ by marker shape and line style as well as color.

**Use** a table when people need every number at once. **Avoid** a pie for values that do not form a whole.

`activity` stays available for a short live strip of bars. See the [source](../../plasma/activity.blood).

[Tests](../../examples/gallery/chart_tests.blood) · [Window, speech and cost checks](../picker-checks.md) · [Source](../../plasma/chart.blood) · [Plot](plot.md)
