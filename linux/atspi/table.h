// Positions for a table that mounts only the rows in view. Counts describe the
// whole table. A row or column that is not drawn has no object to return.
typedef struct { PlasmaNode parent; } PlasmaTable;
typedef PlasmaNodeClass PlasmaTableClass;
typedef struct { PlasmaNode parent; } PlasmaCell;
typedef PlasmaNodeClass PlasmaCellClass;
static void table_iface(AtkTableIface *iface);
static void cell_iface(AtkTableCellIface *iface);
G_DEFINE_TYPE_WITH_CODE(PlasmaTable, plasma_table, plasma_node_get_type(),
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_TABLE, table_iface))
G_DEFINE_TYPE_WITH_CODE(PlasmaCell, plasma_cell, plasma_node_get_type(),
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_TABLE_CELL, cell_iface))
static void action_iface(AtkActionIface *iface);  // tree.h
typedef struct { PlasmaCell parent; } PlasmaDay;
typedef PlasmaCellClass PlasmaDayClass;
G_DEFINE_TYPE_WITH_CODE(PlasmaDay, plasma_day, plasma_cell_get_type(),
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_ACTION, action_iface))
static void plasma_day_init(PlasmaDay *node) { (void)node; }
static void plasma_day_class_init(PlasmaDayClass *cls) { (void)cls; }

static void plasma_table_init(PlasmaTable *node) { (void)node; }
static void plasma_table_class_init(PlasmaTableClass *cls) { (void)cls; }
static void plasma_cell_init(PlasmaCell *node) { (void)node; }
static void plasma_cell_class_init(PlasmaCellClass *cls) { (void)cls; }

static gint table_rows(AtkTable *t) { return (gint)((PlasmaNode *)t)->row; }
static gint table_columns(AtkTable *t) { return (gint)((PlasmaNode *)t)->column; }

// Only a mounted row or cell can match, so the walk stays short.
static PlasmaNode *table_find(PlasmaNode *n, AtkRole kind, gint row, gint column) {
    for (guint i=0; i<n->children->len; ++i) {
        PlasmaNode *child = n->children->pdata[i];
        AtkRole role = atk_object_get_role(ATK_OBJECT(child));
        if (role == ATK_ROLE_TABLE) continue;
        if (role == ATK_ROLE_TABLE_ROW && (gint)child->row != row) continue;
        if (role == kind && (gint)child->row == row && (column < 0 || (gint)child->column == column)) return child;
        PlasmaNode *found = table_find(child, kind, row, column);
        if (found) return found;
    }
    return NULL;
}

static AtkObject *table_ref(AtkTable *t, gint row, gint column) {
    if (row < 0 || column < 0) return NULL;
    PlasmaNode *cell = table_find((PlasmaNode *)t, ATK_ROLE_TABLE_CELL, row, column);
    return cell ? g_object_ref(ATK_OBJECT(cell)) : NULL;
}

static gint table_index(AtkTable *t, gint row, gint column) {
    gint rows = table_rows(t), columns = table_columns(t);
    if (row < 0 || column < 0 || row >= rows || column >= columns || row > (G_MAXINT-column)/columns) return -1;
    return row*columns+column;
}
static gint table_row_at(AtkTable *t, gint index) {
    gint columns = table_columns(t);
    return index < 0 || !columns || index/columns >= table_rows(t) ? -1 : index/columns;
}
static gint table_column_at(AtkTable *t, gint index) {
    return table_row_at(t, index) < 0 ? -1 : index%table_columns(t);
}

// Headers live outside the scrolling rows and name their table by ID.
static AtkObject *table_header(AtkTable *t, gint column) {
    PlasmaNode *table = (PlasmaNode *)t, *n;
    if (!table->live) return NULL;
    GHashTableIter it;
    g_hash_table_iter_init(&it, table->live);
    while (g_hash_table_iter_next(&it, NULL, (gpointer *)&n))
        if (n->header_of == table->id && (gint)n->column == column) return ATK_OBJECT(n);
    return NULL;
}
static const gchar *table_title(AtkTable *t, gint column) {
    AtkObject *header = table_header(t, column);
    return header ? atk_object_get_name(header) : NULL;
}

static gint table_extent(AtkTable *t, gint row, gint column) { return table_index(t, row, column) < 0 ? 0 : 1; }

static bool selected(PlasmaNode *n) {
    return n && atk_state_set_contains_state(n->states, ATK_STATE_SELECTED);
}
static gboolean table_row_selected(AtkTable *t, gint row) {
    return selected(table_find((PlasmaNode *)t, ATK_ROLE_TABLE_ROW, row, -1));
}
static gboolean table_selected(AtkTable *t, gint row, gint column) {
    if (table_index(t, row, column) < 0) return FALSE;
    // A grid selects whole rows. A calendar selects days.
    return table_row_selected(t, row) || selected(table_find((PlasmaNode *)t, ATK_ROLE_TABLE_CELL, row, column));
}
// Selected rows that are not drawn are absent from this list.
static gint table_selected_rows(AtkTable *t, gint **out) {
    GArray *rows = g_array_new(FALSE, FALSE, sizeof(gint));
    PlasmaNode *n = (PlasmaNode *)t;
    while (n->children->len && atk_object_get_role(n->children->pdata[0]) != ATK_ROLE_TABLE_ROW)
        n = n->children->pdata[n->children->len-1];
    for (guint i=0; i<n->children->len; ++i) {
        PlasmaNode *row = n->children->pdata[i];
        gint at = (gint)row->row;
        if (selected(row)) g_array_append_val(rows, at);
    }
    gint count = (gint)rows->len;
    gint *data = (gint *)(void *)g_array_free(rows, !out);
    if (out) *out = data;
    return count;
}

static void table_iface(AtkTableIface *iface) {
    iface->ref_at = table_ref;
    iface->get_index_at = table_index;
    iface->get_row_at_index = table_row_at;
    iface->get_column_at_index = table_column_at;
    iface->get_n_rows = table_rows;
    iface->get_n_columns = table_columns;
    iface->get_row_extent_at = table_extent;
    iface->get_column_extent_at = table_extent;
    iface->get_column_header = table_header;
    iface->get_column_description = table_title;
    iface->is_row_selected = table_row_selected;
    iface->is_selected = table_selected;
    iface->get_selected_rows = table_selected_rows;
}

static AtkObject *cell_owner(PlasmaNode *n) {
    AtkObject *obj = ATK_OBJECT(n);
    while (obj && !ATK_IS_TABLE(obj)) obj = atk_object_get_parent(obj);
    return obj;
}
static AtkObject *cell_table(AtkTableCell *c) {
    AtkObject *table = cell_owner((PlasmaNode *)c);
    return table ? g_object_ref(table) : NULL;
}
static gboolean cell_position(AtkTableCell *c, gint *row, gint *column) {
    PlasmaNode *n = (PlasmaNode *)c;
    if (!cell_owner(n)) return FALSE;
    if (row) *row = (gint)n->row;
    if (column) *column = (gint)n->column;
    return TRUE;
}
static gint cell_span(AtkTableCell *c) { (void)c; return 1; }
static gboolean cell_spans(AtkTableCell *c, gint *row, gint *column, gint *rows, gint *columns) {
    if (rows) *rows = 1;
    if (columns) *columns = 1;
    return cell_position(c, row, column);
}
static GPtrArray *cell_headers(AtkTableCell *c) {
    GPtrArray *all = g_ptr_array_new_with_free_func(g_object_unref);
    AtkObject *table = cell_owner((PlasmaNode *)c);
    AtkObject *header = table ? table_header(ATK_TABLE(table), (gint)((PlasmaNode *)c)->column) : NULL;
    if (header) g_ptr_array_add(all, g_object_ref(header));
    return all;
}
static GPtrArray *cell_no_headers(AtkTableCell *c) {
    (void)c;
    return g_ptr_array_new_with_free_func(g_object_unref);
}

static void cell_iface(AtkTableCellIface *iface) {
    iface->get_table = cell_table;
    iface->get_position = cell_position;
    iface->get_row_span = cell_span;
    iface->get_column_span = cell_span;
    iface->get_row_column_span = cell_spans;
    iface->get_column_header_cells = cell_headers;
    iface->get_row_header_cells = cell_no_headers;
}

// A cell or header with no name of its own takes the text it contains. A
// shortened text keeps its full wording in the description.
static PlasmaNode *cell_text(PlasmaNode *n) {
    for (guint i=0; i<n->children->len; ++i) {
        PlasmaNode *child = n->children->pdata[i];
        AtkRole role = atk_object_get_role(ATK_OBJECT(child));
        if (role == ATK_ROLE_LABEL || role == ATK_ROLE_HEADING) return child;
        PlasmaNode *found = cell_text(child);
        if (found) return found;
    }
    return NULL;
}
static void name_cell(PlasmaNode *n) {
    PlasmaNode *text = cell_text(n);
    const char *name = text ? text->name : "";
    if (text && n->full_text) {
        const char *full = atk_object_get_description(ATK_OBJECT(text));
        if (full && *full) name = full;
    }
    if (!g_strcmp0(n->name, name)) return;
    g_free(n->name);
    n->name = g_strdup(name);
    g_object_notify(G_OBJECT(n), "accessible-name");
}
