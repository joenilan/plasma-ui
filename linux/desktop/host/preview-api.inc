static bool plasma_embed_has_focus(LinuxShell *s, xcb_window_t target) {
    xcb_get_input_focus_reply_t *r = xcb_get_input_focus_reply(s->xcb, xcb_get_input_focus(s->xcb), NULL);
    bool ok = r && target && r->focus == target;
    free(r);
    return ok;
}

// One socket per window. Layout is in physical pixels. Never map the
// preview above a modal. Parent destruction also destroys the socket.
uint32_t blood_linux_preview(uint64_t handle, uint32_t op, uint32_t x, uint32_t y, uint32_t w, uint32_t h) {
    BORROW_SHELL(s, handle);
    if (!s || s->dead || s->kind != UI_SURFACE_XCB || !s->xcb || !s->xwin) return 0;
    xcb_window_t id = s->preview.socket;
    if (op == 0) {
        if (!w || !h || x > INT16_MAX || y > INT16_MAX || w > UINT16_MAX || h > UINT16_MAX) return 0;
        if (!id) {
            id = xcb_generate_id(s->xcb);
            uint32_t mask = XCB_EVENT_MASK_SUBSTRUCTURE_NOTIFY;
            xcb_generic_error_t *err = xcb_request_check(s->xcb, xcb_create_window_checked(s->xcb,
                XCB_COPY_FROM_PARENT, id, s->xwin, x, y, w, h, 0, XCB_WINDOW_CLASS_INPUT_OUTPUT,
                XCB_COPY_FROM_PARENT, XCB_CW_EVENT_MASK, &mask));
            if (err) { free(err); return 0; }
            s->preview.socket = id;
            s->preview.atom = intern(s->xcb, "_XEMBED");
        } else if (s->preview.shown && s->preview.x == x && s->preview.y == y &&
                   s->preview.width == w && s->preview.height == h) return id;
        s->preview.x = x;
        s->preview.y = y;
        s->preview.width = w;
        s->preview.height = h;
        uint32_t rect[] = {x, y, w, h};
        xcb_configure_window(s->xcb, id, XCB_CONFIG_WINDOW_X | XCB_CONFIG_WINDOW_Y |
                             XCB_CONFIG_WINDOW_WIDTH | XCB_CONFIG_WINDOW_HEIGHT, rect);
        plasma_embed_size(s);
        if (!s->preview.shown) xcb_map_window(s->xcb, id);
        s->preview.shown = true;
        xcb_flush(s->xcb);
        return id;
    }
    if (!id) return 0;
    if (op == 1) return s->preview.guest;
    if (op == 2) {
        uint32_t direction = s->preview.direction;
        s->preview.direction = 0;
        return direction;
    }
    if (op == 3 && s->preview.guest && s->preview.shown) {
        if (s->preview.active && plasma_embed_has_focus(s, s->preview.guest)) return 1;
        if (!plasma_embed_has_focus(s, s->xwin)) return 0;
        plasma_embed_send(s, 1);
        plasma_embed_send(s, 4);
        xcb_set_input_focus(s->xcb, XCB_INPUT_FOCUS_PARENT, s->preview.guest, XCB_CURRENT_TIME);
        s->preview.active = true;
    } else if (op >= 4 && op <= 6) {
        if (s->preview.active) {
            plasma_embed_send(s, 5);
            plasma_embed_send(s, 2);
            if (plasma_embed_has_focus(s, s->preview.guest))
                xcb_set_input_focus(s->xcb, XCB_INPUT_FOCUS_PARENT, s->xwin, XCB_CURRENT_TIME);
            s->preview.active = false;
        }
        if (op == 5 && s->preview.shown) {
            xcb_unmap_window(s->xcb, id);
            s->preview.shown = false;
        }
        if (op == 6) {
            // Detach before destroying the socket so GtkPlug can dispose
            // its own GDK window instead of writing to a dead XID.
            if (s->preview.guest) {
                xcb_unmap_window(s->xcb, s->preview.guest);
                xcb_reparent_window(s->xcb, s->preview.guest, s->xroot, 0, 0);
            }
            xcb_destroy_window(s->xcb, id);
            memset(&s->preview, 0, sizeof s->preview);
        }
    } else return 0;
    xcb_flush(s->xcb);
    return 1;
}
