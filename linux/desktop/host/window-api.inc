static uint32_t bar_state(LinuxShell *s) {
    if (!s || s->dead || s->is_panel || s->is_overlay || ui_shell_core_is_closing(&s->core) ||
        !ui_shell_core_is_visible(&s->core)) return 0;
    if (s->kind == UI_SURFACE_XCB && s->xcb && s->xwin) return s->bar.state;
    if (s->kind != UI_SURFACE_WAYLAND || !s->xdg_top || !s->configured) return 0;
    return bar_input_caps(s, s->bar.state);
}

uint32_t blood_linux_window_caps(uint64_t handle) {
    BORROW_SHELL(s, handle);
    return bar_state(s);
}

uint32_t blood_linux_window_request(uint64_t handle, uint32_t op, float x, float y) {
    BORROW_SHELL(s, handle);
    uint32_t need = op == BAR_RESTORE ? BAR_MAX : op == BAR_UNDECORATE ? BAR_DECORATE : op;
    const int resizing = op > BAR_RESIZE && op <= BAR_RESIZE + 10;
    if (resizing) need = BAR_RESIZE;
    uint32_t state = bar_state(s);
    if (!(state & need)) return 0;
    if (resizing && (state & (BAR_MAXIMIZED | BAR_FULL))) return 0;
    if (!isfinite(x) || !isfinite(y)) return 2;
    int result = s->kind == UI_SURFACE_XCB ? bar_x11(s, op, x, y) : bar_wayland(s, op, x, y);
    if (result == 1 && (op == BAR_MOVE || resizing)) {
        // The compositor can swallow the physical release during its grab.
        s->bar.left = false;
        s->ptr_buttons &= ~(1u << UI_BUTTON_LEFT);
        push_point(s, EV_UP, UI_BUTTON_LEFT << UI_BUTTON_SHIFT, x, y);
        ui_linux_wake(s);
    }
    return result;
}
