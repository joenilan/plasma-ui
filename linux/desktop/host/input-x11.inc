static uint32_t x11_pointer_mods(const LinuxShell *, uint16_t);
// The host uses XCB, so negotiate XI 2.2 on its existing connection.
#if __has_include(<xcb/xinput.h>)
#include <xcb/xinput.h>
UI_LINUX_DEP_LIB("xcb-xinput");

static void touch_select(LinuxShell *s) {
    const xcb_query_extension_reply_t *ext = xcb_get_extension_data(s->xcb, &xcb_input_id);
    if (!ext || !ext->present) return;
    xcb_input_xi_query_version_reply_t *v = xcb_input_xi_query_version_reply(
        s->xcb, xcb_input_xi_query_version(s->xcb, 2, 2), NULL);
    bool supported = v && v->major_version == 2 && v->minor_version >= 2;
    free(v);
    if (!supported) return;
    struct {
        xcb_input_event_mask_t mask;
        uint32_t bits;
    } events = { { XCB_INPUT_DEVICE_ALL_MASTER, 1 },
        XCB_INPUT_XI_EVENT_MASK_TOUCH_BEGIN | XCB_INPUT_XI_EVENT_MASK_TOUCH_UPDATE |
        XCB_INPUT_XI_EVENT_MASK_TOUCH_END };
    xcb_generic_error_t *err = xcb_request_check(s->xcb,
        xcb_input_xi_select_events_checked(s->xcb, s->xwin, 1, &events.mask));
    if (!err) s->touch_opcode = ext->major_opcode;
    free(err);
}

static void touch_x11(LinuxShell *s, xcb_generic_event_t *event) {
    const xcb_input_touch_begin_event_t *ev = (const void *)event;
    if (!s->touch_opcode || ev->extension != s->touch_opcode ||
        ev->event_type < XCB_INPUT_TOUCH_BEGIN || ev->event_type > XCB_INPUT_TOUCH_END ||
        ev->length < (sizeof(*ev)-sizeof(*event))/4 || ev->event != s->xwin) return;
    double scale = 65536.0 * effective_scale(s);
    double x = ev->event_x/scale, y = ev->event_y/scale;
    if (ev->event_type == XCB_INPUT_TOUCH_BEGIN)
        touch_begin(s, ev->detail, x, y, x11_pointer_mods(s, ev->mods.effective));
    else if (ev->event_type == XCB_INPUT_TOUCH_UPDATE)
        touch_move(s, ev->detail, x, y);
    else touch_end(s, ev->detail);
}
#else
static void touch_select(LinuxShell *s) { (void)s; }
static void touch_x11(LinuxShell *s, xcb_generic_event_t *ev) { (void)s; (void)ev; }
#endif
