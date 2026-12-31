// ATK objects for the stock Blood 0.0.28 WindowHost ABI. The application
// owns the GLib loop and each exported frame. No SDK symbols are replaced.
#include "ui_host_abi.h"
#include <math.h>
#include <atk/atk.h>
#include <atk-bridge.h>

_Static_assert(sizeof(UiA11yNode) == 64, "Check the locked Blood ABI");
typedef struct Tree Tree;

typedef struct {
    AtkObject parent;
    GPtrArray *children;  // borrowed, the node table owns each entry
    AtkStateSet *states;
    uint64_t id, parent_id, host;
    Tree *tree;
    bool pending;
    double proposal;
    gchar *name;
    GHashTable *live;  // borrowed until retirement
    uint64_t described_by, label_for, labelled_by;
    uint64_t panel_of, panel;  // a tab panel names its tab, the tab finds its panel
    bool folded;  // a layout wrapper in a tab list or menu, left out of the exposed tree
    float dx, dy;  // where the wrappers around this node sat
    float x, y, w, h, scale;
    bool screen_origin, alert, busy_label, busy;
    uint32_t row, column;  // a table keeps its row and column counts here
    uint64_t header_of;
    bool full_text, unnamed;
    guint next_child;
    AtkRectangle last_rect;
} PlasmaNode;
typedef AtkObjectClass PlasmaNodeClass;
static void component_iface(AtkComponentIface *iface);
G_DEFINE_TYPE_WITH_CODE(PlasmaNode, plasma_node, ATK_TYPE_OBJECT,
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_COMPONENT, component_iface))
#include "component.h"

#include "entry.h"
#include "slider.h"
#include "table.h"

// Only actionable nodes expose the Action interface. The callback queues a
// real Blood input. It never calls the gallery update function directly.
typedef struct { PlasmaNode parent; } PlasmaAction;
typedef PlasmaNodeClass PlasmaActionClass;
static void action_iface(AtkActionIface *iface);
G_DEFINE_TYPE_WITH_CODE(PlasmaAction, plasma_action, plasma_node_get_type(),
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_ACTION, action_iface))
static void plasma_action_init(PlasmaAction *node) { (void)node; }
static void plasma_action_class_init(PlasmaActionClass *cls) { (void)cls; }

static bool pressable(AtkRole role) {
    return role == ATK_ROLE_PUSH_BUTTON || role == ATK_ROLE_TOGGLE_BUTTON || role == ATK_ROLE_LINK ||
        role == ATK_ROLE_CHECK_BOX || role == ATK_ROLE_RADIO_BUTTON || role == ATK_ROLE_PAGE_TAB ||
        role == ATK_ROLE_MENU_ITEM || role == ATK_ROLE_CHECK_MENU_ITEM || role == ATK_ROLE_RADIO_MENU_ITEM;
}

// A calendar day is a table cell that can be pressed.
static gint action_count(AtkAction *action) {
    PlasmaNode *n = (PlasmaNode *)action;
    return n->host && n->id && (pressable(atk_object_get_role(ATK_OBJECT(n))) ||
         G_TYPE_CHECK_INSTANCE_TYPE(n, plasma_day_get_type())) &&
        atk_state_set_contains_state(n->states, ATK_STATE_ENABLED) &&
        !atk_state_set_contains_state(n->states, ATK_STATE_DEFUNCT);
}

static const gchar *action_name(AtkAction *action, gint i) {
    return i == 0 && action_count(action) ? "click" : NULL;
}

static gboolean activate(AtkAction *action, gint i) {
    if (i != 0 || !action_count(action)) return FALSE;
    PlasmaNode *n = (PlasmaNode *)action;
    return blood_ui_post_event(n->host, UI_EV_A11Y_ACTION, UI_A11Y_ACT_PRESS,
        (int32_t)(uint32_t)n->id, (int32_t)(n->id >> 32)) == 1;
}

static void action_iface(AtkActionIface *iface) {
    iface->get_n_actions = action_count;
    iface->get_name = action_name;
    iface->get_localized_name = action_name;
    iface->do_action = activate;
}

static gint child_count(AtkObject *obj) {
    return (gint)((PlasmaNode *)obj)->children->len;
}

static AtkObject *child_ref(AtkObject *obj, gint index) {
    GPtrArray *items = ((PlasmaNode *)obj)->children;
    return index >= 0 && (guint)index < items->len ? g_object_ref(items->pdata[index]) : NULL;
}

static gint child_index(AtkObject *obj) {
    PlasmaNode *parent = (PlasmaNode *)atk_object_get_parent(obj);
    guint i;
    return parent && g_ptr_array_find(parent->children, obj, &i) ? (gint)i : -1;
}

static AtkStateSet *state_ref(AtkObject *obj) {
    return g_object_ref(((PlasmaNode *)obj)->states);
}

static const gchar *node_name(AtkObject *obj) { return ((PlasmaNode *)obj)->name; }

static AtkRelationSet *relations(AtkObject *obj) {
    PlasmaNode *n = (PlasmaNode *)obj;
    AtkRelationSet *set = atk_relation_set_new();
    if (n->live && n->described_by) {
        AtkObject *note = g_hash_table_lookup(n->live, &n->described_by);
        if (note) atk_relation_set_add_relation_by_type(set, ATK_RELATION_DESCRIBED_BY, note);
    }
    if (n->live && n->label_for) {
        AtkObject *control = g_hash_table_lookup(n->live, &n->label_for);
        if (control) atk_relation_set_add_relation_by_type(set, ATK_RELATION_LABEL_FOR, control);
    }
    if (n->live && n->labelled_by) {
        AtkObject *label = g_hash_table_lookup(n->live, &n->labelled_by);
        if (label) atk_relation_set_add_relation_by_type(set, ATK_RELATION_LABELLED_BY, label);
    }
    if (n->live && n->panel_of) {
        AtkObject *tab = g_hash_table_lookup(n->live, &n->panel_of);
        if (tab) atk_relation_set_add_relation_by_type(set, ATK_RELATION_CONTROLLED_BY, tab);
    }
    if (n->live && n->panel) {
        AtkObject *panel = g_hash_table_lookup(n->live, &n->panel);
        if (panel) atk_relation_set_add_relation_by_type(set, ATK_RELATION_CONTROLLER_FOR, panel);
    }
    return set;
}

static void dispose_node(GObject *obj) {
    PlasmaNode *node = (PlasmaNode *)obj;
    g_free(node->name);
    g_ptr_array_unref(node->children);
    g_object_unref(node->states);
    G_OBJECT_CLASS(plasma_node_parent_class)->finalize(obj);
}

static void plasma_node_class_init(PlasmaNodeClass *cls) {
    cls->get_name = node_name;
    cls->ref_relation_set = relations;
    cls->get_n_children = child_count;
    cls->ref_child = child_ref;
    cls->get_index_in_parent = child_index;
    cls->ref_state_set = state_ref;
    G_OBJECT_CLASS(cls)->finalize = dispose_node;
}

static void plasma_node_init(PlasmaNode *node) {
    node->children = g_ptr_array_new();
    node->states = atk_state_set_new();
    atk_state_set_add_state(node->states, ATK_STATE_VISIBLE);
    atk_state_set_add_state(node->states, ATK_STATE_SHOWING);
}

struct Tree {
    GHashTable *nodes;
    GPtrArray *order;  // declaration order after merging the Blood diff
    PlasmaNode *frame;
    uint64_t focus, host;
    bool active;
    guint pending;
    const uint64_t *notes;  // borrowed for the duration of one update
};


// Called synchronously inside the UI thread's GLib pump. The existing
// one-shot fd watch already woke the application for this D-Bus batch.
static bool writable_value(PlasmaNode *n) {
    AtkRole role = atk_object_get_role(ATK_OBJECT(n));
    return n->tree && n->host && n->id && n->w > 0 && n->h > 0 &&
        (role == ATK_ROLE_SLIDER || role == ATK_ROLE_SPIN_BUTTON) &&
        atk_object_get_parent(ATK_OBJECT(n)) &&
        atk_state_set_contains_state(n->states, ATK_STATE_ENABLED) &&
        !atk_state_set_contains_state(n->states, ATK_STATE_READ_ONLY);
}

static void propose_value(AtkValue *obj, double value) {
    PlasmaNode *n = (PlasmaNode *)obj;
    if (!isfinite(value) || !writable_value(n)) return;
    if (!n->pending) n->tree->pending++;
    n->pending = true;
    n->proposal = value;
}

static void cancel_value(PlasmaNode *n) {
    if (n->pending) n->tree->pending--;
    n->pending = false;
}

static inline uint64_t take_value(Tree *tree, double *value) {
    if (!tree || !tree->pending) return 0;
    for (guint i = 0; i < tree->order->len; i++) {
        PlasmaNode *n = tree->order->pdata[i];
        if (!n->pending) continue;
        cancel_value(n);
        if (!writable_value(n)) continue;
        *value = n->proposal;
        return n->id;
    }
    return 0;
}

static bool set_selection(Tree *a, uint64_t id, uint32_t anchor, uint32_t caret) {
    if (!a || !id || id != a->focus) return false;
    PlasmaNode *node = g_hash_table_lookup(a->nodes, &id);
    if (!node || !ATK_IS_TEXT(node)) return false;
    PlasmaEntry *e = (PlasmaEntry *)node;
    gsize len = strlen(e->value);
    gint start = byte_offset(e->value, len, anchor);
    gint end = byte_offset(e->value, len, caret);
    if (start < 0 || end < 0) {
        entry_select(e, -1, -1);
        return false;
    }
    entry_select(e, start, end);
    return true;
}

static PlasmaNode *root;
static AtkObject *app_root(void) { return ATK_OBJECT(root); }
static const gchar *toolkit_name(void) { return "Plasma UI for Blood"; }
static const gchar *toolkit_version(void) { return "0.4.0"; }

static GType node_type(AtkRole role) {
    if (role == ATK_ROLE_SPIN_BUTTON) return plasma_spin_get_type();
    if (role == ATK_ROLE_SLIDER) return plasma_slider_get_type();
    if (role == ATK_ROLE_FRAME) return plasma_frame_get_type();
    if (role == ATK_ROLE_TABLE) return plasma_table_get_type();
    if (role == ATK_ROLE_TABLE_CELL) return plasma_cell_get_type();
    return role == ATK_ROLE_ENTRY || role == ATK_ROLE_PASSWORD_TEXT ? plasma_entry_get_type() :
           pressable(role) ? plasma_action_get_type() : plasma_node_get_type();
}

static PlasmaNode *create_typed_node(GType type, AtkRole role, const char *name) {
    PlasmaNode *node = g_object_new(type, NULL);
    // The spin editor retains its Text interface and shares the slider queue.
    if (type == plasma_spin_get_type()) ATK_VALUE_GET_IFACE(node)->set_value = propose_value;
    atk_object_initialize(ATK_OBJECT(node), NULL);
    atk_object_set_role(ATK_OBJECT(node), role);
    node->name = g_strdup(name);
    return node;
}

static PlasmaNode *create_node(AtkRole role, const char *name) {
    return create_typed_node(node_type(role), role, name);
}

static void place(PlasmaNode *node, PlasmaNode *parent, guint pos) {
    AtkObject *obj = ATK_OBJECT(node);
    AtkObject *prev = atk_object_get_parent(obj);
    if (prev == (AtkObject *)parent && (!parent ||
        (pos < parent->children->len && parent->children->pdata[pos] == node))) return;
    if (prev) {
        int i = child_index(obj);
        g_ptr_array_remove_index(((PlasmaNode *)prev)->children, i);
        g_signal_emit_by_name(prev, "children-changed::remove", i, obj);
    }
    if (prev != (AtkObject *)parent) atk_object_set_parent(obj, (AtkObject *)parent);
    if (parent) {
        g_ptr_array_insert(parent->children, pos, node);
        g_signal_emit_by_name(parent, "children-changed::add", pos, obj);
    }
}

static void state(PlasmaNode *node, AtkStateType key, bool active) {
    gboolean changed = active ? atk_state_set_add_state(node->states, key)
                              : atk_state_set_remove_state(node->states, key);
    if (changed) atk_object_notify_state_change(ATK_OBJECT(node), key, active);
}

// Private to Bridge.publish. Never sent to the Blood window host.
#define PLASMA_TOGGLE_ROLE 254u
#define PLASMA_ALERT_ROLE 253u
#define PLASMA_BUSY_LABEL 252u
#define PLASMA_SLIDER_ROLE 251u
#define PLASMA_LINK_ROLE 250u
#define PLASMA_SEPARATOR_ROLE 249u
#define PLASMA_GROUPING_ROLE 248u
#define PLASMA_PROGRESS_ROLE 247u
#define PLASMA_PENDING_ROLE 246u
#define PLASMA_SPINNER_ROLE 245u
#define PLASMA_FIELD_STATE 244u
#define PLASMA_LABEL_FOR 243u
#define PLASMA_NUMBER 239u
#define PLASMA_TAB_ROLE 238u
#define PLASMA_TABLE 237u
#define PLASMA_TABLE_HEADER 236u
#define PLASMA_TABLE_ROW 235u
#define PLASMA_TABLE_CELL 234u
#define PLASMA_TAB_LIST 233u
#define PLASMA_TAB_PANEL 232u
#define PLASMA_MENU 231u
#define PLASMA_DAY 229u
#define PLASMA_MENU_ITEM 230u  // pad: 1 submenu, 2 check, 3 radio
static AtkRole role(uint8_t kind) {
    switch (kind) {
        case PLASMA_TAB_LIST: return ATK_ROLE_PAGE_TAB_LIST;
        // Orca reads a named panel as such, and a scroll pane as a scroll pane.
        case PLASMA_TAB_PANEL: return ATK_ROLE_PANEL;
        case PLASMA_MENU: return ATK_ROLE_MENU;
        case PLASMA_MENU_ITEM: return ATK_ROLE_MENU_ITEM;
        case PLASMA_TABLE: return ATK_ROLE_TABLE;
        case PLASMA_TABLE_HEADER: return ATK_ROLE_TABLE_COLUMN_HEADER;
        case PLASMA_TABLE_ROW: return ATK_ROLE_TABLE_ROW;
        case PLASMA_DAY:
        case PLASMA_TABLE_CELL: return ATK_ROLE_TABLE_CELL;
        // A Blood grid has no row or column counts to answer table queries.
        case UI_A11Y_ROLE_GRID: return ATK_ROLE_PANEL;
        case UI_A11Y_ROLE_SCROLL_VIEW: return ATK_ROLE_SCROLL_PANE;
        case UI_A11Y_ROLE_LIST: return ATK_ROLE_LIST;
        case UI_A11Y_ROLE_LIST_ITEM: return ATK_ROLE_LIST_ITEM;
        case UI_A11Y_ROLE_HEADING: return ATK_ROLE_HEADING;
        case PLASMA_ALERT_ROLE: return ATK_ROLE_ALERT;
        case PLASMA_BUSY_LABEL:
        case PLASMA_LABEL_FOR:
        case UI_A11Y_ROLE_LABEL: return ATK_ROLE_LABEL;
        case PLASMA_SLIDER_ROLE: return ATK_ROLE_SLIDER;
        case PLASMA_SEPARATOR_ROLE: return ATK_ROLE_SEPARATOR;
        case PLASMA_PROGRESS_ROLE:
        case PLASMA_PENDING_ROLE: return ATK_ROLE_PROGRESS_BAR;
        case PLASMA_SPINNER_ROLE: return ATK_ROLE_ANIMATION;
        case PLASMA_GROUPING_ROLE: return ATK_ROLE_GROUPING;
        case PLASMA_LINK_ROLE: return ATK_ROLE_LINK;
        case PLASMA_TOGGLE_ROLE: return ATK_ROLE_TOGGLE_BUTTON;
        case PLASMA_TAB_ROLE: return ATK_ROLE_PAGE_TAB;
        case UI_A11Y_ROLE_BUTTON: return ATK_ROLE_PUSH_BUTTON;
        case PLASMA_NUMBER: return ATK_ROLE_SPIN_BUTTON;
        case PLASMA_FIELD_STATE:
        case UI_A11Y_ROLE_TEXT_FIELD: return ATK_ROLE_ENTRY;
        case UI_A11Y_ROLE_SWITCH: return ATK_ROLE_CHECK_BOX;
        case UI_A11Y_ROLE_IMAGE: return ATK_ROLE_IMAGE;
        case UI_A11Y_ROLE_EMBED: return ATK_ROLE_EMBEDDED;
        case UI_A11Y_ROLE_RADIO_BUTTON: return ATK_ROLE_RADIO_BUTTON;
        case UI_A11Y_ROLE_DIALOG: return ATK_ROLE_DIALOG;
        default: return ATK_ROLE_PANEL;
    }
}

// Masked fields keep the entry type, so a visibility change is made in place.
static AtkRole node_role(const UiA11yNode *n) {
    if (n->role == PLASMA_MENU_ITEM && n->pad >= 2u)
        return n->pad == 2u ? ATK_ROLE_CHECK_MENU_ITEM : ATK_ROLE_RADIO_MENU_ITEM;
    return n->role == PLASMA_FIELD_STATE && (n->pad & 8u) ? ATK_ROLE_PASSWORD_TEXT : role(n->role);
}

static char *slice(const uint8_t *text, uint64_t len, uint32_t at, uint32_t size) {
    if (!text || at > len || size > len-at || size > G_MAXINT) return g_strdup("");
    return g_utf8_make_valid((const char *)text+at, size);
}

static bool start_bridge(const char *name) {
    AtkUtilClass *util = g_type_class_ref(ATK_TYPE_UTIL);
    util->get_root = app_root;
    util->get_toolkit_name = toolkit_name;
    util->get_toolkit_version = toolkit_version;
    root = create_node(ATK_ROLE_APPLICATION, name);
    const int status = atk_bridge_adaptor_init(NULL, NULL);
    g_type_class_unref(util);
    if (status != 0) g_clear_object(&root);
    return root != NULL;
}

static Tree *create_tree(uint64_t host, const char *title) {
    Tree *a = g_new0(Tree, 1);
    a->host = host;
    a->frame = create_node(ATK_ROLE_FRAME, title);
    a->frame->host = host;
    place(a->frame, root, root->children->len);
    a->order = g_ptr_array_new();
    a->nodes = g_hash_table_new_full(g_int64_hash, g_int64_equal, NULL, g_object_unref);
    g_signal_emit_by_name(a->frame, "create");
    return a;
}

static void publish_rect(PlasmaNode *node) {
    AtkRectangle r = rect(node, ATK_XY_SCREEN);
    if (r.x == node->last_rect.x && r.y == node->last_rect.y &&
        r.width == node->last_rect.width && r.height == node->last_rect.height) return;
    node->last_rect = r;
    g_signal_emit_by_name(node, "bounds-changed", &r);
}


static void set_viewport(Tree *a, float x, float y, float w, float h, float scale, bool known) {
    PlasmaNode *frame = a->frame;
    frame->screen_origin = known;
    frame->x = x; frame->y = y; frame->w = w; frame->h = h; frame->scale = scale;
    publish_rect(frame);
}

static void set_active(Tree *a, bool active) {
    if (!a || a->active == active) return;
    a->active = active;
    PlasmaNode *focused = g_hash_table_lookup(a->nodes, &a->focus);
    if (!active && focused) state(focused, ATK_STATE_FOCUSED, false);
    state(a->frame, ATK_STATE_ACTIVE, active);
    g_signal_emit_by_name(a->frame, active ? "activate" : "deactivate");
    if (active && focused) state(focused, ATK_STATE_FOCUSED, true);
}

// A retained object must never keep readable text or actions after removal.
// An ATK interface cannot be revoked in place if a key changes role.
static void retire_node(Tree *a, PlasmaNode *node) {
    cancel_value(node);
    node->tree = NULL;
    node->host = 0;
    node->live = NULL;
    node->row = node->column = 0;
    node->header_of = 0;
    node->panel_of = node->panel = 0;
    if (ATK_IS_VALUE(node) && !ATK_IS_TEXT(node)) {
        PlasmaSlider *slider = (PlasmaSlider *)node;
        g_clear_pointer(&slider->formatted, g_free);
        slider->current = slider->minimum = slider->maximum = 0;
    }
    if (ATK_IS_TEXT(node)) {
        PlasmaEntry *entry = (PlasmaEntry *)node;
        entry_select(entry, -1, -1);
        entry_update(entry, g_strdup(""), false);
    }
    while (node->children->len)
        place(node->children->pdata[node->children->len-1], NULL, 0);
    place(node, NULL, 0);
    state(node, ATK_STATE_SHOWING, false);
    state(node, ATK_STATE_VISIBLE, false);
    state(node, ATK_STATE_FOCUSED, false);
    state(node, ATK_STATE_DEFUNCT, true);
    g_ptr_array_remove(a->order, node);
    g_hash_table_remove(a->nodes, &node->id);
}

static bool announce(Tree *a, const uint8_t *text, uint64_t len, bool polite) {
    if (!a || !text || !len || len > G_MAXSSIZE ||
        !g_utf8_validate((const char *)text, (gssize)len, NULL)) return false;
    char *message = g_strndup((const char *)text, len);
    // ATK 2.50+ maps notification to the accessibility bus with a priority.
    g_signal_emit_by_name(a->frame, "notification", message,
        polite ? ATK_LIVE_POLITE : ATK_LIVE_ASSERTIVE);
    g_free(message);
    return true;
}

// Orca drops a new description that closely resembles the last one, such as
// the same value one row down. While a control keeps focus, announce it.
static void describe(Tree *a, PlasmaNode *node, const char *text) {
    AtkObject *obj = ATK_OBJECT(node);
    if (!g_strcmp0(atk_object_get_description(obj), text)) return;
    if (!*text || !a->active || node->id != a->focus ||
        !atk_state_set_contains_state(node->states, ATK_STATE_FOCUSED)) {
        atk_object_set_description(obj, text);
        return;
    }
    // Setting it through ATK would also emit the change and speak it twice.
    g_free(obj->description);
    obj->description = g_strdup(text);
    announce(a, (const uint8_t *)text, strlen(text), true);
}

static PlasmaNode *tab_list_of(Tree *a, PlasmaNode *wrap) {
    if (atk_object_get_role(ATK_OBJECT(wrap)) != ATK_ROLE_PANEL) return NULL;
    PlasmaNode *list = g_hash_table_lookup(a->nodes, &wrap->parent_id);
    return list && atk_object_get_role(ATK_OBJECT(list)) == ATK_ROLE_PAGE_TAB_LIST ? list : NULL;
}

// The nearest ancestor that readers see, or NULL for the window itself.
static PlasmaNode *home_of(Tree *a, PlasmaNode *node) {
    PlasmaNode *up = g_hash_table_lookup(a->nodes, &node->parent_id);
    while (up && up->folded) up = g_hash_table_lookup(a->nodes, &up->parent_id);
    return up;
}

static bool update_tree(Tree *a, const UiA11yNode *nodes, uint64_t count,
    const uint64_t *removed, uint64_t nremoved, const uint8_t *text, uint64_t len,
    uint64_t focus, bool focus_changed) {
    if (!a || (count && !nodes) || (nremoved && !removed)) return false;
    for (uint64_t i=0; i<count; ++i) if (!nodes[i].id) return false;
    if (focus_changed && a->focus != focus) {
        PlasmaNode *old = g_hash_table_lookup(a->nodes, &a->focus);
        if (old) state(old, ATK_STATE_FOCUSED, false);
        if (old && ATK_IS_TEXT(old))
            entry_select((PlasmaEntry *)old, -1, -1);
        a->focus = focus;
    }
    for (uint64_t i=0; i<nremoved; ++i) {
        PlasmaNode *node = g_hash_table_lookup(a->nodes, removed+i);
        if (!node) continue;
        retire_node(a, node);
    }
    for (uint64_t i=0; i<count; ++i) {
        const UiA11yNode *n = &nodes[i];
        PlasmaNode *node = g_hash_table_lookup(a->nodes, &n->id);
        guint slot = G_MAXUINT;
        // Unknown progress exposes no Value interface or fabricated range.
        GType type = n->role == PLASMA_PROGRESS_ROLE ? plasma_slider_get_type() :
            n->role == PLASMA_DAY ? plasma_day_get_type() : node_type(node_role(n));
        if (node && G_OBJECT_TYPE(node) != type) {
            g_ptr_array_find(a->order, node, &slot);
            retire_node(a, node);
            node = NULL;
        }
        if (!node) {
            node = create_typed_node(type, node_role(n), "");
            node->id = n->id;
            g_hash_table_insert(a->nodes, &node->id, node);
            if (slot != G_MAXUINT) g_ptr_array_insert(a->order, slot, node);
        }
        if (node->parent_id != n->parent || n->flags & (UI_A11Y_FLAG_DISABLED | UI_A11Y_FLAG_READ_ONLY) ||
            n->w <= 0 || n->h <= 0 || atk_object_get_role(ATK_OBJECT(node)) != node_role(n))
            cancel_value(node);
        node->tree = a;
        node->parent_id = n->parent;
        node->live = a->nodes;
        const bool was_alert = node->alert;
        node->alert = n->role == PLASMA_ALERT_ROLE;
        node->busy_label = n->role == PLASMA_BUSY_LABEL;
        const bool field = n->role == PLASMA_FIELD_STATE;
        uint64_t related = ((uint64_t)n->set_size << 32) | n->pos_in_set;
        node->label_for = n->role == PLASMA_LABEL_FOR ? related : 0;
        node->panel_of = n->role == PLASMA_TAB_PANEL ? related : 0;
        node->described_by = n->role == PLASMA_SLIDER_ROLE ? 0 : field ? related : (a->notes ? a->notes[i] : 0);
        const bool table = n->role == PLASMA_DAY || (n->role >= PLASMA_TABLE_CELL && n->role <= PLASMA_TABLE);
        const bool header = n->role == PLASMA_TABLE_HEADER;
        node->row = table && !header ? MIN(n->pos_in_set, (uint32_t)G_MAXINT) : 0;
        node->column = header ? n->pos_in_set : table ? MIN(n->set_size, (uint32_t)G_MAXINT) : 0;
        node->header_of = header ? ((uint64_t)n->pad << 32) | n->set_size : 0;
        node->full_text = n->role == PLASMA_TABLE_CELL && n->pad == 1u;
        node->unnamed = (header || n->role == PLASMA_TABLE_CELL) && !n->label_len;
        node->x = n->x; node->y = n->y; node->w = n->w; node->h = n->h;
        node->host = a->host;
        AtkObject *obj = ATK_OBJECT(node);
        const AtkRole before = atk_object_get_role(obj), after = node_role(n);
        // A removal signal would repeat the readable value that is being hidden.
        const bool hiding = before != after && after == ATK_ROLE_PASSWORD_TEXT;
        if (before != after) atk_object_set_role(obj, after);
        char *label = slice(text, len, n->label_at, n->label_len);
        char *value = slice(text, len, n->value_at, n->value_len);
        if (!node->unnamed && g_strcmp0(node->name, label)) {
            g_free(node->name);
            node->name = g_steal_pointer(&label);
            // An initial name change racing focus makes Orca read it twice.
            if (atk_object_get_parent(obj)) g_object_notify(G_OBJECT(obj), "accessible-name");
        }
        bool mixed = n->role == UI_A11Y_ROLE_SWITCH &&
            !(n->flags & UI_A11Y_FLAG_CHECKED) && !g_strcmp0(value, "mixed");
        if (ATK_IS_TEXT(node)) {
            entry_update((PlasmaEntry *)node, value, atk_object_get_parent(obj) != NULL && !hiding);
            if (n->role == PLASMA_NUMBER) spin_update((PlasmaSpin *)node, n);
            value = NULL;
        } else if (ATK_IS_VALUE(node)) {
            ((PlasmaSlider *)node)->increment = n->role == PLASMA_SLIDER_ROLE && a->notes ?
                slider_number((uint32_t)a->notes[i]) : 0;
            slider_update((PlasmaSlider *)node, n, g_steal_pointer(&value));
        } else {
            describe(a, node, mixed ? "" : value);
        }
        // Match Blood's own indeterminate convention on the wire.
        state(node, ATK_STATE_INDETERMINATE, mixed || n->role == PLASMA_PENDING_ROLE);
        g_free(label);
        g_free(value);
        bool enabled = !(n->flags & UI_A11Y_FLAG_DISABLED);
        if (was_alert != node->alert) {
            state(node, ATK_STATE_MODAL, node->alert);
            if (was_alert) state(node, ATK_STATE_BUSY, false);
        }
        if (!node->alert)
            state(node, ATK_STATE_BUSY, n->role == PLASMA_PENDING_ROLE || n->role == PLASMA_SPINNER_ROLE);
        state(node, ATK_STATE_ENABLED, enabled);
        state(node, ATK_STATE_SENSITIVE, enabled);
        // A chart is an image with a selected sample that the arrow keys change.
        const bool plot = n->role == UI_A11Y_ROLE_IMAGE && (n->flags & UI_A11Y_FLAG_SELECTABLE);
        state(node, ATK_STATE_FOCUSABLE, enabled && (ATK_IS_ACTION(node) || ATK_IS_TEXT(node) || n->role == PLASMA_SLIDER_ROLE || plot ||
              (n->role == PLASMA_TABLE && node->row && !n->pad)));
        state(node, ATK_STATE_VISITED, n->role == PLASMA_LINK_ROLE && n->pad == 1u);
        state(node, ATK_STATE_HORIZONTAL, (n->role == PLASMA_SEPARATOR_ROLE && n->pad == 0u) ||
              (n->role == PLASMA_TAB_LIST && n->pos_in_set == 0u));
        state(node, ATK_STATE_VERTICAL, (n->role == PLASMA_SEPARATOR_ROLE && n->pad == 1u) ||
              (n->role == PLASMA_TAB_LIST && n->pos_in_set == 1u));
        const bool pressed = n->role == PLASMA_TOGGLE_ROLE;
        // A new entry's first state is read with it. A change would repeat it.
        if (n->role == PLASMA_MENU_ITEM && (n->flags & UI_A11Y_FLAG_CHECKED) && !atk_object_get_parent(obj))
            atk_state_set_add_state(node->states, ATK_STATE_CHECKED);
        state(node, ATK_STATE_CHECKED, !pressed && (n->flags & UI_A11Y_FLAG_CHECKED));
        state(node, ATK_STATE_PRESSED, pressed && (n->flags & UI_A11Y_FLAG_CHECKED));
        state(node, ATK_STATE_HAS_POPUP, n->role == PLASMA_MENU_ITEM && n->pad == 1u);
        state(node, ATK_STATE_EXPANDED, n->flags & UI_A11Y_FLAG_EXPANDED);
        state(node, ATK_STATE_SELECTABLE, n->flags & UI_A11Y_FLAG_SELECTABLE);
        state(node, ATK_STATE_SELECTED, n->flags & UI_A11Y_FLAG_SELECTED);
        state(node, ATK_STATE_REQUIRED, field && (n->pad & 1u));
        state(node, ATK_STATE_INVALID_ENTRY, (field && (n->pad & 2u)) ||
              (n->role == PLASMA_NUMBER && (n->pos_in_set & (8u << 24))));
        state(node, ATK_STATE_MULTI_LINE, field && (n->pad & 4u));
        // Orca caches text from non-editable spin buttons across rapid steps.
        state(node, ATK_STATE_EDITABLE, n->role == PLASMA_NUMBER && enabled &&
              !(n->flags & UI_A11Y_FLAG_READ_ONLY));
        state(node, ATK_STATE_READ_ONLY, n->flags & UI_A11Y_FLAG_READ_ONLY);
    }
    // Access.diff emits the complete stream for permutations, and the
    // surviving successor after every inserted run for sparse updates.
    if (count && count == g_hash_table_size(a->nodes)) {
        g_ptr_array_set_size(a->order, 0);
        for (uint64_t i=0; i<count; ++i)
            g_ptr_array_add(a->order, g_hash_table_lookup(a->nodes, &nodes[i].id));
    } else if (a->order->len != g_hash_table_size(a->nodes)) {
        guint at = a->order->len;
        for (uint64_t i=count; i>0; --i) {
            PlasmaNode *node = g_hash_table_lookup(a->nodes, &nodes[i-1].id);
            if (node && !g_ptr_array_find(a->order, node, &at))
                g_ptr_array_insert(a->order, at, node);
        }
    }
    a->frame->next_child = 0;
    // A status child can change in a sparse update without its parent.
    // Derive BUSY from the complete live order, including removals.
    for (guint i=0; i<a->order->len; ++i) {
        PlasmaNode *node = a->order->pdata[i];
        node->labelled_by = 0;
        node->panel = 0;
        node->next_child = 0;
        node->busy = false;
        node->folded = false;
        node->dx = node->dy = 0;
        // A menu lays its entries out in a scroll view and a stack each.
        // Readers count the entries themselves. Parents come first here.
        const AtkRole kind = atk_object_get_role(ATK_OBJECT(node));
        PlasmaNode *up = g_hash_table_lookup(a->nodes, &node->parent_id);
        if (up && up != node) {
            if (up->folded) { node->dx = up->dx+up->x; node->dy = up->dy+up->y; }
            PlasmaNode *home = kind == ATK_ROLE_PANEL || kind == ATK_ROLE_SCROLL_PANE ? home_of(a, node) : NULL;
            node->folded = home && atk_object_get_role(ATK_OBJECT(home)) == ATK_ROLE_MENU;
        }
        // Each tab sits in a wrapper with its underline. Readers count the
        // tabs as direct children of the list.
        if (kind != ATK_ROLE_PAGE_TAB) continue;
        PlasmaNode *wrap = g_hash_table_lookup(a->nodes, &node->parent_id);
        if (wrap && tab_list_of(a, wrap)) {
            wrap->folded = true;
            node->dx = wrap->x; node->dy = wrap->y;
        }
    }
    for (guint i=0; i<a->order->len; ++i) {
        PlasmaNode *node = a->order->pdata[i];
        PlasmaNode *parent = home_of(a, node);
        if (!parent || parent == node) parent = a->frame;
        if (node->panel_of) {
            PlasmaNode *tab = g_hash_table_lookup(a->nodes, &node->panel_of);
            if (tab && !tab->panel) tab->panel = node->id;
        }
        if (node->label_for) {
            PlasmaNode *control = g_hash_table_lookup(a->nodes, &node->label_for);
            if (control && !control->labelled_by) control->labelled_by = node->id;
        }
        if (parent->alert && node->busy_label) parent->busy = true;
        if (node->folded) place(node, NULL, 0);
        else place(node, parent, parent->next_child++);
    }
    for (guint i=0; i<a->order->len; ++i) {
        PlasmaNode *node = a->order->pdata[i];
        publish_rect(node);
        if (node->unnamed) name_cell(node);
        if (node->alert) state(node, ATK_STATE_BUSY, node->busy);
        state(node, ATK_STATE_FOCUSED, a->active && node->id == a->focus);
    }
    return true;
}

static void destroy_tree(Tree *a) {
    if (!a) return;
    set_active(a, false);
    while (a->order->len) retire_node(a, a->order->pdata[a->order->len-1]);
    g_signal_emit_by_name(a->frame, "destroy");
    a->frame->host = 0;
    place(a->frame, NULL, 0);
    state(a->frame, ATK_STATE_DEFUNCT, true);
    g_ptr_array_unref(a->order);
    g_hash_table_unref(a->nodes);
    g_object_unref(a->frame);
    g_free(a);
}
