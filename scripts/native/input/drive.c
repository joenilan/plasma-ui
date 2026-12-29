// Use only inside check's private virtual session.
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wayland-client.h>
#include <X11/extensions/XTest.h>
#include <X11/keysym.h>

static struct wl_proxy *fake;
static const struct wl_message requests[] = {
    {"authenticate","ss",NULL}, {"pointer_motion","ff",NULL},
    {"button","uu",NULL}, {"axis","uf",NULL},
    {"touch_down","uff",NULL}, {"touch_motion","uff",NULL},
    {"touch_up","u",NULL}, {"touch_cancel","",NULL}, {"touch_frame","",NULL},
    {"pointer_motion_absolute","ff",NULL}, {"keyboard_key","uu",NULL}
};
static const struct wl_interface iface = {"org_kde_kwin_fake_input",4,11,requests,0,NULL};
static void bind_fake(void *data, struct wl_registry *r, unsigned id, const char *name, unsigned v) {
    if (!strcmp(name,iface.name) && v >= 4) fake = wl_registry_bind(r,id,&iface,4);
}
static void removed(void *d, struct wl_registry *r, unsigned id) {}

int main(void) {
    assert(getenv("PLASMA_PRIVATE_INPUT"));
    Display *x = NULL;
    struct wl_display *d = NULL;
    if (getenv("WAYLAND_DISPLAY")) {
        assert(!strcmp(getenv("WAYLAND_DISPLAY"),"private-input"));
        d = wl_display_connect(NULL);
        assert(d);
        struct wl_registry *r = wl_display_get_registry(d);
        static const struct wl_registry_listener listener = {bind_fake,removed};
        wl_registry_add_listener(r,&listener,NULL);
        assert(wl_display_roundtrip(d) >= 0 && fake);
        wl_proxy_marshal(fake,0,"Plasma","private input test");
        assert(wl_display_roundtrip(d) >= 0);
    } else {
        x = XOpenDisplay(NULL);
        assert(x);
    }
    int op, id, a, b;
    while (scanf("%d%d%d%d",&op,&id,&a,&b)==4) {
        if (x) {
            if (op == 10) XTestFakeKeyEvent(x,XKeysymToKeycode(x,id==127?XK_Menu:XK_Escape),a,0);
            if (op == 2) XTestFakeButtonEvent(x,1,a,0);
            if (op == 9) XTestFakeMotionEvent(x,0,a,b,0);
            XSync(x,False);
        } else {
            if (op == 10) wl_proxy_marshal(fake,op,id,a);
            if (op == 4 || op == 5) wl_proxy_marshal(fake,op,id,wl_fixed_from_int(a),wl_fixed_from_int(b));
            if (op == 6) wl_proxy_marshal(fake,op,id);
            if (op == 7) wl_proxy_marshal(fake,op);
            if (op != 10) wl_proxy_marshal(fake,8);
            assert(wl_display_roundtrip(d) >= 0);
        }
        puts("ok");
        fflush(stdout);
    }
}
