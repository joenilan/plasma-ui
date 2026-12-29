"""Blood 0.0.26 staged Linux Menu and single-contact input."""
from pathlib import Path
import sys

ui = Path(sys.argv[1])


def insert(file, marker, code, after=False):
    path = ui / file
    src = path.read_text()
    if src.count(marker) != 1:
        sys.exit(f"{path}: expected one {marker!r}")
    path.write_text(src.replace(marker, marker + code if after else code + marker))


def part(name):
    return Path(__file__).with_name(f"input-{name}.inc").read_text() + "\n"


shell = "linux/shell_linux.c"
header = "linux/shell_linux.h"
wl = "linux/wayland_linux.c"
x11 = "linux/x11_linux.c"
insert(shell, "        case XKB_KEY_F10:", "        case XKB_KEY_Menu: return 0x110000;\n")
# Use Input.Cancel without sending a fake keyboard blur to the app or IME.
insert("window/core.blood", "ev.kind == ui.engine.EV_BLUR {", "ev.kind == 0x504C0001u32 || ")
insert(header, "} LinuxShell;", part("state"))
insert(header, "// X11/XCB backend", part("touch"))
insert(shell, "        if (s->rep_active) {", """        if (!is_dead && s->touch.deadline) {
            int t = ms_until(s->touch.deadline, now);
            if (t < timeout) timeout = t;
        }
""")
insert(shell, "    // A repeat queued behind", "    if (!s->dead && inbox_empty) touch_due(s, now);\n")
insert(wl, "static void seat_caps(", part("wayland"))
insert(wl, "    if (!s->ignores_mouse && (caps & WL_SEAT_CAPABILITY_POINTER))",
       "    touch_seat(s, seat, caps);\n")
insert(wl, "    release_wl_keyboard(s);\n    release_wl_pointer(s);", "    touch_seat(s, NULL, 0);\n")
insert("package.blood", '"optional=xcb-randr",', '"optional=xcb-xinput",\n                ')
insert(x11, "UI_LINUX_INTERNAL bool open_x11(", part("x11"))
insert(x11, "    x11_set_identity(s);", "    if (!s->ignores_mouse) touch_select(s);\n")
insert(x11, "if (type == XCB_CLIENT_MESSAGE) {", "if (type == XCB_GE_GENERIC) touch_x11(s, ev);\n        else ")
