// Optional freedesktop action delivery. One pending notification per
// window thread. A missing provider never opens another desktop service.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#if __has_include(<systemd/sd-bus.h>)
#include <dlfcn.h>
#include <systemd/sd-bus.h>

#define API(X) X(open_user) X(flush_close_unref) X(match_signal) X(call_method_async) \
    X(process) X(message_read) X(message_is_method_error)
#define DECL(name) __typeof__(&sd_bus_##name) name;
static _Thread_local struct {
    void *library;
    sd_bus *bus;
    API(DECL)
    uint32_t id, result;
} delivery;
#undef DECL
static const char name[] = "org.freedesktop.Notifications";
static const char path[] = "/org/freedesktop/Notifications";

static int sent(sd_bus_message *m, void *unused, sd_bus_error *error) {
    (void)unused; (void)error;
    if (delivery.message_is_method_error(m, NULL) || delivery.message_read(m, "u", &delivery.id) <= 0 || !delivery.id)
        delivery.result = 3;
    return 0;
}

static int acted(sd_bus_message *m, void *unused, sd_bus_error *error) {
    (void)unused; (void)error;
    uint32_t id;
    const char *action;
    if (delivery.id && delivery.message_read(m, "us", &id, &action) > 0 &&
        id == delivery.id && !strcmp(action, "default")) delivery.result = 1;
    return 0;
}

static int closed(sd_bus_message *m, void *unused, sd_bus_error *error) {
    (void)unused; (void)error;
    uint32_t id, reason;
    if (delivery.id && delivery.message_read(m, "uu", &id, &reason) > 0 &&
        id == delivery.id && !delivery.result) delivery.result = 2;
    return 0;
}

static void finish(void) {
    if (delivery.bus) delivery.flush_close_unref(delivery.bus);
    if (delivery.library) dlclose(delivery.library);
    memset(&delivery, 0, sizeof delivery);
}

static int start(const char *summary, int quiet) {
    delivery.library = dlopen("libsystemd.so.0", RTLD_NOW | RTLD_LOCAL);
    if (!delivery.library) return 0;
#define RESOLVE(symbol) do { \
    delivery.symbol = (__typeof__(delivery.symbol))dlsym(delivery.library, "sd_bus_" #symbol); \
    if (!delivery.symbol) return 0; \
} while (0);
    API(RESOLVE)
#undef RESOLVE
    if (delivery.open_user(&delivery.bus) < 0 ||
        delivery.match_signal(delivery.bus, NULL, name, path, name, "ActionInvoked", acted, NULL) < 0 ||
        delivery.match_signal(delivery.bus, NULL, name, path, name, "NotificationClosed", closed, NULL) < 0)
        return 0;
    return delivery.call_method_async(delivery.bus, NULL, name, path, name, "Notify", sent, NULL,
        "susssasa{sv}i", "Plasma UI for Blood", 0u, "", summary, "", (size_t)2, "default", "Open",
        (size_t)1, "suppress-sound", "b", quiet, 10000) >= 0;
}
#endif

uint32_t plasma_desktop_alert(uint32_t op, const uint8_t *text, uint64_t len, uint32_t quiet) {
#if __has_include(<systemd/sd-bus.h>)
    if (op == 0) {
        if (delivery.bus || !text || !len || len > 1024 || memchr(text, 0, len)) return 0;
        char summary[1025];
        memcpy(summary, text, len);
        summary[len] = 0;
        if (start(summary, quiet != 0)) return 1;
        finish();
    } else if (op == 1 && delivery.bus) {
        for (int i = 0; i < 16 && !delivery.result; ++i) {
            int rc = delivery.process(delivery.bus, NULL);
            if (rc < 0) delivery.result = 3;
            if (rc <= 0) break;
        }
        uint32_t result = delivery.result;
        if (result) finish();
        return result;
    } else if (op == 2) {
        if (delivery.bus && delivery.id)
            delivery.call_method_async(delivery.bus, NULL, name, path, name, "CloseNotification",
                                       NULL, NULL, "u", delivery.id);
        finish();
    }
#else
    (void)op; (void)text; (void)len; (void)quiet;
#endif
    return 0;
}
