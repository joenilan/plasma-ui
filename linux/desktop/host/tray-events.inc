// XEmbed traffic must never reach the editor's input or resize paths.
static void plasma_tray_paint(LinuxShell *s) {
    xcb_gcontext_t gc = xcb_generate_id(s->xcb);
    xcb_create_gc(s->xcb, gc, s->tray.icon, XCB_GC_FOREGROUND, &s->tray.color);
    xcb_point_t lines[] = {{4,17},{9,5},{10,17},{15,5}};
    xcb_poly_line(s->xcb, XCB_COORD_MODE_ORIGIN, s->tray.icon, gc, 2, lines);
    xcb_poly_line(s->xcb, XCB_COORD_MODE_ORIGIN, s->tray.icon, gc, 2, lines + 2);
    xcb_free_gc(s->xcb, gc);
    xcb_flush(s->xcb);
}

static bool plasma_tray_event(LinuxShell *s, uint8_t type, xcb_generic_event_t *ev) {
    xcb_window_t icon = s->tray.icon;
    switch (type) {
    case XCB_EXPOSE:
        if (((xcb_expose_event_t *)ev)->window != icon) return false;
        plasma_tray_paint(s);
        return true;
    case XCB_DESTROY_NOTIFY:
        if (((xcb_destroy_notify_event_t *)ev)->window != icon) return false;
        s->tray.icon = 0;
        s->tray.embedded = false;
        s->tray.activation = 0;
        ui_linux_request_repaint(s);
        return true;
    case XCB_REPARENT_NOTIFY:
        if (((xcb_reparent_notify_event_t *)ev)->window != icon) return false;
        s->tray.embedded = ((xcb_reparent_notify_event_t *)ev)->parent != s->xroot;
        ui_linux_request_repaint(s);
        return true;
    case XCB_BUTTON_PRESS:
    case XCB_BUTTON_RELEASE:
    case XCB_KEY_PRESS:
    case XCB_KEY_RELEASE: {
        xcb_key_press_event_t *key = (xcb_key_press_event_t *)ev;
        if (key->event != icon) return false;
        if (type == XCB_BUTTON_PRESS && key->detail == 1) s->tray.activation = 1;
        if (type == XCB_KEY_PRESS && s->xkb_st) {
            xkb_keysym_t sym = xkb_state_key_get_one_sym(s->xkb_st, key->detail);
            if (sym == XKB_KEY_Return || sym == XKB_KEY_space || sym == XKB_KEY_KP_Enter)
                s->tray.activation = 2;
        }
        if (s->tray.activation) ui_linux_request_repaint(s);
        return true;
    }
    case XCB_CONFIGURE_NOTIFY: return ((xcb_configure_notify_event_t *)ev)->window == icon;
    case XCB_MAP_NOTIFY: return ((xcb_map_notify_event_t *)ev)->window == icon;
    case XCB_UNMAP_NOTIFY: return ((xcb_unmap_notify_event_t *)ev)->window == icon;
    case XCB_CLIENT_MESSAGE: return ((xcb_client_message_event_t *)ev)->window == icon;
    default: return false;
    }
}
