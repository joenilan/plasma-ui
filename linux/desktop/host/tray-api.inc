// Register only when a tray manager owns the selection. Never map a loose icon.
static uint32_t plasma_tray_attach(LinuxShell *s, uint32_t color, uint32_t background) {
    if (s->tray.icon) return 1;
    xcb_screen_iterator_t it = xcb_setup_roots_iterator(xcb_get_setup(s->xcb));
    unsigned screen = 0;
    while (it.rem && it.data->root != s->xroot) { xcb_screen_next(&it); ++screen; }
    if (!it.rem) return 0;
    char selection[48];
    snprintf(selection, sizeof selection, "_NET_SYSTEM_TRAY_S%u", screen);
    xcb_get_selection_owner_reply_t *r = xcb_get_selection_owner_reply(s->xcb,
        xcb_get_selection_owner(s->xcb, intern(s->xcb, selection)), NULL);
    if (!r) return 0;
    xcb_window_t manager = r->owner;
    free(r);
    if (!manager) return 0;
    xcb_window_t icon = xcb_generate_id(s->xcb);
    uint32_t attrs[] = {background & 0xffffffu, XCB_EVENT_MASK_EXPOSURE | XCB_EVENT_MASK_STRUCTURE_NOTIFY |
        XCB_EVENT_MASK_BUTTON_PRESS | XCB_EVENT_MASK_BUTTON_RELEASE | XCB_EVENT_MASK_KEY_PRESS | XCB_EVENT_MASK_KEY_RELEASE};
    xcb_generic_error_t *err = xcb_request_check(s->xcb, xcb_create_window_checked(s->xcb,
        XCB_COPY_FROM_PARENT, icon, s->xroot, 0, 0, 22, 22, 0, XCB_WINDOW_CLASS_INPUT_OUTPUT,
        XCB_COPY_FROM_PARENT, XCB_CW_BACK_PIXEL | XCB_CW_EVENT_MASK, attrs));
    if (err) { free(err); return 0; }
    xcb_atom_t info = intern(s->xcb, "_XEMBED_INFO");
    uint32_t pair[] = {0, 1};
    xcb_change_property(s->xcb, XCB_PROP_MODE_REPLACE, icon, info, info, 32, 2, pair);
    xcb_change_property(s->xcb, XCB_PROP_MODE_REPLACE, icon, XCB_ATOM_WM_NAME, XCB_ATOM_STRING, 8, 14, "Plasma actions");
    xcb_client_message_event_t msg = {.response_type = XCB_CLIENT_MESSAGE, .format = 32,
        .window = manager, .type = intern(s->xcb, "_NET_SYSTEM_TRAY_OPCODE")};
    msg.data.data32[2] = icon;
    err = xcb_request_check(s->xcb, xcb_send_event_checked(s->xcb, 0, manager, 0, (const char *)&msg));
    if (err) { free(err); xcb_destroy_window(s->xcb, icon); return 0; }
    s->tray.icon = icon;
    s->tray.color = color & 0xffffffu;
    return 1;
}

// Keep one native surface, preserving the scene, drafts and reader identity.
// Snapshot the original frame once. A second activation only relocates the flyout.
static uint32_t plasma_tray_geometry(LinuxShell *s, uint32_t op) {
    bool restore = op == 5;
    if (restore && !s->tray.compact) return 0;
    uint32_t frame[5];
    if (restore) {
        memcpy(frame, s->tray.saved, sizeof s->tray.saved);
    } else {
        UiDisplayMetrics display;
        if (!fill_x11_display(s, op == 3, &display)) return 0;
        float scale = s->scale > 0 ? s->scale : 1.0f;
        float width = 344.0f * effective_scale(s), height = 168.0f * effective_scale(s);
        if (width + 24 > display.visible[2] * scale || height + 24 > display.visible[3] * scale) return 0;
        frame[0] = (uint32_t)(int32_t)roundf((display.visible[0]+display.visible[2])*scale-width-12);
        frame[1] = (uint32_t)(int32_t)roundf(display.visible[1]*scale+12);
        frame[2] = (uint32_t)roundf(width);
        frame[3] = (uint32_t)roundf(height);
        if (!s->tray.compact) {
            xcb_get_geometry_reply_t *geo = xcb_get_geometry_reply(s->xcb, xcb_get_geometry(s->xcb, s->xwin), NULL);
            xcb_translate_coordinates_reply_t *pos = xcb_translate_coordinates_reply(s->xcb,
                xcb_translate_coordinates(s->xcb, s->xwin, s->xroot, 0, 0), NULL);
            if (!geo || !pos) { free(geo); free(pos); return 0; }
            s->tray.saved[0] = (uint32_t)(int32_t)pos->dst_x;
            s->tray.saved[1] = (uint32_t)(int32_t)pos->dst_y;
            s->tray.saved[2] = geo->width;
            s->tray.saved[3] = geo->height;
            free(geo);
            free(pos);
        }
    }
    frame[4] = XCB_STACK_MODE_ABOVE;
    xcb_generic_error_t *err = xcb_request_check(s->xcb, xcb_configure_window_checked(s->xcb, s->xwin,
        XCB_CONFIG_WINDOW_X | XCB_CONFIG_WINDOW_Y | XCB_CONFIG_WINDOW_WIDTH | XCB_CONFIG_WINDOW_HEIGHT |
        XCB_CONFIG_WINDOW_STACK_MODE, frame));
    if (err) { free(err); return 0; }
    s->tray.compact = !restore;
    xcb_map_window(s->xcb, s->xwin);
    // Ask a window manager to activate the window. A focused XEmbed icon
    // on a bare X server has no WM to hand keyboard focus back to its owner.
    xcb_client_message_event_t active = {.response_type = XCB_CLIENT_MESSAGE, .format = 32,
        .window = s->xwin, .type = s->bar.active};
    active.data.data32[0] = 1;
    xcb_send_event(s->xcb, 0, s->xroot,
        XCB_EVENT_MASK_SUBSTRUCTURE_REDIRECT | XCB_EVENT_MASK_SUBSTRUCTURE_NOTIFY, (const char *)&active);
    if (s->tray.icon) {
        xcb_get_input_focus_reply_t *focus = xcb_get_input_focus_reply(s->xcb, xcb_get_input_focus(s->xcb), NULL);
        if (focus && focus->focus == s->tray.icon)
            xcb_set_input_focus(s->xcb, XCB_INPUT_FOCUS_PARENT, s->xwin, XCB_CURRENT_TIME);
        free(focus);
    }
    xcb_flush(s->xcb);
    return 1;
}

uint32_t blood_linux_tray(uint64_t handle, uint32_t op, uint32_t color, uint32_t background) {
    BORROW_SHELL(s, handle);
    if (!s || s->dead || s->kind != UI_SURFACE_XCB || !s->xcb || !s->xwin) return 0;
    switch (op) {
    case 0: return plasma_tray_attach(s, color, background);
    case 1: return s->tray.embedded;
    case 2: {
        uint32_t event = s->tray.activation;
        s->tray.activation = 0;
        return event;
    }
    case 3: case 4: case 5: return plasma_tray_geometry(s, op);
    default: return 0;
    }
}
