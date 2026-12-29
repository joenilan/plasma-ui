# Staged host additions

Blood 0.0.26 has no public calls for some desktop services. Each `NN-name.py` here adds one of them to a disposable copy of the SDK. `scripts/blood-env` runs them in order with the stage's `pkg/ui` directory as the only argument. The real SDK is never changed.

- Insert at a marker that occurs exactly once, and exit with an error otherwise.
- Keep the added C in a separate `.inc` file and insert as little as possible.
- Export functions named `blood_linux_*`. The package declares them weak, so it still links against a stock host.
- Delete an addition as soon as a Blood release provides the service.

## Blood 0.0.26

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
the pinned SDK's source layout. `scripts/test-package REV --native` runs
them from the fetched package, even when the local checkout is newer.
A stock host can still link the weak window and drop entry points, which
return unavailable. The gallery sample remains usable on a bare X server.
