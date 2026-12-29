// Blood sends clipped logical rectangles relative to the nearest exported
// ancestor. Convert the two edges once, after composing the ancestor offsets.
typedef struct { PlasmaNode parent; } PlasmaFrame;
typedef PlasmaNodeClass PlasmaFrameClass;
G_DEFINE_TYPE_WITH_CODE(PlasmaFrame, plasma_frame, plasma_node_get_type(),
                        G_IMPLEMENT_INTERFACE(ATK_TYPE_WINDOW, NULL))
static void plasma_frame_init(PlasmaFrame *frame) { frame->parent.scale = 1; }
static void plasma_frame_class_init(PlasmaFrameClass *cls) { (void)cls; }

static gint pixel_edge(double pt) {
    return isfinite(pt) ? (gint)round(CLAMP(pt, -1e8, 1e8)) : 0;
}

static AtkRectangle rect(PlasmaNode *n, AtkCoordType space) {
    AtkRectangle empty = {0};
    if (atk_state_set_contains_state(n->states, ATK_STATE_DEFUNCT)) return empty;
    double x = 0, y = 0;
    PlasmaNode *p = n;
    while (p && !ATK_IS_WINDOW(p)) {
        if (p == n || space != ATK_XY_PARENT) { x += p->x + p->dx; y += p->y + p->dy; }
        p = (PlasmaNode *)atk_object_get_parent(ATK_OBJECT(p));
    }
    if (!p) return empty;
    double scale = p->scale;
    gint left = pixel_edge(x * scale), top = pixel_edge(y * scale);
    AtkRectangle r = {left, top, MAX(0, pixel_edge((x+n->w)*scale) - left),
                               MAX(0, pixel_edge((y+n->h)*scale) - top)};
    if (space == ATK_XY_SCREEN || (space == ATK_XY_PARENT && n == p)) {
        // Wayland does not expose a global origin. AT-SPI uses the
        // minimum signed coordinate for an unavailable position.
        if (!p->screen_origin) { r.x = r.y = G_MININT; return r; }
        r.x += pixel_edge(p->x);
        r.y += pixel_edge(p->y);
    }
    return r;
}

// A move need not produce a Blood resize event. Resolve the X11 desktop
// origin only on a reader's screen query, never in the idle wait path.
static void refresh_origin(AtkComponent *c, AtkCoordType space) {
    PlasmaNode *p = (PlasmaNode *)c;
    if (space != ATK_XY_SCREEN && !(space == ATK_XY_PARENT && ATK_IS_WINDOW(p))) return;
    while (p && !ATK_IS_WINDOW(p)) p = (PlasmaNode *)atk_object_get_parent(ATK_OBJECT(p));
    float xy[2];
    if (p && p->host && p->screen_origin && blood_ui_panel_origin(p->host,xy,2)) {
        float backing = p->scale / blood_ui_ui_scale(p->host);
        p->x = xy[0] * backing;
        p->y = xy[1] * backing;
    }
}

static void extents(AtkComponent *c, gint *x, gint *y, gint *w, gint *h, AtkCoordType space) {
    refresh_origin(c,space);
    AtkRectangle r = rect((PlasmaNode *)c, space);
    *x = r.x; *y = r.y; *w = r.width; *h = r.height;
}

static gboolean hit(AtkComponent *c, gint x, gint y, AtkCoordType space) {
    AtkRectangle r = rect((PlasmaNode *)c, space);
    return r.x != G_MININT && x >= r.x && y >= r.y && x < r.x + r.width && y < r.y + r.height;
}

static gboolean contains(AtkComponent *c, gint x, gint y, AtkCoordType space) {
    refresh_origin(c,space);
    return hit(c,x,y,space);
}

static AtkObject *child_at(AtkComponent *c, gint x, gint y, AtkCoordType space) {
    PlasmaNode *n = (PlasmaNode *)c;
    refresh_origin(c,space);
    if (space == ATK_XY_PARENT) {
        AtkRectangle r = rect(n, space);
        if (r.x == G_MININT) return NULL;
        x -= r.x; y -= r.y;
    }
    for (guint i=n->children->len; i>0; --i) {
        AtkObject *child = n->children->pdata[i-1];
        if (hit(ATK_COMPONENT(child), x, y, space)) return g_object_ref(child);
    }
    return NULL;
}

static gboolean grab_focus(AtkComponent *c) {
    PlasmaNode *n = (PlasmaNode *)c;
    return n->host && n->id && atk_state_set_contains_state(n->states, ATK_STATE_FOCUSABLE) &&
        blood_ui_post_event(n->host, UI_EV_A11Y_ACTION, UI_A11Y_ACT_FOCUS,
            (int32_t)(uint32_t)n->id, (int32_t)(n->id >> 32)) == 1;
}

static void component_iface(AtkComponentIface *iface) {
    iface->get_extents = extents;
    iface->contains = contains;
    iface->ref_accessible_at_point = child_at;
    iface->grab_focus = grab_focus;
}
