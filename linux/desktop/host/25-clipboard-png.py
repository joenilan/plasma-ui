"""Offer a PNG pipe on explicit paste, independent of text and DnD."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / "linux"
wl = root / "wayland_linux.c"
code = wl.read_text()


def insert(anchor, addition):
    global code
    if code.count(anchor) != 1:
        raise SystemExit(f"Wayland PNG host expected one {anchor!r}")
    code = code.replace(anchor, anchor + addition)


insert("typedef struct WlClipOffer {", "\n    bool png;")
insert("typedef struct WlClipState {", "\n    bool selection_png;")
insert("if (cs->pending_offers[i].offer == offer) {",
       '\n            if (!strcmp(mime, "image/png")) cs->pending_offers[i].png = true;')
insert("cs->pending_offers[slot].offer = id;", "\n    cs->pending_offers[slot].png = false;")
insert("cs->sel_offer = NULL;\n    cs->sel_mime[0] = '\\0';",
       "\n    cs->selection_png = false;")
insert("cs->sel_offer = id;", """
        for (uint32_t k=0; k<WL_CLIP_PENDING_CAP; ++k)
            if (cs->pending_offers[k].offer == id) cs->selection_png = cs->pending_offers[k].png;""")
wl.write_text(code)
shell = root / "shell_linux.c"
source = shell.read_text()
anchor = '#include "x11_linux.c"'
if source.count(anchor) != 1:
    raise SystemExit("Wayland PNG host missing shell anchor")
shell.write_text(source.replace(anchor, anchor + """
// Caller owns the nonblocking read end. Missing PNG leaves text paste alone.
int blood_linux_clipboard_png(uint64_t host) {
    BORROW_SHELL(s, host);
    if (!s || s->dead || s->kind != UI_SURFACE_WAYLAND) return -1;
    WlClipState *cs = wl_clip_find(s);
    if (!cs || !cs->selection_png || !cs->sel_offer) return -1;
    int pair[2];
    if (pipe(pair)) return -2;
    if (fcntl(pair[0], F_SETFD, FD_CLOEXEC) < 0 ||
        fcntl(pair[1], F_SETFD, FD_CLOEXEC) < 0 ||
        fcntl(pair[0], F_SETFL, O_NONBLOCK) < 0) {
        close(pair[0]); close(pair[1]); return -2;
    }
    wl_data_offer_receive(cs->sel_offer, "image/png", pair[1]);
    close(pair[1]);
    if (wl_display_flush(s->wl_dpy) < 0 && errno != EAGAIN) {
        close(pair[0]); return -2;
    }
    return pair[0];
}
"""))
