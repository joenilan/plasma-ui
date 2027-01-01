# Staged host additions

Blood 0.0.29 has no public calls for some desktop services. Each `NN-name.py` here adds one of them to a disposable copy of the SDK. `scripts/blood-env` runs them in order with the stage's `pkg/ui` directory as the only argument. The real SDK is never changed.

- Insert at a marker that occurs exactly once, and exit with an error otherwise.
- Keep the added C in a separate `.inc` file and insert as little as possible.
- Export functions named `blood_linux_*`. The package declares them weak, so it still links against a stock host.
- Delete an addition as soon as a Blood release provides the service.

## Blood 0.0.29

- `10-window.py` adds X11 window-manager requests, Wayland toplevel
  requests and window-state notifications.
- `20-drop.py` adds XDND and Wayland URI offers. It allocates the
  transfer buffer only after the application opts in.
- `30-input.py` decodes Menu, binds the touch seat and integrates a
  single long-press deadline into the shell's existing poll.
- `40-text.py` shares a Pango layout between the renderer, measurement
  and caret geometry. The staged UI package links the same PangoCairo
  libraries used by the prepared labels.
- `50-fields.py` uses both edges of each grapheme for editable fields.
- `60-scene.py` passes those edges to scene painting, pointer routes
  and provisional composition. These three scripts are a set. See the
  [checks and constraints](../../../docs/text.md#shared-linux-layout).

Use the host scripts from the same revision as the package. They depend on
the resolved SDK's source layout. `scripts/test-package REV --native` runs
them from the fetched package, even when the local checkout is newer.
A stock host can still link the weak window and drop entry points, which
return unavailable. The gallery sample remains usable on a bare X server.

The staged `70-tray.py` patch adds XEmbed docking to the XCB loop. The
window owns its icon and pending activation. Manager loss removes the icon
without quitting the window. A new manager requires a fresh request.
Compact mode saves one geometry snapshot for restoration. Placement is
best effort under a window manager. See the [private manager test](../../../scripts/native/panes.py)
and [keyboard fallback](../../../docs/desktop-example.md#compact-window).

The staged `80-preview.py` hook creates a single XEmbed socket for a
cooperative guest. It follows a content rectangle, forwards focus changes
and unmaps the guest while a dialog owns focus. The [offline VTE example](../../../docs/desktop-example.md#external-preview)
requires GTK 3, VTE 2.91, Xlib and Python GI in the test environment.
Embedding is X11-only. Always close the slot before closing the window.

The Linux host step 25-clipboard-png.py exports the optional
blood_linux_clipboard_png(window_handle) hook. On an explicit paste
gesture, it requests image/png from the current Wayland selection.
A nonnegative result is a caller-owned nonblocking read descriptor.
Close it on EOF, cancellation, overflow or timeout. A result of -1 means
no supported selection and leaves regular text paste available. A result
of -2 indicates a transport error. No clipboard data is requested by the
offer listener itself. Keep clipboard bytes and any files in the consumer.
The X11 PictureHost adapter is unchanged.

On staged Wayland hosts, desktop.resize_ready(w) reports compositor resize
support even before a mouse connects. During a left press call
desktop.begin_resize(w,edge,point) for one of the eight WindowEdge directions.
The original pointer serial starts the compositor grab. The host queues a
release like begin_move. Requests without a held button, in maximized or
fullscreen state, on X11, or with no staged host return Unavailable.
