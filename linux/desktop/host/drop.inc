// Window thread only. The URI list remains borrowed until the app replies.
// One bounded queue per opted-in window, with room reserved for termination.
enum { FILE_ENTER=1, FILE_MOVE, FILE_LEAVE, FILE_DATA, FILE_CANCEL, FILE_ERROR };
enum { FILE_LIMIT=65536, FILE_QUEUE=64 };
typedef struct { uint32_t kind; float x, y; } FileEvent;
typedef struct FileOffer {
    FileEvent events[FILE_QUEUE];
    unsigned count, sent;
    float x, y;
    uint8_t bytes[FILE_LIMIT+1];
    size_t len;
    bool reading, delivered, copy, uri, incr;
    uint64_t deadline;
    int fd;
    struct wl_data_offer *offer;
    xcb_window_t source;
    uint32_t version, old_mask;
    xcb_atom_t enter, position, status, leave, drop, finished, selection,
               types, mime, action, prop, incremental;
} FileOffer;

static void file_event(FileOffer *f, uint32_t kind) {
    if (f->count >= FILE_QUEUE-1 && kind == FILE_MOVE) {
        if (f->count && f->events[f->count-1].kind == FILE_MOVE)
            f->events[f->count-1] = (FileEvent){kind, f->x, f->y};
        return;
    }
    if (f->count < FILE_QUEUE) f->events[f->count++] = (FileEvent){kind, f->x, f->y};
}

static void file_x_end(LinuxShell *s, bool ok);

static void file_end(LinuxShell *s, bool ok) {
    FileOffer *f = s->files;
    if (f->source) file_x_end(s, ok);
    if (f->offer) {
        if (ok && f->copy && wl_data_offer_get_version(f->offer) >= 3)
            wl_data_offer_finish(f->offer);
        wl_data_offer_destroy(f->offer);
        (void)wl_display_flush(s->wl_dpy);
        f->offer = NULL;
    }
    if (f->fd >= 0) close(f->fd);
    f->fd = -1;
    f->source = 0;
    f->len = f->deadline = 0;
    f->copy = f->reading = f->delivered = f->incr = f->uri = false;
}

static void file_fail(LinuxShell *s, uint32_t kind) {
    FileOffer *f = s->files;
    if (f->delivered && f->count && f->events[f->count-1].kind == FILE_DATA) {
        f->events[f->count-1].kind = kind;
        file_end(s, false);
        return;
    }
    file_end(s, false);
    file_event(s->files, kind);
}

static void file_complete(LinuxShell *s) {
    FileOffer *f = s->files;
    if (!f->len || f->len > FILE_LIMIT) { file_fail(s, FILE_ERROR); return; }
    if (f->fd >= 0) close(f->fd);
    f->fd = -1;
    f->delivered = true;
    file_event(f, FILE_DATA);
}
