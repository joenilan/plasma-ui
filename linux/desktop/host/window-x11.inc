static void bar_x_read(LinuxShell *s, xcb_window_t win, xcb_atom_t prop) {
    PlasmaWindow *b = &s->bar;
    xcb_get_property_reply_t *r = xcb_get_property_reply(s->xcb,
        xcb_get_property(s->xcb, 0, win, prop, XCB_ATOM_ANY, 0, 4096), NULL);
    if (!r) return;
    const uint32_t *a = xcb_get_property_value(r);
    uint32_t n = r->format == 32 ? r->value_len : 0;
    uint32_t state = b->state;
    if (prop == b->active) {
        state &= ~BAR_ACTIVE;
        if (n && a[0] == s->xwin) state |= BAR_ACTIVE;
    } else if (prop == b->motif) {
        state &= ~BAR_CLIENT;
        if (n >= 3 && (a[0] & 2) && !a[2]) state |= BAR_CLIENT;
    } else {
        bool caps = prop == b->supported;
        bool h = false, v = false;
        state &= ~(caps ? BAR_MOVE | BAR_MIN | BAR_MAX | BAR_MENU | BAR_DECORATE
                        : BAR_MAXIMIZED | BAR_FULL);
        for (uint32_t i = 0; i < n; i++) {
            h |= a[i] == b->horiz;
            v |= a[i] == b->vert;
            if (caps) {
                if (a[i] == s->net_state) state |= BAR_DECORATE;
                if (a[i] == b->move) state |= BAR_MOVE;
                if (a[i] == b->hidden) state |= BAR_MIN;
                if (a[i] == b->menu) state |= BAR_MENU;
            } else if (a[i] == s->net_full) state |= BAR_FULL;
        }
        if (h && v) state |= caps ? BAR_MAX : BAR_MAXIMIZED;
    }
    free(r);
    bar_apply(s, state);
}

static void bar_x_init(LinuxShell *s) {
    s->bar = (PlasmaWindow){
        .supported = intern(s->xcb, "_NET_SUPPORTED"),
        .move = intern(s->xcb, "_NET_WM_MOVERESIZE"),
        .hidden = intern(s->xcb, "_NET_WM_STATE_HIDDEN"),
        .horiz = intern(s->xcb, "_NET_WM_STATE_MAXIMIZED_HORZ"),
        .vert = intern(s->xcb, "_NET_WM_STATE_MAXIMIZED_VERT"),
        .menu = intern(s->xcb, "_GTK_SHOW_WINDOW_MENU"),
        .motif = intern(s->xcb, "_MOTIF_WM_HINTS"),
        .change = intern(s->xcb, "WM_CHANGE_STATE"),
        .active = intern(s->xcb, "_NET_ACTIVE_WINDOW")
    };
    bar_x_read(s, s->xroot, s->bar.supported);
}

static void bar_x_property(LinuxShell *s, const xcb_property_notify_event_t *p) {
    if ((p->window == s->xroot && (p->atom == s->bar.supported || p->atom == s->bar.active)) ||
        (p->window == s->xwin && (p->atom == s->net_state || p->atom == s->bar.motif)))
        bar_x_read(s, p->window, p->atom);
}

static void bar_x_button(LinuxShell *s, const xcb_button_press_event_t *e, bool down) {
    if (e->detail != 1) return;
    s->bar.left = down;
    s->bar.root_x = e->root_x;
    s->bar.root_y = e->root_y;
}

static int bar_x11(LinuxShell *s, uint32_t op, float x, float y) {
    PlasmaWindow *b = &s->bar;
    xcb_client_message_event_t msg = {
        .response_type = XCB_CLIENT_MESSAGE, .format = 32, .window = s->xwin
    };
    uint32_t *data = msg.data.data32;
    switch (op) {
    case BAR_MOVE:
        if (!b->left) return 0;
        xcb_ungrab_pointer(s->xcb, XCB_CURRENT_TIME);
        msg.type = b->move;
        data[0] = b->root_x; data[1] = b->root_y;
        data[2] = 8; data[3] = 1; data[4] = 1;
        break;
    case BAR_MIN:
        // XIconifyWindow on Blood's existing XCB connection (ICCCM IconicState).
        msg.type = b->change; data[0] = 3;
        break;
    case BAR_MAX:
    case BAR_RESTORE:
        msg.type = s->net_state;
        data[0] = op == BAR_MAX; data[1] = b->horiz; data[2] = b->vert; data[3] = 1;
        break;
    case BAR_MENU: {
        xcb_translate_coordinates_reply_t *at = xcb_translate_coordinates_reply(s->xcb,
            xcb_translate_coordinates(s->xcb, s->xwin, s->xroot,
                lroundf(x * effective_scale(s)), lroundf(y * effective_scale(s))), NULL);
        if (!at) return 2;
        msg.type = b->menu;
        data[1] = at->dst_x; data[2] = at->dst_y;
        free(at);
        break;
    }
    case BAR_DECORATE:
    case BAR_UNDECORATE: {
        uint32_t hints[] = {2, 0, op == BAR_DECORATE, 0, 0};
        xcb_change_property(s->xcb, XCB_PROP_MODE_REPLACE, s->xwin, b->motif, b->motif, 32, 5, hints);
        return xcb_flush(s->xcb) > 0 ? 1 : 2;
    }
    default: return 0;
    }
    xcb_send_event(s->xcb, 0, s->xroot,
        XCB_EVENT_MASK_SUBSTRUCTURE_REDIRECT | XCB_EVENT_MASK_SUBSTRUCTURE_NOTIFY, (char *)&msg);
    return xcb_flush(s->xcb) > 0 ? 1 : 2;
}
