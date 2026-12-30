# Desktop services

Use `plasma.desktop.Platform.read(window)` after opening a window. An absent host
reports every service unavailable. The snapshot is cheap to retain. Refresh
it when changing windows or displays. A positive capability bit means the
host implements a service. A particular hotkey or stacking request can
still be rejected.

## Git consumers

The core `plasma` dependency retains its pure Blood permissions. Window
operations live in the optional `plasma.desktop` package. Give that
dependency `allow_ffi: true` and use the same Git revision for both
packages. For a transitive `ui.desktop` dependency, add this grant to
the consuming workspace. It covers the SDK's native notification calls.

```blood
grants: [
    Grant { via: ["plasma.desktop", "ui.desktop"], source: .Blood, allow_ffi: true }
]
```

If the application already depends directly on `ui.desktop`, grant FFI
on that dependency instead. The [package check](../scripts/test-package)
builds a fresh Git consumer using the transitive form.

## Blood 0.0.26 inventory

Measured by source inspection at `5e39bf1d`. Paths below are relative to
`pkg/ui`. macOS and Windows are source only. This matrix describes the
stock host. Plasma's staged Linux additions are separate.

| Service | X11 | Wayland | macOS | Windows | Implementation |
| --- | --- | --- | --- | --- | --- |
| Application menu bar | In window | In window | In window | In window | `menu.blood` encodes commands. No public installer on `Window` in `window/shell.blood`. |
| Show and hide | Map and unmap | Map and detach | Native | Native | `blood_ui_set_visible` in `linux/shell_linux.c`, `mac/shell_mac.m`, `win/shell_win.c`. `Window.set_visible` discards the return code. |
| Close | WM delete | Toplevel close | Close or app quit | Window close | Intercept `EV_QUIT` before `window/core.blood` routes it to Done. `host/abi.blood` defines `QUIT_APP`, `EV_REOPEN` and `EV_HIDDEN`. |
| Logical scale | 750–1600 | 750–1600 | 750–2000 for documents, 750–1600 for panels | 750–1600 | `blood_ui_set_ui_scale` in the three shells, in thousandths. |
| Display bounds | X11 screen | Compositor output | Screen | Monitor | `blood_ui_window_display` and `blood_ui_display_at_pointer` in those shells. Both calls are optional. |
| Window level | WM request | Rejected | Native | Native | `blood_ui_set_window_level` in the shells and `x11_set_window_level` in `linux/x11_linux.c`. There is no level capability bit. |
| Global shortcuts | Unavailable | Unavailable | Native | Native | `CAP_HOTKEYS` and `blood_ui_register_hotkey` in the shells. |
| Notification, dismissal, click | Unsupported | Unsupported | Bundle and permission dependent | Unsupported | `blood_ui_desktop_notify` and related calls in `desktop/desktop_stub.c`, `desktop/mac/desktop_mac.m` and `desktop/win/desktop_win.c`. |
| File chooser | Unsupported | Unsupported | Native | Native | `ui.desktop.open_files` in `desktop/desktop.blood` and the same three backends. |
| Microphone and recognition | Application | Application | Application | Application | No provider in `host/abi.blood` or `desktop/desktop.blood`. See [Speech](speech.md). |

The optional desktop package targets desktop hosts. This audit makes no
claim about browsers, phones, tray icons or global shortcut portals.

## Lifecycle and scaling

Keep a `WindowLife.new()` beside each scene. Feed `observe(ev.kind)` before
normal input routing. When `pending_close` is set, decide whether to
`Refuse`, `Hide` or `Accept`. Consume refused events. For Hide, also call
`window.set_visible(false)`. Keep the scene, focus targets, layers, scroll
and document in memory. A blur alone never hides a window. Minimized state
cannot be inferred from a blur. Accept is terminal and leaves destruction
to the application.

Use `life.show(true)` after requesting visibility again. Pass
`life.visible` to `WindowSchedule.set_visible`. Leave visual deadlines out
of hidden waits and keep any explicit return deadline in the service slot.
Pass `window.ui_scale()` and `window.window_display()` to `life.metrics`
on resize or display change. Invalid samples do not overwrite the last
valid geometry. `take_refresh()` consumes one pending refresh when visible.
Recompute minimum size, prepared text, image scale and popup placement
against the current host metrics. A host may clamp scale even when it
reports success. Read the actual zoom after a rejected request.

The gallery's Platform page applies real zoom and hides the window for
two seconds. Refuse next close applies once and never blocks app quit.
The example uses no background timer thread.

## Menus and notifications

Build the same `plasma.menubar` for all hosts. `bar.native_menu` accepts a
shortcut lookup keyed by `MenuCommand { panel, entry }`. The indices refer
to the original panel and flat entry list, including submenus. Never parse
a translated hint as a binding. Check `overflowed()` before export and
`is_enabled(id)` before `take(id)`. Taking a message consumes it. Rebuild
the snapshot when commands or state change. Keep the visible Menubar
on this SDK.

The optional `plasma.desktop` package wraps `ui.desktop.Host` with
`notify(id,title,body)`, `dismiss(id)` and `notification_click()`. Use a
nonempty application ID for replacement and click routing. Callers choose
the provider, handle Unsupported separately and never poll in a redraw.
The memory provider can exercise delivery, errors and clicks on Linux.
It cannot establish OS permission or native delivery.

## Linux notification actions

The [optional adapter](../linux/desktop/alert.blood) provides one pending
freedesktop notification per window thread. It uses the session bus and
loads libsystemd at runtime when the build has `systemd/sd-bus.h`.
A missing header, library or bus leaves the feature unavailable. This
does not change the SDK support table above.

Provide `plasma.desktop.AlertHost` in the shell. Call `send_alert` once with
a public UTF-8 summary of 1–1,024 bytes and a quiet flag. A successful
return means the request was queued. While pending, call `poll_alert`
from the host loop. The [example](../examples/desktop/panes.blood) limits
its wait to 80 ms during delivery. It handles activation, closure and
failure, and calls `stop_alert` at a 30-second deadline or on exit.
Dismissal is best effort. The provider controls display, sound and
availability of the default action.

The [private bus fixture](../scripts/native/notification_service.py)
checks action IDs, suppression hints and redacted summaries without a
user session. It does not establish approval, delivery or sound policy
on a particular desktop.

## PNG clipboard on X11

[PictureHost](../linux/desktop/picture.blood) is optional. The [adapter](../linux/desktop/picture.c) uses the Xlib and libpng headers if installed at build time and loads libX11 and libpng16 at runtime. It returns `Unsupported` when unavailable or when a Wayland display is configured. Use one owner per UI thread. This is independent of the text clipboard API.

1. Provide `plasma.desktop.PictureHost` around the window loop. Pass a tightly packed RGBA8 buffer and the image dimensions to `picture(.Copy,...)`.
2. For paste, pass the destination capacity in pixels and the writable buffer. `Waiting` means the application must call `.Pump` with the same bounds and storage until the reply. Check the dimensions returned by `Received`. The decoder checks header dimensions and buffer capacity before decoding into temporary storage. Failure leaves the draft intact.
3. Keep pumping selection requests while offering an image. Call `.Close` when the owner quits. Copying replaces the active clipboard, and the offer ends if another client takes ownership. See the [Documents loop](../examples/desktop/panes.blood).

The adapter accepts one PNG payload of at most 192 KiB and dimensions up to 4,096 per axis. It times out after two seconds. Incremental X11 transfers and native Wayland are unsupported. The example uses a stricter 16 × 9 pixel cap. The [private GTK peer](../scripts/native/workbench.py) checks both directions and exercises an oversized PNG and a text-only offer.
