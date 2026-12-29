// Local negative cases that cannot be constructed with normal editor input.
#include <assert.h>
#include <stdio.h>
#include "../../../linux/atspi/host.c"

uint64_t blood_ui_post_event(uint64_t host, uint64_t kind, uint64_t mods, int64_t a, int64_t b) {
    (void)host; (void)kind; (void)mods; (void)a; (void)b;
    abort();
}

uint64_t blood_ui_panel_origin(uint64_t host, float *xy, uint64_t len) {
    (void)host; (void)xy; (void)len;
    abort();
}
float blood_ui_ui_scale(uint64_t host) { (void)host; abort(); }

static void hierarchy(Tree *a) {
    UiA11yNode group = {.id=1, .role=UI_A11Y_ROLE_GROUP, .x=5, .y=7, .w=80, .h=80};
    UiA11yNode icon = {.id=2, .parent=1, .role=UI_A11Y_ROLE_IMAGE, .x=3, .y=4, .w=10, .h=10};
    UiA11yNode radio = {.id=3, .parent=1, .role=UI_A11Y_ROLE_RADIO_BUTTON};
    UiA11yNode embed = {.id=4, .role=UI_A11Y_ROLE_EMBED};
    UiA11yNode first[] = {group, icon, embed};
    set_viewport(a, 11, 17, 300, 200, 2, true);
    set_active(a, true);
    assert(update_tree(a, first, 3, NULL, 0, NULL, 0, 0, false));
    PlasmaNode *old = g_hash_table_lookup(a->nodes, &icon.id);
    assert(atk_object_get_role(ATK_OBJECT(old)) == ATK_ROLE_IMAGE);
    assert(!atk_state_set_contains_state(old->states, ATK_STATE_FOCUSABLE));
    icon.flags = UI_A11Y_FLAG_SELECTABLE | UI_A11Y_FLAG_SELECTED;
    assert(update_tree(a, &icon, 1, NULL, 0, NULL, 0, 0, false));
    assert(atk_state_set_contains_state(old->states, ATK_STATE_FOCUSABLE));
    icon.flags = 0;
    assert(update_tree(a, &icon, 1, NULL, 0, NULL, 0, 0, false));
    assert(!atk_state_set_contains_state(old->states, ATK_STATE_FOCUSABLE));
    AtkRectangle r = rect(old, ATK_XY_SCREEN);
    assert(r.x == 27 && r.y == 39 && r.width == 20 && r.height == 20);
    assert(rect(old, ATK_XY_PARENT).x == 6 && rect(old, ATK_XY_WINDOW).x == 16);
    AtkObject *hit = child_at(ATK_COMPONENT(atk_object_get_parent(ATK_OBJECT(old))), 27, 39, ATK_XY_SCREEN);
    assert(hit == ATK_OBJECT(old));
    g_object_unref(hit);
    // Only an insertion and its surviving successor cross the ABI.
    UiA11yNode insert[] = {radio, icon};
    assert(update_tree(a, insert, 2, NULL, 0, NULL, 0, radio.id, true));
    PlasmaNode *key = g_object_ref(g_hash_table_lookup(a->nodes, &radio.id));
    assert(child_index(ATK_OBJECT(key)) == 0 && child_index(ATK_OBJECT(old)) == 1);
    assert(atk_object_get_role(ATK_OBJECT(key)) == ATK_ROLE_RADIO_BUTTON);
    assert(atk_state_set_contains_state(key->states, ATK_STATE_FOCUSED));
    assert(atk_object_get_role(a->frame->children->pdata[1]) == ATK_ROLE_EMBEDDED);
    UiA11yNode permutation[] = {group, icon, radio, embed};
    assert(update_tree(a, permutation, 4, NULL, 0, NULL, 0, 0, false));
    assert(child_index(ATK_OBJECT(key)) == 1 && child_index(ATK_OBJECT(old)) == 0);
    // A surviving control leaves its original parent without losing focus.
    radio.parent = 0;
    assert(update_tree(a, &radio, 1, NULL, 0, NULL, 0, 0, false));
    assert(atk_object_get_parent(ATK_OBJECT(key)) == ATK_OBJECT(a->frame));
    assert(child_index(ATK_OBJECT(key)) == 1);
    assert(atk_state_set_contains_state(key->states, ATK_STATE_FOCUSED));
    set_active(a, false);
    assert(!atk_state_set_contains_state(key->states, ATK_STATE_FOCUSED));
    set_active(a, true);
    assert(atk_state_set_contains_state(key->states, ATK_STATE_FOCUSED));
    uint64_t gone[] = {1, 2, 3, 4};
    assert(update_tree(a, NULL, 0, gone, 4, NULL, 0, 0, true));
    assert(!a->order->len && !g_hash_table_size(a->nodes) && !a->frame->children->len);
    assert(!action_count(ATK_ACTION(key)) && !grab_focus(ATK_COMPONENT(key)));
    assert(!atk_object_get_parent(ATK_OBJECT(key)) && rect(key, ATK_XY_SCREEN).width == 0);
    g_object_unref(key);
    puts("ATK geometry, roles, insertion, permutation, reparenting and retirement passed");
}

static uint32_t float_bits(float value) {
    uint32_t bits;
    memcpy(&bits, &value, sizeof(bits));
    return bits;
}

static void count_value(AtkValue *obj, double number, const gchar *text, unsigned *count) {
    double current;
    gchar *formatted = NULL;
    atk_value_get_value_and_text(obj, &current, &formatted);
    assert(number == current && !g_strcmp0(formatted, text));
    g_free(formatted);
    ++*count;
}

static void slider_checks(Tree *a) {
    const uint8_t text[] = "Gain−4 dB";
    UiA11yNode n = {.id=12, .w=80, .h=20, .role=PLASMA_SLIDER_ROLE, .label_len=4, .value_at=4,
        .value_len=sizeof(text)-5, .pos_in_set=float_bits(-4.25f),
        .set_size=float_bits(-60), .pad=float_bits(6)};
    set_active(a, true);
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, n.id, true));
    PlasmaNode *s = g_object_ref(g_hash_table_lookup(a->nodes, &n.id));
    assert(atk_object_get_role(ATK_OBJECT(s)) == ATK_ROLE_SLIDER);
    assert(ATK_IS_VALUE(s) && !ATK_IS_ACTION(s) && !ATK_IS_TEXT(s));
    assert(atk_state_set_contains_state(s->states, ATK_STATE_FOCUSED));
    AtkRange *range = atk_value_get_range(ATK_VALUE(s));
    assert(range && atk_range_get_lower_limit(range) == -60 && atk_range_get_upper_limit(range) == 6);
    atk_range_free(range);
    double value;
    gchar *formatted = NULL;
    atk_value_get_value_and_text(ATK_VALUE(s), &value, &formatted);
    assert(value == -4.25 && !g_strcmp0(formatted, "−4 dB"));
    g_free(formatted);
    unsigned changes = 0;
    g_signal_connect(s, "value-changed", G_CALLBACK(count_value), &changes);
    atk_value_set_value(ATK_VALUE(s), NAN);
    atk_value_set_value(ATK_VALUE(s), INFINITY);
    assert(!a->pending);
    atk_value_set_value(ATK_VALUE(s), -2);
    atk_value_set_value(ATK_VALUE(s), -3);
    assert(a->pending == 1 && take_value(a, &value) == n.id && value == -3);
    assert(!take_value(a, &value) && !changes);
    n.pos_in_set = float_bits(-4.125f); // identical rounded string
    for (int i = 0; i < 2; i++)
        assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, 0, false));
    assert(changes == 1 && atk_state_set_contains_state(s->states, ATK_STATE_FOCUSED));
    atk_value_set_value(ATK_VALUE(s), -5);
    assert(a->pending == 1);
    n.flags = UI_A11Y_FLAG_DISABLED;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, 0, true));
    assert(!grab_focus(ATK_COMPONENT(s)) && !atk_state_set_contains_state(s->states, ATK_STATE_ENABLED));
    atk_value_set_value(ATK_VALUE(s), -6);
    assert(!a->pending);
    n.flags = UI_A11Y_FLAG_READ_ONLY;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, 0, true));
    atk_value_set_value(ATK_VALUE(s), -6);
    assert(!a->pending);
    n.flags = 0;
    n.w = 0;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, 0, true));
    atk_value_set_value(ATK_VALUE(s), -6);
    assert(!a->pending);
    n.w = 80;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, 0, true));
    atk_value_set_value(ATK_VALUE(s), -7);
    assert(a->pending == 1);
    n.role = UI_A11Y_ROLE_BUTTON;
    n.flags = 0;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, n.id, true));
    assert(atk_state_set_contains_state(s->states, ATK_STATE_DEFUNCT));
    assert(!atk_value_get_range(ATK_VALUE(s)));
    assert(!take_value(a, &value));
    atk_value_get_value_and_text(ATK_VALUE(s), &value, &formatted);
    assert(!formatted && value == 0 && changes == 1);
    PlasmaNode *button = g_hash_table_lookup(a->nodes, &n.id);
    assert(!ATK_IS_VALUE(button) && ATK_IS_ACTION(button));
    assert(atk_state_set_contains_state(button->states, ATK_STATE_FOCUSED));
    g_object_unref(s);
    assert(update_tree(a, NULL, 0, &n.id, 1, NULL, 0, 0, true));
    puts("ATK slider range, value change, focus, disabled state and retirement passed");
}

// Row 5 of 9000 is drawn, with the first and third of three columns in view.
static void table_checks(Tree *a) {
    const uint8_t text[] = "TrackBassBa\xe2\x80\xa6" "6";
    const uint64_t body = 0x700000015ull;
    UiA11yNode n[] = {
        {.id=20, .role=PLASMA_TABLE_HEADER, .label_len=5, .pos_in_set=0, .set_size=0x15, .pad=7},
        {.id=body, .role=PLASMA_TABLE, .pos_in_set=9000, .set_size=3},
        {.id=22, .parent=body, .role=PLASMA_TABLE_ROW, .pos_in_set=5, .flags=UI_A11Y_FLAG_SELECTABLE | UI_A11Y_FLAG_SELECTED},
        {.id=23, .parent=22, .role=PLASMA_TABLE_CELL, .pos_in_set=5, .set_size=0, .pad=1},
        {.id=24, .parent=23, .role=UI_A11Y_ROLE_LABEL, .label_at=9, .label_len=5, .value_at=5, .value_len=4},
        {.id=25, .parent=22, .role=PLASMA_TABLE_CELL, .pos_in_set=5, .set_size=2},
        {.id=26, .parent=25, .role=UI_A11Y_ROLE_LABEL, .label_at=14, .label_len=1, .value_at=5, .value_len=4}};
    assert(update_tree(a, n, 7, NULL, 0, text, sizeof(text)-1, body, true));
    PlasmaNode *node = g_object_ref(g_hash_table_lookup(a->nodes, &n[1].id));
    AtkTable *t = ATK_TABLE(node);
    assert(atk_object_get_role(ATK_OBJECT(node)) == ATK_ROLE_TABLE);
    assert(atk_state_set_contains_state(node->states, ATK_STATE_FOCUSABLE));
    assert(atk_table_get_n_rows(t) == 9000 && atk_table_get_n_columns(t) == 3);
    assert(!g_strcmp0(atk_table_get_column_description(t, 0), "Track") && !atk_table_get_column_header(t, 2));
    AtkObject *cell = atk_table_ref_at(t, 5, 0), *last = atk_table_ref_at(t, 5, 2);
    // A shortened text keeps its full wording. Any other description stays out.
    assert(!g_strcmp0(atk_object_get_name(cell), "Bass") && !g_strcmp0(atk_object_get_name(last), "6"));
    // Columns and rows that are not drawn, and calls out of range, have no cell.
    assert(!atk_table_ref_at(t, 5, 1) && !atk_table_ref_at(t, 4, 0));
    assert(table_index(t, 5, 2) == 17 && table_row_at(t, 17) == 5 && table_column_at(t, 17) == 2);
    assert(table_index(t, 9000, 0) == -1 && table_row_at(t, 27000) == -1 && table_column_at(t, -1) == -1);
    gint row = 0, column = 0, *rows = NULL;
    assert(atk_table_cell_get_position(ATK_TABLE_CELL(last), &row, &column) && row == 5 && column == 2);
    AtkObject *owner = atk_table_cell_get_table(ATK_TABLE_CELL(cell));
    assert(owner == ATK_OBJECT(node));
    GPtrArray *headers = atk_table_cell_get_column_header_cells(ATK_TABLE_CELL(cell));
    assert(headers->len == 1 && !g_strcmp0(atk_object_get_name(headers->pdata[0]), "Track"));
    g_ptr_array_unref(headers);
    assert(atk_table_is_row_selected(t, 5) && !atk_table_is_row_selected(t, 6));
    assert(atk_table_get_selected_rows(t, &rows) == 1 && rows[0] == 5);
    g_free(rows);
    // Sorting moves the same row. Only the marks change.
    for (int i=2; i<6; i+=1) if (n[i].role != UI_A11Y_ROLE_LABEL) n[i].pos_in_set = 0;
    assert(update_tree(a, n, 7, NULL, 0, text, sizeof(text)-1, 0, false));
    assert(!atk_table_ref_at(t, 5, 0) && atk_table_cell_get_position(ATK_TABLE_CELL(cell), &row, &column) && !row);
    // A retained table and cell answer nothing after removal.
    uint64_t gone[] = {20, body, 22, 23, 24, 25, 26};
    assert(update_tree(a, NULL, 0, gone, 7, NULL, 0, 0, true));
    assert(!atk_table_ref_at(t, 0, 0) && !atk_table_get_column_header(t, 0));
    assert(!atk_table_get_n_rows(t) && !atk_table_get_n_columns(t));
    assert(!atk_table_cell_get_position(ATK_TABLE_CELL(cell), &row, &column));
    g_object_unref(owner);
    g_object_unref(cell);
    g_object_unref(last);
    g_object_unref(node);
}

// A calendar table with one week, a chosen day and an unavailable day.
static void day_checks(Tree *a) {
    const uint8_t text[] = "February 2024SundayFebruary 25, 2024February 26, 2024";
    const uint64_t days = 0x700000050ull;
    UiA11yNode n[] = {
        {.id=days, .role=PLASMA_TABLE, .label_len=13, .pos_in_set=5, .set_size=7, .pad=1},
        {.id=81, .parent=days, .role=PLASMA_TABLE_HEADER, .label_at=13, .label_len=6, .pos_in_set=0, .set_size=0x50, .pad=7},
        {.id=82, .parent=days, .role=PLASMA_TABLE_ROW, .pos_in_set=4},
        {.id=83, .parent=82, .role=PLASMA_DAY, .pos_in_set=4, .set_size=0, .label_at=19, .label_len=17,
            .flags=UI_A11Y_FLAG_SELECTABLE | UI_A11Y_FLAG_SELECTED},
        {.id=84, .parent=82, .role=PLASMA_DAY, .pos_in_set=4, .set_size=1, .label_at=36, .label_len=17,
            .flags=UI_A11Y_FLAG_DISABLED}};
    assert(update_tree(a, n, 5, NULL, 0, text, sizeof(text)-1, 83, true));
    PlasmaNode *table = g_hash_table_lookup(a->nodes, &n[0].id);
    AtkTable *t = ATK_TABLE(table);
    assert(!strcmp(atk_object_get_name(ATK_OBJECT(table)), "February 2024"));
    // Days take focus. Their table does not.
    assert(!atk_state_set_contains_state(table->states, ATK_STATE_FOCUSABLE));
    assert(atk_table_get_n_rows(t) == 5 && atk_table_get_n_columns(t) == 7);
    AtkObject *day = atk_table_ref_at(t, 4, 0), *off = atk_table_ref_at(t, 4, 1);
    assert(atk_object_get_role(day) == ATK_ROLE_TABLE_CELL && !strcmp(atk_object_get_name(day), "February 25, 2024"));
    assert(atk_state_set_contains_state(((PlasmaNode *)day)->states, ATK_STATE_FOCUSABLE));
    assert(ATK_IS_ACTION(day) && atk_action_get_n_actions(ATK_ACTION(day)) == 1);
    assert(!atk_action_get_n_actions(ATK_ACTION(off)));
    gint row = 0, column = 0;
    assert(atk_table_cell_get_position(ATK_TABLE_CELL(off), &row, &column) && row == 4 && column == 1);
    GPtrArray *headers = atk_table_cell_get_column_header_cells(ATK_TABLE_CELL(day));
    assert(headers->len == 1 && !strcmp(atk_object_get_name(headers->pdata[0]), "Sunday"));
    g_ptr_array_unref(headers);
    // The chosen day is selected without selecting its week.
    assert(atk_table_is_selected(t, 4, 0) && !atk_table_is_selected(t, 4, 1) && !atk_table_is_row_selected(t, 4));
    uint64_t gone[] = {days, 81, 82, 83, 84};
    assert(update_tree(a, NULL, 0, gone, 5, NULL, 0, 0, true));
    assert(!atk_action_get_n_actions(ATK_ACTION(day)));
    g_object_unref(day);
    g_object_unref(off);
}

// A vertical list of two tabs, each in its own wrapper, beside the panel.
static void tab_checks(Tree *a) {
    const uint8_t text[] = "OneTwo";
    const uint64_t second = 0x900000022ull;
    UiA11yNode n[] = {
        {.id=30, .role=PLASMA_TAB_LIST, .pos_in_set=1, .x=10, .y=20, .w=80, .h=60},
        {.id=31, .parent=30, .role=UI_A11Y_ROLE_GROUP, .w=80, .h=27},
        {.id=32, .parent=31, .role=PLASMA_TAB_ROLE, .label_len=3, .w=80, .h=27, .flags=UI_A11Y_FLAG_SELECTABLE},
        {.id=33, .parent=30, .role=UI_A11Y_ROLE_GROUP, .y=30, .w=80, .h=27},
        {.id=second, .parent=33, .role=PLASMA_TAB_ROLE, .label_at=3, .label_len=3, .w=80, .h=27,
            .flags=UI_A11Y_FLAG_SELECTABLE | UI_A11Y_FLAG_SELECTED},
        {.id=35, .role=PLASMA_TAB_PANEL, .label_at=3, .label_len=3, .pos_in_set=0x22, .set_size=9}};
    assert(update_tree(a, n, 6, NULL, 0, text, sizeof(text)-1, 0, true));
    PlasmaNode *list = g_object_ref(g_hash_table_lookup(a->nodes, &n[0].id));
    PlasmaNode *one = g_object_ref(g_hash_table_lookup(a->nodes, &n[2].id));
    PlasmaNode *two = g_object_ref(g_hash_table_lookup(a->nodes, &n[4].id));
    PlasmaNode *panel = g_object_ref(g_hash_table_lookup(a->nodes, &n[5].id));
    assert(atk_object_get_role(ATK_OBJECT(list)) == ATK_ROLE_PAGE_TAB_LIST);
    assert(atk_state_set_contains_state(list->states, ATK_STATE_VERTICAL));
    assert(!atk_state_set_contains_state(list->states, ATK_STATE_HORIZONTAL));
    // The wrappers are left out, but their offset still counts.
    assert(child_count(ATK_OBJECT(list)) == 2 && child_index(ATK_OBJECT(two)) == 1);
    assert(atk_object_get_parent(ATK_OBJECT(two)) == ATK_OBJECT(list));
    AtkRectangle box = rect(two, ATK_XY_WINDOW), home = rect(list, ATK_XY_WINDOW);
    assert(box.x == home.x && box.y-home.y == pixel_edge(30*a->frame->scale));
    AtkRelationSet *set = atk_object_ref_relation_set(ATK_OBJECT(panel));
    assert(atk_relation_set_contains_target(set, ATK_RELATION_CONTROLLED_BY, ATK_OBJECT(two)));
    g_object_unref(set);
    set = atk_object_ref_relation_set(ATK_OBJECT(two));
    assert(atk_relation_set_contains_target(set, ATK_RELATION_CONTROLLER_FOR, ATK_OBJECT(panel)));
    g_object_unref(set);
    // The same panel now belongs to the first tab. Nothing else is resent.
    n[5].label_at = 0; n[5].pos_in_set = 32; n[5].set_size = 0;
    assert(update_tree(a, &n[5], 1, NULL, 0, text, sizeof(text)-1, 0, false));
    assert(one->panel == 35 && !two->panel && child_count(ATK_OBJECT(list)) == 2);
    uint64_t gone[] = {30, 31, 32, 33, second, 35};
    assert(update_tree(a, NULL, 0, gone, 6, NULL, 0, 0, true));
    set = atk_object_ref_relation_set(ATK_OBJECT(one));
    assert(!atk_relation_set_get_n_relations(set) && !child_count(ATK_OBJECT(list)));
    g_object_unref(set);
    g_object_unref(list); g_object_unref(one); g_object_unref(two); g_object_unref(panel);
}

static void on_message(AtkObject *obj, const char *text, int live, gpointer data) {
    (void)obj; (void)live;
    g_free(*(char **)data);
    *(char **)data = g_strdup(text);
}
static void on_described(GObject *obj, GParamSpec *spec, gpointer data) { (void)obj; (void)spec; ++*(int *)data; }

// Entries sit in a scroll view and a stack each. Neither is exposed.
static void menu_checks(Tree *a) {
    const uint8_t text[] = "EditUndoWrapNameMore";
    UiA11yNode n[] = {
        {.id=30, .role=PLASMA_MENU, .label_len=4, .x=10, .y=20, .w=80, .h=90},
        {.id=31, .parent=30, .role=UI_A11Y_ROLE_SCROLL_VIEW, .x=4, .y=5, .w=72, .h=80},
        {.id=32, .parent=31, .role=UI_A11Y_ROLE_GROUP, .y=0, .w=72, .h=20},
        {.id=33, .parent=32, .role=PLASMA_MENU_ITEM, .label_at=4, .label_len=4, .w=72, .h=20},
        {.id=34, .parent=31, .role=UI_A11Y_ROLE_GROUP, .y=20, .w=72, .h=9},
        {.id=35, .parent=34, .role=PLASMA_SEPARATOR_ROLE, .w=72, .h=1},
        {.id=36, .parent=31, .role=UI_A11Y_ROLE_GROUP, .y=30, .w=72, .h=20},
        {.id=37, .parent=36, .role=PLASMA_MENU_ITEM, .pad=2, .label_at=8, .label_len=4, .w=72, .h=20, .flags=UI_A11Y_FLAG_CHECKED},
        {.id=38, .parent=31, .role=UI_A11Y_ROLE_GROUP, .y=50, .w=72, .h=20},
        {.id=39, .parent=38, .role=PLASMA_MENU_ITEM, .pad=3, .label_at=12, .label_len=4, .w=72, .h=20},
        {.id=40, .parent=31, .role=UI_A11Y_ROLE_GROUP, .y=70, .w=72, .h=20},
        {.id=41, .parent=40, .role=PLASMA_MENU_ITEM, .pad=1, .label_at=16, .label_len=4, .w=72, .h=20}};
    const uint64_t items[] = {33, 35, 37, 39, 41};
    const AtkRole roles[] = {ATK_ROLE_MENU_ITEM, ATK_ROLE_SEPARATOR, ATK_ROLE_CHECK_MENU_ITEM, ATK_ROLE_RADIO_MENU_ITEM, ATK_ROLE_MENU_ITEM};
    assert(update_tree(a, n, 12, NULL, 0, text, sizeof(text)-1, 0, true));
    AtkObject *menu = g_hash_table_lookup(a->nodes, &n[0].id);
    assert(atk_object_get_role(menu) == ATK_ROLE_MENU && !strcmp(atk_object_get_name(menu), "Edit"));
    assert(child_count(menu) == 5);
    for (int i=0; i<5; ++i) {
        AtkObject *item = g_hash_table_lookup(a->nodes, &items[i]);
        assert(atk_object_get_role(item) == roles[i] && atk_object_get_parent(item) == menu && child_index(item) == i);
        assert(roles[i] == ATK_ROLE_SEPARATOR || atk_action_get_n_actions(ATK_ACTION(item)) == 1);
        assert(atk_state_set_contains_state(((PlasmaNode *)item)->states, ATK_STATE_HAS_POPUP) == (items[i] == 41));
        assert(atk_state_set_contains_state(((PlasmaNode *)item)->states, ATK_STATE_CHECKED) == (items[i] == 37));
    }
    // Both wrappers still count in the position.
    AtkRectangle box = rect(g_hash_table_lookup(a->nodes, &items[2]), ATK_XY_WINDOW);
    AtkRectangle home = rect((PlasmaNode *)menu, ATK_XY_WINDOW);
    assert(box.y-home.y == pixel_edge(35*a->frame->scale) && box.x-home.x == pixel_edge(4*a->frame->scale));
    // A sparse change keeps the entries where they were.
    n[7].flags = 0;
    assert(update_tree(a, &n[7], 1, NULL, 0, text, sizeof(text)-1, 0, false));
    assert(child_count(menu) == 5 && child_index(g_hash_table_lookup(a->nodes, &items[2])) == 2);
    uint64_t gone[12];
    for (int i=0; i<12; ++i) gone[i] = 30+i;
    assert(update_tree(a, NULL, 0, gone, 12, NULL, 0, 0, true));
}

// Only a control that keeps focus announces its new description.
static void description_checks(Tree *a) {
    const uint8_t text[] = "Row 1Row 2";
    UiA11yNode n = {.id=30, .role=UI_A11Y_ROLE_LIST, .value_len=5};
    char *said = NULL;
    int notes = 0;
    gulong hear = g_signal_connect(a->frame, "notification", G_CALLBACK(on_message), &said);
    set_active(a, true);
    assert(update_tree(a, &n, 1, NULL, 0, text, 10, 0, true));
    AtkObject *list = g_object_ref(g_hash_table_lookup(a->nodes, &n.id));
    g_signal_connect(list, "notify::accessible-description", G_CALLBACK(on_described), &notes);
    n.value_at = 5;
    assert(update_tree(a, &n, 1, NULL, 0, text, 10, n.id, true));
    assert(!said && notes == 1);
    n.value_at = 0;
    assert(update_tree(a, &n, 1, NULL, 0, text, 10, 0, false));
    assert(!g_strcmp0(said, "Row 1") && notes == 1 && !g_strcmp0(atk_object_get_description(list), "Row 1"));
    g_clear_pointer(&said, g_free);
    assert(update_tree(a, &n, 1, NULL, 0, text, 10, 0, false));
    n.value_len = 0;
    assert(update_tree(a, &n, 1, NULL, 0, text, 10, 0, false));
    assert(!said && notes == 2);
    assert(update_tree(a, NULL, 0, &n.id, 1, NULL, 0, 0, true));
    g_signal_handler_disconnect(a->frame, hear);
    g_object_unref(list);
}

static void spin_checks(Tree *a) {
    const uint8_t text[] = "Gain-1,5";
    UiA11yNode n = {.id=14, .role=PLASMA_NUMBER, .label_len=4, .value_at=4,
        .value_len=4, .pos_in_set=7999985u | (17u<<24),
        .set_size=7999940u | (5u<<24), .pad=8000000u};
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, n.id, true));
    PlasmaNode *s = g_object_ref(g_hash_table_lookup(a->nodes, &n.id));
    assert(atk_object_get_role(ATK_OBJECT(s)) == ATK_ROLE_SPIN_BUTTON);
    assert(ATK_IS_VALUE(s) && ATK_IS_TEXT(s) && !ATK_IS_ACTION(s));
    assert(atk_state_set_contains_state(s->states, ATK_STATE_EDITABLE));
    AtkRange *range = atk_value_get_range(ATK_VALUE(s));
    assert(range && atk_range_get_lower_limit(range) == -6 && atk_range_get_upper_limit(range) == 0);
    atk_range_free(range);
    assert(atk_value_get_increment(ATK_VALUE(s)) == .5);
    n.pos_in_set |= (8u<<24);
    n.value_len = 1;
    assert(update_tree(a, &n, 1, NULL, 0, text, sizeof(text)-1, n.id, true));
    assert(atk_state_set_contains_state(s->states, ATK_STATE_INVALID_ENTRY));
    gchar *draft = atk_text_get_text(ATK_TEXT(s), 0, -1);
    assert(!g_strcmp0(draft, "-"));
    g_free(draft);
    double value;
    gchar *formatted = NULL;
    atk_value_get_value_and_text(ATK_VALUE(s), &value, &formatted);
    assert(value == -1.5 && !g_strcmp0(formatted, "-1,5"));
    g_free(formatted);
    assert(update_tree(a, NULL, 0, &n.id, 1, NULL, 0, 0, true));
    assert(!atk_value_get_range(ATK_VALUE(s)) && !atk_value_get_increment(ATK_VALUE(s)));
    atk_value_get_value_and_text(ATK_VALUE(s), &value, &formatted);
    assert(!formatted && value == 0 && atk_text_get_character_count(ATK_TEXT(s)) == 0);
    g_object_unref(s);
    puts("ATK spin button range, step, draft, invalid state and retirement passed");
}

static void no_signal(AtkText *text, gint at, gint length, const gchar *value, void *data) {
    (void)text; (void)at; (void)length; (void)value; (void)data;
    abort();
}

static void masked_checks(Tree *a) {
    const uint8_t open[] = "Code246810", hidden[] = "Code******";
    UiA11yNode n = {.id=15, .role=PLASMA_FIELD_STATE, .label_len=4, .value_at=4, .value_len=6};
    assert(update_tree(a, &n, 1, NULL, 0, open, sizeof(open)-1, n.id, true));
    PlasmaNode *s = g_object_ref(g_hash_table_lookup(a->nodes, &n.id));
    assert(atk_object_get_role(ATK_OBJECT(s)) == ATK_ROLE_ENTRY);
    // Hiding must not send the readable digits in a removal signal.
    gulong removed = g_signal_connect(s, "text-remove", G_CALLBACK(no_signal), NULL);
    gulong inserted = g_signal_connect(s, "text-insert", G_CALLBACK(no_signal), NULL);
    n.pad = 8;
    assert(update_tree(a, &n, 1, NULL, 0, hidden, sizeof(hidden)-1, n.id, true));
    assert(g_hash_table_lookup(a->nodes, &n.id) == s);
    assert(atk_object_get_role(ATK_OBJECT(s)) == ATK_ROLE_PASSWORD_TEXT && ATK_IS_TEXT(s));
    assert(atk_state_set_contains_state(s->states, ATK_STATE_FOCUSED));
    gchar *value = atk_text_get_text(ATK_TEXT(s), 0, -1);
    assert(!g_strcmp0(value, "******"));
    g_free(value);
    g_signal_handler_disconnect(s, removed);
    g_signal_handler_disconnect(s, inserted);
    n.pad = 0;
    assert(update_tree(a, &n, 1, NULL, 0, open, sizeof(open)-1, n.id, true));
    assert(atk_object_get_role(ATK_OBJECT(s)) == ATK_ROLE_ENTRY);
    assert(update_tree(a, NULL, 0, &n.id, 1, NULL, 0, 0, true));
    g_object_unref(s);
    puts("ATK masked entry role, visibility change and quiet hiding passed");
}

int main(void) {
    Tree app = {
        .frame = create_node(ATK_ROLE_FRAME, "Test"),
        .nodes = g_hash_table_new_full(g_int64_hash, g_int64_equal, NULL, g_object_unref),
        .order = g_ptr_array_new(),
        .host = 1
    };
    const uint8_t value[] = "é🚀Z";
    const uint64_t length = sizeof(value)-1;
    UiA11yNode field = {.id = 8, .role = UI_A11Y_ROLE_TEXT_FIELD, .value_len = length};
    assert(update_tree(&app, &field, 1, NULL, 0, value, length, field.id, true));
    PlasmaNode *old = g_object_ref(g_hash_table_lookup(app.nodes, &field.id));
    AtkText *text = ATK_TEXT(old);
    assert(atk_text_get_character_count(text) == 3);
    assert(!set_selection(&app, field.id+1, 0, 6));
    assert(set_selection(&app, field.id, 6, 2));
    gint a = 0, b = 0;
    char *selected = atk_text_get_selection(text, 0, &a, &b);
    assert(a == 1 && b == 2 && !strcmp(selected, "🚀"));
    g_free(selected);
    assert(atk_text_get_caret_offset(text) == 1);
    assert(!set_selection(&app, field.id, 1, 2));  // split é
    assert(atk_text_get_caret_offset(text) == -1 && !atk_text_get_n_selections(text));
    assert(!set_selection(&app, field.id, 2, 5));  // split rocket
    assert(!set_selection(&app, field.id, 2, UINT32_MAX));
    assert(set_selection(&app, field.id, 7, 7));
    assert(atk_text_get_caret_offset(text) == 3);
    field.role = UI_A11Y_ROLE_BUTTON;
    field.value_len = 0;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, 0, false));
    assert(atk_state_set_contains_state(old->states, ATK_STATE_DEFUNCT));
    assert(!atk_text_get_character_count(text) && atk_text_get_caret_offset(text) == -1);
    assert(!set_selection(&app, field.id, 0, 0));
    PlasmaNode *button = g_hash_table_lookup(app.nodes, &field.id);
    assert(ATK_IS_ACTION(button) && !ATK_IS_TEXT(button));
    field.flags = UI_A11Y_FLAG_CHECKED;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, field.id, true));
    assert(atk_object_get_role(ATK_OBJECT(button)) == ATK_ROLE_PUSH_BUTTON);
    assert(atk_state_set_contains_state(button->states, ATK_STATE_CHECKED));
    assert(!atk_state_set_contains_state(button->states, ATK_STATE_PRESSED));
    field.role = PLASMA_TOGGLE_ROLE;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, field.id, true));
    assert(atk_object_get_role(ATK_OBJECT(button)) == ATK_ROLE_TOGGLE_BUTTON);
    assert(atk_state_set_contains_state(button->states, ATK_STATE_PRESSED));
    assert(!atk_state_set_contains_state(button->states, ATK_STATE_CHECKED));
    assert(action_count(ATK_ACTION(button)) == 1);
    field.flags = UI_A11Y_FLAG_DISABLED;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, 0, true));
    assert(!atk_state_set_contains_state(button->states, ATK_STATE_PRESSED));
    assert(!action_count(ATK_ACTION(button)));
    field.role = PLASMA_LINK_ROLE;
    field.pad = 1;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, 0, true));
    assert(atk_object_get_role(ATK_OBJECT(button)) == ATK_ROLE_LINK);
    assert(atk_state_set_contains_state(button->states, ATK_STATE_VISITED));
    assert(!action_count(ATK_ACTION(button)));
    field.flags = 0;
    field.pad = 0;
    assert(update_tree(&app, &field, 1, NULL, 0, NULL, 0, field.id, true));
    assert(!atk_state_set_contains_state(button->states, ATK_STATE_VISITED));
    assert(action_count(ATK_ACTION(button)) == 1);
    assert(update_tree(&app, NULL, 0, &field.id, 1, NULL, 0, 0, true));
    assert(!app.order->len && !g_hash_table_size(app.nodes));
    g_object_unref(old);
    hierarchy(&app);
    slider_checks(&app);
    spin_checks(&app);
    masked_checks(&app);
    table_checks(&app);
    day_checks(&app);
    tab_checks(&app);
    menu_checks(&app);
    description_checks(&app);
    g_ptr_array_unref(app.order);
    g_hash_table_unref(app.nodes);
    g_object_unref(app.frame);
    puts("ATK scalar boundaries, stale offsets and retained role checks passed");
}
