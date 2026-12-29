"""Add file offers to the disposable 0.0.26 Linux unity host."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / "linux"


def part(name):
    return Path(__file__).with_name("drop" + name + ".inc").read_text()


def patch(file, old, new):
    path = root / file
    src = path.read_text()
    if src.count(old) != 1:
        sys.exit(f"{file}: expected one {old!r}")
    path.write_text(src.replace(old, new))


shell = "shell_linux.c"
wl = "wayland_linux.c"
patch("shell_linux.h", "typedef struct LinuxShell {", "typedef struct LinuxShell {\n    struct FileOffer *files;")
patch(shell, '#include "wayland_linux.c"', part("") + '\n#include "wayland_linux.c"')
patch(shell, '#include "x11_linux.c"', '#include "x11_linux.c"\n' + part("-api"))
patch(shell, "fds[3 + UI_FD_WATCH_CAP]", "fds[4 + UI_FD_WATCH_CAP]")
patch(shell, "int ready = poll(fds, n, timeout);", """if (host && s->files) {
        FileOffer *f = s->files;
        if (f->fd >= 0) fds[n++] = (struct pollfd){ .fd = f->fd, .events = POLLIN };
        if (f->deadline) {
            int limit = ms_until(f->deadline, mono_ns());
            if (timeout < 0 || timeout > limit) timeout = limit;
        }
        if (f->sent < f->count) timeout = 0;
    }
    int ready = poll(fds, n, timeout);""")
patch(shell, "    s->fd_first = !first && n == cap;", """    s->fd_first = !first && n == cap;
    if (s->files) n += file_wakes(s, out + n, cap - n);""")
patch(shell, "    if (save_png && s->kind", """    if (s->files) {
        file_end(s, false);
        free(s->files);
        s->files = NULL;
    }
    if (save_png && s->kind""")
patch(wl, "ver < 2u ? ver : 2u;", "ver < 3u ? ver : 3u;")
patch(wl, "typedef struct WlClipOffer {", "typedef struct WlClipOffer {\n    bool uri;")
patch(wl, "if (tok != 0uLL) cs->pending_offers[i].self_token", """if (!strcmp(mime, "text/uri-list")) cs->pending_offers[i].uri = true;
            if (tok != 0uLL) cs->pending_offers[i].self_token""")
patch(wl, "wl_clip_offer_action(void *d, struct wl_data_offer *o, uint32_t a) { (void)d; (void)o; (void)a; }",
      """wl_clip_offer_action(void *d, struct wl_data_offer *o, uint32_t a) {
    WlClipState *cs = d;
    FileOffer *f = cs->owner->files;
    if (f && f->offer == o) f->copy = a == WL_DATA_DEVICE_MANAGER_DND_ACTION_COPY;
}""")
src = (root / wl).read_text()
patch(wl, src[src.index("static void wl_clip_dd_enter("):src.index("static void wl_clip_dd_selection(")], part("-wl"))
anchor = "UI_LINUX_INTERNAL void pump_x11(LinuxShell *s) {"
patch("x11_linux.c", anchor, part("-x") + "\n" + anchor)
anchor = "bool synthetic = (ev->response_type & 0x80u) != 0u;"
patch("x11_linux.c", anchor, anchor + "\n        if (s->files) file_x_event(s, type, ev);")
# A source death watch also subscribes us to its resize events.
patch("x11_linux.c", "else if (type == XCB_CONFIGURE_NOTIFY) {",
      """else if (type == XCB_CONFIGURE_NOTIFY &&
                   ((const xcb_configure_notify_event_t *)ev)->window == s->xwin) {""")
