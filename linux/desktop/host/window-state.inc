static inline void bar_apply(LinuxShell *s, uint32_t state) {
    if (s->bar.state == state) return;
    s->bar.state = state;
    ui_linux_request_repaint(s);
}

static inline uint32_t bar_input_caps(LinuxShell *s, uint32_t state) {
    if (!s->wl_ptr) state &= ~BAR_MOVE;
    if (!s->wl_ptr && !s->wl_kbd) state &= ~BAR_MENU;
    return state;
}
