static void finger_down(void *data, struct wl_touch *t, uint32_t serial, uint32_t time,
                        struct wl_surface *surface, int32_t id, wl_fixed_t x, wl_fixed_t y) {
    (void)t; (void)time;
    LinuxShell *s = data;
    if (!surface || surface != s->wl_surf || !ui_shell_core_is_visible(&s->core)) return;
    wl_clip_set_serial(s, serial);
    double scale = ui_scale_of(s);
    touch_begin(s, id, wl_fixed_to_double(x)/scale, wl_fixed_to_double(y)/scale, xkb_mods(s->xkb_st));
}

static void finger_move(void *data, struct wl_touch *t, uint32_t time, int32_t id,
                        wl_fixed_t x, wl_fixed_t y) {
    (void)t; (void)time;
    double scale = ui_scale_of(data);
    touch_move(data, id, wl_fixed_to_double(x)/scale, wl_fixed_to_double(y)/scale);
}

static void finger_up(void *data, struct wl_touch *t, uint32_t serial, uint32_t time, int32_t id) {
    (void)t; (void)serial; (void)time;
    touch_end(data, id);
}

static void finger_cancel(void *data, struct wl_touch *t) {
    (void)t;
    LinuxShell *s = data;
    touch_cancel_press(s);
    s->touch.count = 0;
}

static void finger_frame(void *d, struct wl_touch *t) { (void)d; (void)t; }
static void finger_shape(void *d, struct wl_touch *t, int32_t id, wl_fixed_t a, wl_fixed_t b) {
    (void)d; (void)t; (void)id; (void)a; (void)b;
}
static void finger_angle(void *d, struct wl_touch *t, int32_t id, wl_fixed_t a) {
    (void)d; (void)t; (void)id; (void)a;
}

static void touch_seat(LinuxShell *s, struct wl_seat *seat, uint32_t caps) {
    static const struct wl_touch_listener listener = {
        .down = finger_down, .motion = finger_move, .up = finger_up, .cancel = finger_cancel,
        .frame = finger_frame, .shape = finger_shape, .orientation = finger_angle
    };
    if (!s->ignores_mouse && (caps & WL_SEAT_CAPABILITY_TOUCH)) {
        if (s->wl_touch) return;
        s->wl_touch = wl_seat_get_touch(seat);
        if (s->wl_touch) wl_touch_add_listener(s->wl_touch, &listener, s);
    } else if (s->wl_touch) {
        finger_cancel(s, s->wl_touch);
        if (s->wl_seat_ver >= 3) wl_touch_release(s->wl_touch);
        else wl_touch_destroy(s->wl_touch);
        s->wl_touch = NULL;
    }
}
