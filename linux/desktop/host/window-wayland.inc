static void bar_init(LinuxShell *s) {
    // Older xdg-shell versions assume every capability.
    s->bar = (PlasmaWindow){ .pending = BAR_MOVE | BAR_CLIENT | BAR_RESIZE };
    if (xdg_toplevel_get_version(s->xdg_top) < 5)
        s->bar.pending |= BAR_MIN | BAR_MAX | BAR_MENU;
}

static void bar_bounds(void *d, struct xdg_toplevel *t, int32_t w, int32_t h) {
    (void)d; (void)t; (void)w; (void)h;
}

static void bar_caps(void *d, struct xdg_toplevel *t, struct wl_array *caps) {
    (void)t;
    LinuxShell *s = d;
    s->bar.pending &= ~(BAR_MIN | BAR_MAX | BAR_MENU);
    const uint32_t *c;
    wl_array_for_each(c, caps) {
        if (*c == XDG_TOPLEVEL_WM_CAPABILITIES_MINIMIZE) s->bar.pending |= BAR_MIN;
        if (*c == XDG_TOPLEVEL_WM_CAPABILITIES_MAXIMIZE) s->bar.pending |= BAR_MAX;
        if (*c == XDG_TOPLEVEL_WM_CAPABILITIES_WINDOW_MENU) s->bar.pending |= BAR_MENU;
    }
}

static void bar_decoration(LinuxShell *s, uint32_t mode) {
    s->bar.pending |= BAR_DECORATE;
    if (mode == ZXDG_TOPLEVEL_DECORATION_V1_MODE_CLIENT_SIDE) s->bar.pending |= BAR_CLIENT;
    else s->bar.pending &= ~BAR_CLIENT;
}

static void bar_configure(LinuxShell *s, struct wl_array *states) {
    s->bar.pending &= ~(BAR_MAXIMIZED | BAR_FULL | BAR_ACTIVE);
    const uint32_t *st;
    wl_array_for_each(st, states) {
        if (*st == XDG_TOPLEVEL_STATE_MAXIMIZED) s->bar.pending |= BAR_MAXIMIZED;
        if (*st == XDG_TOPLEVEL_STATE_FULLSCREEN) s->bar.pending |= BAR_FULL;
        if (*st == XDG_TOPLEVEL_STATE_ACTIVATED) s->bar.pending |= BAR_ACTIVE;
    }
}

static int bar_wayland(LinuxShell *s, uint32_t op, float x, float y) {
    struct xdg_toplevel *t = s->xdg_top;
    switch (op) {
    // xdg_toplevel.resize uses the original pointer press serial.
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_TOP:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_BOTTOM:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_LEFT:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_RIGHT:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_TOP_LEFT:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_TOP_RIGHT:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_BOTTOM_LEFT:
    case BAR_RESIZE + XDG_TOPLEVEL_RESIZE_EDGE_BOTTOM_RIGHT:
        if (!s->wl_seat || !(s->ptr_buttons & (1u << UI_BUTTON_LEFT))) return 0;
        xdg_toplevel_resize(t, s->wl_seat, s->bar.serial, op - BAR_RESIZE);
        break;
    case BAR_MOVE:
        if (!s->wl_seat || !(s->ptr_buttons & (1u << UI_BUTTON_LEFT))) return 0;
        xdg_toplevel_move(t, s->wl_seat, s->bar.serial);
        break;
    case BAR_MENU:
        if (!s->wl_seat || (!s->ptr_buttons && !s->bar.menu_key)) return 0;
        xdg_toplevel_show_window_menu(t, s->wl_seat, s->bar.menu_serial,
            lroundf(x * ui_scale_of(s)), lroundf(y * ui_scale_of(s)));
        break;
    case BAR_MIN: xdg_toplevel_set_minimized(t); break;
    case BAR_MAX: xdg_toplevel_set_maximized(t); break;
    case BAR_RESTORE: xdg_toplevel_unset_maximized(t); break;
    case BAR_DECORATE:
    case BAR_UNDECORATE:
        if (!s->deco) return 0;
        zxdg_toplevel_decoration_v1_set_mode(s->deco, op == BAR_DECORATE
            ? ZXDG_TOPLEVEL_DECORATION_V1_MODE_SERVER_SIDE
            : ZXDG_TOPLEVEL_DECORATION_V1_MODE_CLIENT_SIDE);
        wl_surface_commit(s->wl_surf);
        break;
    default: return 0;
    }
    return wl_display_flush(s->wl_dpy) < 0 && errno != EAGAIN ? 2 : 1;
}
