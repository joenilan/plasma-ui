// Simulated pointer on the private virtual compositor only. The first three
// requests of KDE's fake-input protocol suffice, even on older KWin.
#include <wayland-client.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const struct wl_message requests[] = {
    {"authenticate", "ss", NULL}, {"pointer_motion", "ff", NULL}, {"button", "uu", NULL}
};
static const struct wl_interface input = {"org_kde_kwin_fake_input", 1, 3, requests, 0, NULL};
static struct wl_proxy *device;

static void bind_input(void *data, struct wl_registry *reg, uint32_t id, const char *name, uint32_t version) {
    (void)data; (void)version;
    if (!strcmp(name, input.name)) device = wl_registry_bind(reg, id, &input, 1);
}

static void removed(void *data, struct wl_registry *reg, uint32_t id) {
    (void)data; (void)reg; (void)id;
}

int main(int argc, char **argv) {
    if (argc != 4 || !getenv("PRIVATE_WINDOW") || !getenv("WAYLAND_DISPLAY") ||
        strcmp(getenv("WAYLAND_DISPLAY"), "private-window")) return 1;
    struct wl_display *d = wl_display_connect(NULL);
    if (!d) return 2;
    struct wl_registry *reg = wl_display_get_registry(d);
    const struct wl_registry_listener listener = {bind_input, removed};
    wl_registry_add_listener(reg, &listener, NULL);
    if (wl_display_roundtrip(d) < 0 || !device) return 3;
    wl_proxy_marshal(device, 0, "Window probe", "Private KWin test");
    wl_proxy_marshal(device, 1, wl_fixed_from_int(-2000), wl_fixed_from_int(-2000));
    wl_display_roundtrip(d);
    usleep(110000);
    wl_proxy_marshal(device, 1, wl_fixed_from_int(atoi(argv[1])-1), wl_fixed_from_int(atoi(argv[2])));
    wl_display_roundtrip(d);
    usleep(110000);
    if (!strcmp(argv[3], "hold")) { sleep(45); return 0; }
    // Send a motion inside the window after crossing into Xwayland.
    wl_proxy_marshal(device, 1, wl_fixed_from_int(1), wl_fixed_from_int(0));
    wl_display_roundtrip(d);
    usleep(80000);
    unsigned button = !strcmp(argv[3], "menu") ? 0x111u : 0x110u;
    wl_proxy_marshal(device, 2, button, 1u);
    wl_display_roundtrip(d);
    usleep(550000);
    if (!strcmp(argv[3], "drag")) {
        for (int i = 0; i < 6; ++i) {
            wl_proxy_marshal(device, 1, wl_fixed_from_int(14), wl_fixed_from_int(2));
            wl_display_roundtrip(d);
            usleep(150000);
        }
    }
    wl_proxy_marshal(device, 2, button, 0u);
    return wl_display_roundtrip(d) < 0;
}
