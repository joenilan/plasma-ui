"""Optional X11 socket for an application-owned external GtkPlug."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / "linux"


def inject(file, anchor, text, after=False):
    path = root / file
    source = path.read_text()
    if source.count(anchor) != 1:
        raise SystemExit(f"Unexpected SDK layout in {file} at {anchor}")
    path.write_text(source.replace(anchor, anchor + text if after else text + anchor))


def part(name):
    return Path(__file__).with_name(f"preview-{name}.inc").read_text() + "\n"


inject("shell_linux.h", "} LinuxShell;", """
    struct {
        xcb_window_t socket, guest;
        xcb_atom_t atom;
        int16_t x, y;
        uint16_t width, height;
        bool shown, active;
        uint32_t direction;
    } preview;
""")
inject("x11_linux.c", "UI_LINUX_INTERNAL void pump_x11(LinuxShell *s) {", part("events"))
inject("x11_linux.c", "        bool synthetic = (ev->response_type & 0x80u) != 0u;",
       "\n        if (s->preview.socket && plasma_preview_event(s, type, ev)) { free(ev); continue; }", True)
inject("shell_linux.c", '#include "window-api.inc"', "\n" + part("api"), True)
