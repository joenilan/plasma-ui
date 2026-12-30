"""Route the optional XEmbed icon on the owning window's XCB connection."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / 'linux'


def insert(name, marker, code, after=False):
    path = root / name
    text = path.read_text()
    if text.count(marker) != 1:
        raise SystemExit(f'{name}: expected one {marker!r}')
    path.write_text(text.replace(marker, marker + code if after else code + marker))


def part(name):
    return Path(__file__).with_name('tray-' + name + '.inc').read_text() + '\n'


insert('shell_linux.h', '} LinuxShell;', part('state'))
insert('x11_linux.c', 'UI_LINUX_INTERNAL void pump_x11(LinuxShell *s) {', part('events'))
insert('x11_linux.c', '        bool synthetic = (ev->response_type & 0x80u) != 0u;',
       '\n        if (s->tray.icon && plasma_tray_event(s, type, ev)) { free(ev); continue; }', True)
insert('shell_linux.c', '#include "window-api.inc"', '\n' + part('api'), True)
