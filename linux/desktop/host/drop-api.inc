// Deliver through the same poll as window input, including when the only
// thing that woke it was EOF or the absolute transfer deadline.
static uint64_t file_wakes(LinuxShell *s, HostEvent *out, uint64_t cap) {
    FileOffer *f = s->files;
    if (f->deadline && mono_ns() >= f->deadline) file_fail(s, FILE_ERROR);
    while (f->fd >= 0) {
        ssize_t n = read(f->fd, f->bytes + f->len, sizeof(f->bytes) - f->len);
        if (n < 0 && (errno == EINTR || errno == EAGAIN)) break;
        if (n == 0) { file_complete(s); break; }
        if (n < 0 || (f->len += (size_t)n) > FILE_LIMIT) { file_fail(s, FILE_ERROR); break; }
    }
    uint64_t n = 0;
    while (n < cap && f->sent < f->count) {
        out[n++] = (HostEvent){ .kind = 0x504446, .t_ns = mono_ns() };
        f->sent++;
    }
    return n;
}

uint32_t blood_linux_drop_ready(uint64_t host) {
    BORROW_SHELL(s, host);
    if (!s || s->dead) return 0;
    if (s->files) return 1;
    if (s->kind == UI_SURFACE_WAYLAND) {
        WlClipState *cs = wl_clip_find(s);
        if (!cs || !cs->dev) return 0;
    } else if (s->kind != UI_SURFACE_XCB) return 0;
    FileOffer *f = calloc(1, sizeof(*f));
    if (!f) return 0;
    f->fd = -1;
    if (s->kind == UI_SURFACE_XCB && !file_x_init(s, f)) { free(f); return 0; }
    s->files = f;
    return 1;
}

uint32_t blood_linux_drop_next(uint64_t host, float *xy, uint64_t cap) {
    BORROW_SHELL(s, host);
    FileOffer *f = s ? s->files : NULL;
    if (!f || !f->sent || !xy || cap < 2) return 0;
    FileEvent e = f->events[0];
    xy[0] = e.x;
    xy[1] = e.y;
    f->sent--;
    f->count--;
    memmove(f->events, f->events + 1, f->count * sizeof(e));
    return e.kind;
}

uint64_t blood_linux_drop_read(uint64_t host, uint8_t *out, uint64_t cap) {
    BORROW_SHELL(s, host);
    FileOffer *f = s ? s->files : NULL;
    if (!f || !f->delivered || !out || cap < f->len) return 0;
    memcpy(out, f->bytes, f->len);
    return f->len;
}

void blood_linux_drop_finish(uint64_t host, uint32_t ok) {
    BORROW_SHELL(s, host);
    if (s && s->files && s->files->delivered) file_end(s, ok != 0);
}
