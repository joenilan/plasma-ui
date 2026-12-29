static bool file_x_init(LinuxShell *s, FileOffer *f) {
    xcb_connection_t *c = s->xcb;
    f->enter = intern(c, "XdndEnter");
    f->position = intern(c, "XdndPosition");
    f->status = intern(c, "XdndStatus");
    f->leave = intern(c, "XdndLeave");
    f->drop = intern(c, "XdndDrop");
    f->finished = intern(c, "XdndFinished");
    f->selection = intern(c, "XdndSelection");
    f->types = intern(c, "XdndTypeList");
    f->mime = intern(c, "text/uri-list");
    f->action = intern(c, "XdndActionCopy");
    f->prop = intern(c, "_PLASMA_URI_LIST");
    f->incremental = intern(c, "INCR");
    uint32_t version = 5;
    xcb_change_property(c, XCB_PROP_MODE_REPLACE, s->xwin, intern(c,"XdndAware"),
                        XCB_ATOM_ATOM, 32, 1, &version);
    return xcb_flush(c) > 0;
}

static void file_reply(LinuxShell *s, xcb_atom_t type, bool ok) {
    FileOffer *f = s->files;
    xcb_client_message_event_t msg = {
        .response_type = XCB_CLIENT_MESSAGE, .format = 32, .window = f->source, .type = type
    };
    msg.data.data32[0] = s->xwin;
    if (type == f->status) {
        msg.data.data32[1] = ok ? 3 : 2; // always request positions
        msg.data.data32[4] = ok ? f->action : 0;
    } else if (f->version >= 5 && ok) {
        msg.data.data32[1] = 1;
        msg.data.data32[2] = f->action;
    }
    xcb_send_event(s->xcb, 0, f->source, 0, (const char *)&msg);
    xcb_flush(s->xcb);
}

static void file_x_end(LinuxShell *s, bool ok) {
    FileOffer *f = s->files;
    xcb_change_window_attributes(s->xcb, f->source, XCB_CW_EVENT_MASK, &f->old_mask);
    xcb_delete_property(s->xcb, s->xwin, f->prop);
    if (f->reading) file_reply(s, f->finished, ok);
    xcb_flush(s->xcb);
}

static bool file_types(LinuxShell *s, const uint32_t *data) {
    FileOffer *f = s->files;
    if (!(data[1] & 1)) return data[2] == f->mime || data[3] == f->mime || data[4] == f->mime;
    xcb_get_property_reply_t *r = xcb_get_property_reply(s->xcb,
        xcb_get_property(s->xcb, 0, f->source, f->types, XCB_ATOM_ATOM, 0, 256), NULL);
    bool found = false;
    if (r && r->format == 32 && r->type == XCB_ATOM_ATOM && !r->bytes_after) {
        const uint32_t *types = xcb_get_property_value(r);
        for (unsigned i = 0; i < r->value_len; ++i) if (types[i] == f->mime) found = true;
    }
    free(r);
    return found;
}

static void file_property(LinuxShell *s) {
    FileOffer *f = s->files;
    xcb_get_property_reply_t *r = xcb_get_property_reply(s->xcb,
        xcb_get_property(s->xcb, 1, s->xwin, f->prop, XCB_ATOM_ANY, 0, FILE_LIMIT/4), NULL);
    if (!r || r->bytes_after) {
        file_fail(s, FILE_ERROR);
    } else if (!f->incr && r->type == f->incremental && r->format == 32 && r->value_len == 1) {
        if (*(uint32_t *)xcb_get_property_value(r) > FILE_LIMIT) file_fail(s, FILE_ERROR);
        else f->incr = true;
    } else if (r->type != f->mime || r->format != 8 || r->value_len > FILE_LIMIT - f->len) {
        file_fail(s, FILE_ERROR);
    } else {
        memcpy(f->bytes + f->len, xcb_get_property_value(r), r->value_len);
        f->len += r->value_len;
        if (!f->incr || !r->value_len) file_complete(s);
    }
    free(r);
}

static void file_x_event(LinuxShell *s, uint8_t type, const void *ev) {
    FileOffer *f = s->files;
    if (type == XCB_DESTROY_NOTIFY && f->source &&
        ((const xcb_destroy_notify_event_t *)ev)->window == f->source) {
        f->source = 0;
        file_fail(s, FILE_CANCEL);
    }
    if (f->reading) {
        if (f->delivered) return;
        if (type == XCB_SELECTION_NOTIFY && !f->incr) {
            const xcb_selection_notify_event_t *n = ev;
            if (n->requestor == s->xwin && n->selection == f->selection && n->target == f->mime) {
                if (n->property == f->prop) file_property(s);
                else file_fail(s, FILE_ERROR);
            }
        } else if (type == XCB_PROPERTY_NOTIFY && f->incr) {
            const xcb_property_notify_event_t *p = ev;
            if (p->window == s->xwin && p->atom == f->prop && p->state == XCB_PROPERTY_NEW_VALUE)
                file_property(s);
        }
        return;
    }
    if (type != XCB_CLIENT_MESSAGE) return;
    const xcb_client_message_event_t *m = ev;
    const uint32_t *a = m->data.data32;
    if (m->format != 32 || m->window != s->xwin || !a[0] || a[0] == s->xwin || a[0] == s->xroot) return;
    if (m->type == f->enter) {
        if (f->source) file_fail(s, FILE_CANCEL);
        unsigned version = a[1] >> 24;
        if (version < 3 || version > 5 || f->count > FILE_QUEUE-3) return;
        xcb_get_window_attributes_reply_t *r = xcb_get_window_attributes_reply(s->xcb,
            xcb_get_window_attributes(s->xcb, a[0]), NULL);
        if (!r) return;
        f->old_mask = r->your_event_mask;
        free(r);
        uint32_t mask = f->old_mask | XCB_EVENT_MASK_STRUCTURE_NOTIFY;
        xcb_generic_error_t *err = xcb_request_check(s->xcb,
            xcb_change_window_attributes_checked(s->xcb, a[0], XCB_CW_EVENT_MASK, &mask));
        if (err) { free(err); return; }
        f->source = a[0];
        f->version = version;
        f->uri = file_types(s, a);
        f->x = f->y = -1;
        if (f->uri) file_event(f, FILE_ENTER);
    } else if (a[0] == f->source) {
        if (m->type == f->position) {
            xcb_translate_coordinates_reply_t *r = xcb_translate_coordinates_reply(s->xcb,
                xcb_translate_coordinates(s->xcb, s->xroot, s->xwin, a[2] >> 16, a[2]), NULL);
            f->copy = f->uri && a[4] == f->action && r && r->same_screen;
            if (f->uri && r) {
                f->x = r->dst_x / effective_scale(s);
                f->y = r->dst_y / effective_scale(s);
                file_event(f, FILE_MOVE);
            }
            free(r);
            file_reply(s, f->status, f->copy);
        } else if (m->type == f->leave) {
            if (f->uri) file_fail(s, FILE_LEAVE);
            else file_end(s, false);
        } else if (m->type == f->drop) {
            f->reading = true;
            if (!f->copy) { file_fail(s, FILE_ERROR); return; }
            f->deadline = mono_ns() + 3000000000ULL;
            xcb_delete_property(s->xcb, s->xwin, f->prop);
            xcb_convert_selection(s->xcb, s->xwin, f->selection, f->mime, f->prop, a[2]);
            xcb_flush(s->xcb);
        }
    }
}
