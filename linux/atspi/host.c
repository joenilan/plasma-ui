// Optional Linux adapter. All ATK and tree operations run on the thread
// owning the default GLib context. Blood keeps its own display event loop.
#include "tree.h"
#include <gio/gio.h>
#include <sys/epoll.h>
#include <unistd.h>
#include <errno.h>

typedef struct Slot {
    uint64_t host;
    char *title;
    Tree *tree;
    struct Slot *next;
} Slot;

static struct {
    Slot *slots;
    int poll_fd;
    GPollFD *sources;
    gint capacity, count;
    GDBusConnection *monitor;
    guint registry, service, retry, delay;
    gboolean online;
    char *app_name;
} bridge = {.poll_fd = -1};
static guint generation;

static Slot *find_slot(uint64_t host) {
    for (Slot *s=bridge.slots; s; s=s->next) if (s->host == host) return s;
    return NULL;
}

// The ATK bridge caches object paths on the old bus. Reusing even the root
// after reconnect leaves readers with stale children. Rebuild on the next
// publish, even if the Blood scene is idle and produced no diff.
static void disconnect_tree(void) {
    if (!root) return;
    for (Slot *s=bridge.slots; s; s=s->next) {
        destroy_tree(s->tree);
        s->tree = NULL;
    }
    atk_bridge_adaptor_cleanup();
    g_clear_object(&root);
}

static void drop_monitor(void) {
    ++generation;
    if (bridge.retry) { g_source_remove(bridge.retry); bridge.retry = 0; }
    if (bridge.registry) { g_bus_unwatch_name(bridge.registry); bridge.registry = 0; }
    if (bridge.monitor) {
        g_dbus_connection_close(bridge.monitor, NULL, NULL, NULL);
        g_clear_object(&bridge.monitor);
    }
    bridge.online = FALSE;
}

static gboolean discover(gpointer data);
static void retry_later(void) {
    drop_monitor();
    bridge.retry = g_timeout_add(bridge.delay, discover, NULL);
    bridge.delay = MIN(30000u, bridge.delay*2);
}

static void lost(GDBusConnection *bus, gboolean remote, GError *error, gpointer data) {
    (void)remote; (void)error;
    if (bus == bridge.monitor && GPOINTER_TO_UINT(data) == generation) retry_later();
}

static void available(GDBusConnection *bus, const char *name, const char *owner, gpointer data) {
    (void)name; (void)owner;
    if (bus == bridge.monitor && GPOINTER_TO_UINT(data) == generation) {
        bridge.online = TRUE;
        bridge.delay = 250;
    }
}

static void unavailable(GDBusConnection *bus, const char *name, gpointer data) {
    (void)name;
    if (bus == bridge.monitor && GPOINTER_TO_UINT(data) == generation) bridge.online = FALSE;
}

static void connected(GObject *source, GAsyncResult *result, gpointer data) {
    (void)source;
    GDBusConnection *bus = g_dbus_connection_new_for_address_finish(result, NULL);
    if (GPOINTER_TO_UINT(data) != generation) { g_clear_object(&bus); return; }
    if (!bus || g_dbus_connection_is_closed(bus)) {
        g_clear_object(&bus);
        retry_later();
        return;
    }
    bridge.monitor = bus;
    g_dbus_connection_set_exit_on_close(bus, FALSE);
    g_signal_connect(bus, "closed", G_CALLBACK(lost), data);
    bridge.registry = g_bus_watch_name_on_connection(bus, "org.a11y.atspi.Registry",
        G_BUS_NAME_WATCHER_FLAGS_AUTO_START, available, unavailable, data, NULL);
}

static void connect_address(const char *address) {
    if (!address || !g_dbus_is_address(address)) return;
    g_dbus_connection_new_for_address(address, G_DBUS_CONNECTION_FLAGS_AUTHENTICATION_CLIENT |
        G_DBUS_CONNECTION_FLAGS_MESSAGE_BUS_CONNECTION, NULL, NULL, connected, GUINT_TO_POINTER(generation));
}

static void address_reply(GObject *source, GAsyncResult *result, gpointer data) {
    GVariant *reply = g_dbus_connection_call_finish(G_DBUS_CONNECTION(source), result, NULL);
    if (GPOINTER_TO_UINT(data) == generation) {
        if (reply) {
            const char *address;
            g_variant_get(reply, "(&s)", &address);
            connect_address(address);
        } else retry_later();
    }
    if (reply) g_variant_unref(reply);
}

static void address_ready(GDBusConnection *bus, const char *name, const char *owner, gpointer data) {
    (void)name; (void)data;
    drop_monitor();
    g_dbus_connection_call(bus, owner, "/org/a11y/bus", "org.a11y.Bus", "GetAddress",
        NULL, G_VARIANT_TYPE("(s)"), G_DBUS_CALL_FLAGS_NONE, 2000, NULL,
        address_reply, GUINT_TO_POINTER(generation));
}

static void address_lost(GDBusConnection *bus, const char *name, gpointer data) {
    (void)bus; (void)name; (void)data;
    drop_monitor();
}

static gboolean discover(gpointer data) {
    (void)data;
    bridge.retry = 0;
    const char *address = g_getenv("AT_SPI_BUS_ADDRESS");
    if (address && *address) connect_address(address);
    else {
        if (bridge.service) g_bus_unwatch_name(bridge.service);
        bridge.service = g_bus_watch_name(G_BUS_TYPE_SESSION, "org.a11y.Bus",
            G_BUS_NAME_WATCHER_FLAGS_AUTO_START, address_ready, address_lost, NULL, NULL);
    }
    return G_SOURCE_REMOVE;
}

int32_t plasma_atspi_open(uint64_t host, const uint8_t *app, uint64_t app_len,
                          const uint8_t *title, uint64_t title_len) {
    if (!host || find_slot(host) || !app_len || !title_len || app_len > G_MAXINT ||
        title_len > G_MAXINT || !g_utf8_validate((const char *)app,app_len,NULL) ||
        !g_utf8_validate((const char *)title,title_len,NULL)) return -1;
    if (!bridge.slots) {
        if (!g_getenv("AT_SPI_BUS_ADDRESS") && !g_getenv("DBUS_SESSION_BUS_ADDRESS")) return -1;
        // GLib wakes its owner when sources are added by the D-Bus thread.
        // Keep ownership across Blood's blocking poll until the last close.
        if (!g_main_context_acquire(NULL)) return -1;
        bridge.poll_fd = epoll_create1(EPOLL_CLOEXEC);
        if (bridge.poll_fd < 0) { g_main_context_release(NULL); return -1; }
        bridge.delay = 250;
        bridge.app_name = g_strndup((const char *)app,app_len);
        discover(NULL);
    }
    Slot *slot = g_new0(Slot,1);
    slot->host = host;
    slot->title = g_strndup((const char *)title,title_len);
    slot->next = bridge.slots;
    bridge.slots = slot;
    return bridge.poll_fd;
}

void plasma_atspi_close(uint64_t host) {
    Slot **link = &bridge.slots;
    while (*link && (*link)->host != host) link = &(*link)->next;
    if (!*link) return;
    Slot *slot = *link;
    *link = slot->next;
    destroy_tree(slot->tree);
    g_free(slot->title);
    g_free(slot);
    if (bridge.slots) return;
    disconnect_tree();
    drop_monitor();
    if (bridge.service) { g_bus_unwatch_name(bridge.service); bridge.service = 0; }
    close(bridge.poll_fd);
    bridge.poll_fd = -1;
    g_clear_pointer(&bridge.sources,g_free);
    g_clear_pointer(&bridge.app_name,g_free);
    bridge.capacity = bridge.count = 0;
    g_main_context_release(NULL);
}

// A single one-shot Blood fd watch multiplexes the GLib sources, including
// pending writes. Only a GLib deadline may shorten the application's wait.
int32_t plasma_atspi_wait(void) {
    if (bridge.poll_fd < 0) return -1;
    GMainContext *ctx = g_main_context_default();
    if (!g_main_context_is_owner(ctx)) return -2;
    for (int i=0;i<bridge.count;++i)
        epoll_ctl(bridge.poll_fd, EPOLL_CTL_DEL, bridge.sources[i].fd, NULL);
    gint priority, ms;
    gboolean ready = g_main_context_prepare(ctx,&priority);
    for (;;) {
        bridge.count = g_main_context_query(ctx, priority, &ms, bridge.sources, bridge.capacity);
        if (bridge.count <= bridge.capacity) break;
        bridge.capacity = bridge.count;
        bridge.sources = g_renew(GPollFD, bridge.sources, bridge.capacity);
    }
    int result = ready ? 0 : ms;
    for (int i=0; i<bridge.count; ++i) {
        GPollFD p = bridge.sources[i];
        if (p.fd < 0 || !p.events) continue;
        struct epoll_event ev = {.events = p.events, .data.fd = p.fd};
        if (epoll_ctl(bridge.poll_fd, EPOLL_CTL_ADD, p.fd, &ev) < 0 && errno != EEXIST) {
            result = -2;
            break;
        }
    }
    return result;
}

void plasma_atspi_pump(void) {
    if (!bridge.slots) return;
    for (int i=0; i<32 && g_main_context_iteration(NULL,FALSE); ++i)
        if (!bridge.online) disconnect_tree();
    if (!bridge.online) disconnect_tree();
    else if (!root && !start_bridge(bridge.app_name)) retry_later();
}

// 0 = offline, 1 = live, 2 = a new frame needs a full snapshot.
uint32_t plasma_atspi_frame(uint64_t host) {
    Slot *s = find_slot(host);
    if (!s || !root) return 0;
    if (s->tree) return 1;
    s->tree = create_tree(host, s->title);
    return 2;
}

void plasma_atspi_viewport(uint64_t host,float x,float y,float w,float h,float scale,uint32_t known) {
    Slot *s = find_slot(host);
    if (s && s->tree) set_viewport(s->tree,x,y,w,h,scale,known != 0);
}

void plasma_atspi_active(uint64_t host, uint32_t active) {
    Slot *s = find_slot(host);
    if (s && s->tree) set_active(s->tree,active != 0);
}

void plasma_atspi_update(uint64_t host,const UiA11yNode *nodes,uint64_t count,
                         const uint64_t *removed,uint64_t nremoved,const uint8_t *bytes,uint64_t len,
                         const uint64_t *notes,uint64_t nnotes,uint64_t focus,uint32_t changed) {
    Slot *s = find_slot(host);
    if (!s || !s->tree || count != nnotes) return;
    s->tree->notes = notes;
    update_tree(s->tree,nodes,count,removed,nremoved,bytes,len,focus,changed != 0);
    s->tree->notes = NULL;
}

void plasma_atspi_selection(uint64_t host,uint64_t id,uint32_t anchor,uint32_t caret) {
    Slot *s = find_slot(host);
    if (s && s->tree) set_selection(s->tree,id,anchor,caret);
}

uint32_t plasma_atspi_announce(uint64_t host,const uint8_t *bytes,uint64_t len,uint32_t polite) {
    Slot *s = find_slot(host);
    return s && s->tree && announce(s->tree,bytes,len,polite != 0);
}

uint64_t plasma_atspi_take(uint64_t host, double *out, uint64_t count) {
    Slot *s = find_slot(host);
    return s && count ? take_value(s->tree, out) : 0;
}
