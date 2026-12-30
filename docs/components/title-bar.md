# Title Bar

`TitleBar` draws a window title, window buttons and a drag area. Open **Slider & Toggle → More → Title Bar**, or read the [demo](../../examples/gallery/title_bar.blood).

The gallery uses a simulated window so its Close button stays inside the example. The [native fixture](../../scripts/native/window/main.blood) uses a real surface. Keep the system title bar when the host cannot supply window controls.

## Linux host

Provide `plasma.desktop.WindowHost` in the application. Read `window_state(window)` on the UI thread and copy its capability flags, active, maximized and fullscreen state into the bar. If decorations are supported, request `set_decorated(window,false)`. Keep `native: true` until the reported state says undecorated. The X11 flag reflects the Motif hint. A window manager can ignore it.

Dispatch Move to `begin_move` while the original button is still down. The host injects a release when the compositor takes over the pointer. Map the other requests to `minimize`, `maximize`, `restore` and `system_menu`. Wayland requires a current input serial for move and menu. Each call returns Queued, Unavailable or Failed. Confirm changes from the next state snapshot. The application decides whether to close.

The [staging scripts](../../linux/desktop/host/README.md) install the host entry points only in a temporary Linux SDK. A stock host and a bare X server report unavailable capabilities.

## In a view

```blood
namespace demo

pub enum Msg { Bar(plasma.TitleEvent) }

pub fn bar() -> plasma.TitleBar {
    plasma.TitleBar { caps: plasma.TitleBarCaps { native: false, close: true } }
}

pub fn draw(mut v: ui.View<Msg>, b: plasma.TitleBar, width: f32, p: plasma.Palette) {
    b.render(mut v, "bar", "Recording studio", width, p, |e| .Bar(e), 0.0, 0.0,
        { mut _, move _ => () }, { mut _, move _ => () })
}

pub fn update(mut b: plasma.TitleBar, e: plasma.TitleEvent) -> bool {
    b.handle(e) is .Some(.Close)
}
```

## API and states

`TitleBarCaps` lists what your window can really do. A button appears only when its capability is on. Buttons use the shared [icons](../icon.md) and the palette's focus edge. With `native: true`, the default, nothing is drawn and the system keeps its own bar.

| Request | Sent when |
| --- | --- |
| `Move(point)` | The title is dragged. Sent once per drag, with the original press. |
| `Maximize`, `Restore` | The button is pressed or the title is double-clicked. |
| `Minimize`, `Close` | The button is pressed. |
| `SystemMenu(point)` | The title is right-clicked. |

Set `active`, `maximized` and `fullscreen` from your window. `leading_controls` puts the buttons first. The two numbers before the closures are the widths of your own leading and trailing content. On a narrow window the trailing content goes first.

Send `Cancel` before hiding the bar. A long title is cut short on screen. Its accessible name stays complete.

[Tests](../../examples/gallery/title_bar_tests.blood) · [Window, speech and cost checks](../desktop-checks.md)
