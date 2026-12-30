// Minimal XEmbed focus handoff. Only a child of this host's socket can
// become the guest. Never accept a client-supplied window ID for focus.
static void plasma_embed_send(LinuxShell *s, uint32_t message) {
    if (!s->preview.guest) return;
    xcb_client_message_event_t event = {
        .response_type = XCB_CLIENT_MESSAGE, .window = s->preview.guest,
        .format = 32, .type = s->preview.atom
    };
    event.data.data32[1] = message;
    if (message == 0) event.data.data32[3] = s->preview.socket;
    xcb_send_event(s->xcb, 0, s->preview.guest, 0, (const char *)&event);
}

static void plasma_embed_size(LinuxShell *s) {
    if (!s->preview.guest) return;
    uint32_t size[] = {0, 0, s->preview.width, s->preview.height};
    xcb_configure_window(s->xcb, s->preview.guest, XCB_CONFIG_WINDOW_X | XCB_CONFIG_WINDOW_Y |
                         XCB_CONFIG_WINDOW_WIDTH | XCB_CONFIG_WINDOW_HEIGHT, size);
}

static bool plasma_preview_event(LinuxShell *s, uint8_t type, xcb_generic_event_t *ev) {
    xcb_window_t socket = s->preview.socket;
    if (type == XCB_CLIENT_MESSAGE) {
        xcb_client_message_event_t *msg = (void *)ev;
        if (msg->window != socket) return false;
        if (s->preview.shown && s->preview.guest && msg->type == s->preview.atom && msg->format == 32) {
            switch (msg->data.data32[1]) {
            case 6: s->preview.direction = 1; break; // FOCUS_NEXT
            case 7: s->preview.direction = 2; break; // FOCUS_PREV
            }
        }
        return true;
    }
    xcb_window_t child = 0;
    if (type == XCB_CREATE_NOTIFY) {
        xcb_create_notify_event_t *e = (void *)ev;
        if (e->parent == socket) child = e->window;
    } else if (type == XCB_REPARENT_NOTIFY) {
        xcb_reparent_notify_event_t *e = (void *)ev;
        if (e->parent == socket) child = e->window;
        else if (s->preview.guest && e->window == s->preview.guest) {
            s->preview.guest = 0;
            s->preview.direction = 1;
            return true;
        }
    } else if (type == XCB_DESTROY_NOTIFY) {
        xcb_destroy_notify_event_t *e = (void *)ev;
        if (e->event != socket) return false;
        if (e->window == s->preview.guest) {
            s->preview.guest = 0;
            s->preview.direction = 1;
        }
        return true;
    } else if (type == XCB_CONFIGURE_NOTIFY) {
        xcb_configure_notify_event_t *e = (void *)ev;
        if (e->event != socket) return false;
        if (e->window == s->preview.guest && !(ev->response_type & 0x80u) &&
            (e->x || e->y || e->width != s->preview.width || e->height != s->preview.height)) {
            plasma_embed_size(s);
            xcb_flush(s->xcb);
        }
        return true;
    } else if (type == XCB_MAP_NOTIFY) {
        return ((xcb_map_notify_event_t *)ev)->event == socket;
    } else if (type == XCB_UNMAP_NOTIFY) {
        return ((xcb_unmap_notify_event_t *)ev)->event == socket;
    }
    if (!child) return false;
    if (!s->preview.guest && !(ev->response_type & 0x80u)) {
        s->preview.guest = child;
        plasma_embed_size(s);
        plasma_embed_send(s, 0);
        xcb_map_window(s->xcb, child);
        xcb_flush(s->xcb);
    }
    return true;
}
