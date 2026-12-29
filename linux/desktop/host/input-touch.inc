// One pointer per window. Drain all contacts after a second finger or hold.
static inline void touch_cancel_press(LinuxShell *s) {
    s->touch.deadline = 0;
    if (!s->touch.pressed) return;
    s->touch.pressed = false;
    ui_linux_push(s, (HostEvent){ .kind = 0x504C0001u, .t_ns = mono_ns() });
}

static inline void touch_begin(LinuxShell *s, uint32_t id, double x, double y, uint32_t mods) {
    if (++s->touch.count != 1) {
        touch_cancel_press(s);
        return;
    }
    s->touch.id = id;
    s->touch.start_x = s->touch.x = x;
    s->touch.start_y = s->touch.y = y;
    s->touch.mods = mods;
    s->touch.pressed = true;
    s->touch.deadline = mono_ns() + 500000000ull;
    push_point(s, EV_MOVE, mods, x, y);
    push_point(s, EV_DOWN, mods, x, y);
}

static inline void touch_move(LinuxShell *s, uint32_t id, double x, double y) {
    if (!s->touch.pressed || s->touch.id != id) return;
    double dx = x - s->touch.start_x, dy = y - s->touch.start_y;
    if (s->touch.deadline && dx*dx + dy*dy > 64.0) s->touch.deadline = 0;
    s->touch.x = x;
    s->touch.y = y;
    push_point(s, EV_MOVE, s->touch.mods, x, y);
}

static inline void touch_end(LinuxShell *s, uint32_t id) {
    if (s->touch.count) --s->touch.count;
    if (!s->touch.pressed || s->touch.id != id) return;
    s->touch.deadline = 0;
    s->touch.pressed = false;
    push_point(s, EV_UP, s->touch.mods, s->touch.x, s->touch.y);
}

static inline void touch_due(LinuxShell *s, uint64_t now) {
    if (!s->touch.deadline || now < s->touch.deadline) return;
    touch_cancel_press(s);
    uint32_t mods = s->touch.mods | (UI_BUTTON_RIGHT << UI_BUTTON_SHIFT);
    push_point(s, EV_DOWN, mods, s->touch.start_x, s->touch.start_y);
    push_point(s, EV_UP, mods, s->touch.start_x, s->touch.start_y);
}
