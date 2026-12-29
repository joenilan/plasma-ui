# Tabs

Use tabs for peer views of the same document. This example requests a view change. The host draws the matching content below the strip.

## In a view

```blood
namespace demo

pub enum Msg { Page(u64) }

pub fn draw(mut v: ui.View<Msg>, page: u64, p: plasma.Palette) {
    plasma.tabs(mut v, "pages", ["Preview", "Details"], page, p,
        { index => .Page(index) })
}
```

## API and states

`tabs` takes a key, labels, selected index, palette and message mapper. An empty list draws nothing. An invalid index leaves all buttons unselected. The strip is horizontal and has no disabled-item option. The active button has a mark. Keep the selected index valid and call `tab_id(group, i)` to focus the requested button after accepting a change.

## Keyboard

| Key | Result |
| --- | --- |
| Left / Right | Request an adjacent page with wrapping and layout direction. |
| Home / End | Request the first or last page. |
| Enter / Space | Activate the focused button. |

## Accessibility

Each tab is a selectable button with its position. The optional Linux bridge turns the strip into a tab list with page tabs. Draw the content in `tab_panel` and pass the strip's ID to name the panel and link it to its tab. `tabs` makes every tab a Tab stop. Use [`tabs_with`](../api.md#tabs) for a single stop, a vertical strip or disabled tabs.

**Use** a stable page order. **Avoid** putting unrelated commands in the page list.

[Tabs source](../../plasma/controls.blood) · [Coverage](../PARITY.md)
