# Date Picker

`DateRange` lets people type a date or choose one from a calendar that opens beside the button. It also handles a start and an end date. Open **Slider & Toggle → More → Date Picker**, or read the [demo](../examples/gallery/date_range.blood).

```blood
let rules = plasma.DateRules {
    minimum: plasma.CalendarDay { year: 2024,month: 1,day: 10 },
    maximum: plasma.CalendarDay { year: 2024,month: 3,day: 20 },
    disabled_weekdays: 64
}
let trip = plasma.DateRange.new(today,true,.EnUS,rules,.None,.None)
```

The second argument asks for two dates. In `disabled_weekdays`, bit zero is Monday and bit six is Sunday, so 64 blocks Sundays. A range may cross a blocked day but cannot start or end on one.

## Draw it

1. Make a `Popup` whose trigger is `date_range_trigger(id)`, where `id` is the control's ID.
2. Call `render` in the page. Pass `DatePreset` values for shortcuts such as “Last 7 days”. A preset outside the rules is disabled.
3. Call `panel` last in the window's outer stack.
4. Pass events to `handle`, with the same presets and the page's focus order.
5. After each scene step call `settle` and handle the event it returns. Pass host events to `host`. Call `unmount` before removing the control.

Read `start` and `end` with `date()`, and save only when `error()` is empty. The first pick of a range is tentative. Nothing is written until the second, and Escape keeps the earlier dates.

## Keyboard

| Key | Result |
| --- | --- |
| Up / Down in a date part | Change it by one. |
| Arrows in the calendar | Move by day or week, past blocked days. |
| Home / End | First or last allowed day of the week. |
| Page Up / Page Down | Previous or next month. |
| Enter / Space | Pick the day. |
| Escape | Close the calendar and return to its button. |

## Limits

Days have full names such as “February 29, 2024”. With the [Linux bridge](semantics.md#calendars) the month is a table with weekday headings. Other platforms get buttons, because Blood 0.0.26 has no calendar grid role. Every [regional profile](api.md#localization) is supported. In a narrow window the calendar can cover the fields above its button. `date_picker` stays available for one date with an inline calendar.

[Tests](../examples/gallery/date_range_tests.blood) · [Window, speech and cost checks](picker-checks.md) · [Source](../plasma/date_range.blood)
