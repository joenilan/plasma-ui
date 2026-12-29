#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <wayland-client.h>
#include "fake-input-client.h"

static struct org_kde_kwin_fake_input *input;
static void found(void *d, struct wl_registry *r, uint32_t name, const char *iface, uint32_t version) {
    (void)d;
    if (!strcmp(iface, org_kde_kwin_fake_input_interface.name) && version >= 4)
        input = wl_registry_bind(r, name, &org_kde_kwin_fake_input_interface, 4);
}
static void lost(void *d, struct wl_registry *r, uint32_t name) { (void)d; (void)r; (void)name; }

int main(void) {
    if (!getenv("PLASMA_PRIVATE_DROP") || !getenv("WAYLAND_DISPLAY") ||
        strcmp(getenv("WAYLAND_DISPLAY"),"private-drop")) return 1;
    struct wl_display *d = wl_display_connect(NULL);
    if (!d) return 2;
    static const struct wl_registry_listener listener = { found, lost };
    wl_registry_add_listener(wl_display_get_registry(d), &listener, NULL);
    wl_display_roundtrip(d);
    if (!input) return 3;
    org_kde_kwin_fake_input_authenticate(input, "plasma-ui", "private drop test");
    wl_display_roundtrip(d);
    for (int x = 100; x <= 600; x += 25) {
        org_kde_kwin_fake_input_pointer_motion_absolute(input, wl_fixed_from_int(x), wl_fixed_from_int(40));
        wl_display_roundtrip(d);
        usleep(40000);
        if (x == 100 || x == 600) {
            org_kde_kwin_fake_input_button(input, 272, x == 100);
            wl_display_roundtrip(d);
            usleep(100000);
        }
    }
    wl_display_disconnect(d);
}
