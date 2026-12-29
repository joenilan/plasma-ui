static void file_point(LinuxShell *s, wl_fixed_t x, wl_fixed_t y) {
    s->files->x = wl_fixed_to_double(x) / ui_scale_of(s);
    s->files->y = wl_fixed_to_double(y) / ui_scale_of(s);
}

static void wl_clip_dd_enter(void *d, struct wl_data_device *dev, uint32_t ser,
                             struct wl_surface *sf, wl_fixed_t x, wl_fixed_t y, struct wl_data_offer *id) {
    (void)dev;
    WlClipState *cs = d;
    LinuxShell *s = cs->owner;
    FileOffer *f = s->files;
    if (!id) return;
    bool uri = false;
    for (unsigned i = 0; i < WL_CLIP_PENDING_CAP; ++i)
        if (cs->pending_offers[i].offer == id) uri = cs->pending_offers[i].uri;
    (void)wl_clip_take_pending(cs, id, NULL, NULL, NULL);
    if (!f || f->reading || !uri || sf != s->wl_surf || f->count > FILE_QUEUE-4) {
        wl_data_offer_accept(id, ser, NULL);
        wl_data_offer_destroy(id);
        return;
    }
    if (f->offer) file_fail(s, FILE_CANCEL);
    f->offer = id;
    f->copy = cs->mgr_ver < 3;
    if (!f->copy) {
        uint32_t copy = WL_DATA_DEVICE_MANAGER_DND_ACTION_COPY;
        wl_data_offer_set_actions(id, copy, copy);
    }
    wl_data_offer_accept(id, ser, "text/uri-list");
    file_point(s, x, y);
    file_event(f, FILE_ENTER);
}

static void wl_clip_dd_leave(void *d, struct wl_data_device *dev) {
    (void)dev;
    LinuxShell *s = ((WlClipState *)d)->owner;
    if (s->files && s->files->offer && !s->files->reading) file_fail(s, FILE_LEAVE);
}

static void wl_clip_dd_motion(void *d, struct wl_data_device *dev, uint32_t tm, wl_fixed_t x, wl_fixed_t y) {
    (void)dev; (void)tm;
    LinuxShell *s = ((WlClipState *)d)->owner;
    if (!s->files || !s->files->offer || s->files->reading) return;
    file_point(s, x, y);
    file_event(s->files, FILE_MOVE);
}

static void wl_clip_dd_drop(void *d, struct wl_data_device *dev) {
    (void)dev;
    LinuxShell *s = ((WlClipState *)d)->owner;
    FileOffer *f = s->files;
    if (!f || !f->offer || f->reading) return;
    int p[2];
    if (!f->copy || pipe(p)) { file_fail(s, FILE_ERROR); return; }
    f->fd = p[0];
    if (fcntl(p[0], F_SETFL, O_NONBLOCK) || fcntl(p[0], F_SETFD, FD_CLOEXEC) ||
        fcntl(p[1], F_SETFD, FD_CLOEXEC)) {
        close(p[1]);
        file_fail(s, FILE_ERROR);
        return;
    }
    wl_data_offer_receive(f->offer, "text/uri-list", p[1]);
    close(p[1]);
    f->reading = true;
    f->deadline = mono_ns() + 3000000000ULL;
}
