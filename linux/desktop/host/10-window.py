"""Add per-window title services to a disposable Blood 0.0.26 host."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1]) / 'linux'
for part in Path(__file__).parent.glob('window*.inc'):
    shutil.copy(part, root / part.name)


def hook(file, marker, replacement):
    path = root / file
    source = path.read_text()
    if source.count(marker) != 1:
        raise SystemExit(f'Unexpected SDK layout in {file} at {marker}')
    path.write_text(source.replace(marker, replacement.replace('@', marker)))


wl = 'wayland_linux.c'
x = 'x11_linux.c'
hook('shell_linux.h', 'typedef struct LinuxShell {', '#include "window.inc"\n@\n    PlasmaWindow bar;')
hook('shell_linux.c', '#include "x11_linux.c"', '@\n#include "window-api.inc"')
hook(wl, '&xdg_wm_base_interface, ver < 2u ? ver : 2u', '&xdg_wm_base_interface, ver < 5u ? ver : 5u')
hook(wl, 'static void top_configure(', '#include "window-wayland.inc"\n@')
hook(wl, '.close = top_close', '@, .configure_bounds = bar_bounds, .wm_capabilities = bar_caps')
hook(wl, '    s->pending_w = w;\n    s->pending_h = h;\n    s->pending_full = false;',
     '    bar_configure(s, states);\n@')
hook(wl, 'xdg_surface_ack_configure(xs, ser);', '@\n    bar_apply(s, s->bar.pending);')
hook(wl, 'xdg_toplevel_add_listener(s->xdg_top, &top_l, s);', 'bar_init(s);\n    @')
hook(wl, 'if (pressed) s->ptr_buttons |= bit;', 'if (pressed) { s->bar.serial = s->bar.menu_serial = ser; s->bar.menu_key = 0; }\n        @')
hook(wl, '(void)d; (void)deco; (void)mode;', '(void)deco; bar_decoration(d, mode);')
hook(x, 'static void x11_set_identity(', '#include "window-x11.inc"\n@')
hook(x, 's->wm_state = intern(s->xcb, "WM_STATE");', '@\n    bar_x_init(s);')
hook(x, 'if (cs && cs->reading && cs->read_incr && pn->window',
     'bar_x_property(s, pn);\n            @')
hook(x, 'if (x11_button_code(bp->detail, &btn)) {',
     '@\n                    bar_x_button(s, bp, type == XCB_BUTTON_PRESS);')
hook(wl, '        key_down(s, kc);',
     '        s->bar.menu_serial = ser;\n        s->bar.menu_key = kc;\n@')
hook(wl, '    uint32_t kc = key + 8u;',
     '@\n    if (state == WL_KEYBOARD_KEY_STATE_RELEASED && s->bar.menu_key == kc) s->bar.menu_key = 0;')
hook(wl, '    reset_keyboard_state(s);\n    set_focus(s, false);', '    s->bar.menu_key = 0;\n@')
hook('shell_linux.h', '#endif // UI_LINUX_HAS_SHELL', '#include "window-state.inc"\n@')
hook(wl, '    if (!s->no_key && (caps & WL_SEAT_CAPABILITY_KEYBOARD)) {',
     '    uint32_t old_bar = bar_input_caps(s, s->bar.state);\n@')
hook(wl, '}\nstatic void seat_name(',
     '    if (old_bar != bar_input_caps(s, s->bar.state)) ui_linux_request_repaint(s);\n@')
