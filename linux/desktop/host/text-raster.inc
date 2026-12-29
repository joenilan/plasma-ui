// Rasterize with the exact sized font Pango selected for this run, including
// variable fonts. Blood's monochrome atlas stores coverage, not RGB layers.
static const GlyphEntry *plasma_raster(UiText *t, GlyphEntry *e, uint64_t key,
                                       PangoFont *font, uint32_t gid, uint32_t bin) {
    *e = (GlyphEntry){ .key = key, .used = true };
    PangoRectangle ink;
    pango_font_get_glyph_extents(font, gid, &ink, NULL);
    if (ink.width <= 0 || ink.height <= 0) return e;
    pango_extents_to_pixels(&ink, NULL);
    // Leave room for the quarter-pixel shift and antialiasing.
    uint32_t w = ink.width + 3, h = ink.height + 2;
    if (w > GLYPH_MAX_PX || h > GLYPH_MAX_PX || abs(ink.x) > 32765 || abs(ink.y) > 32765) return e;
    uint32_t x = t->shelf_x, y = t->shelf_y, row = t->shelf_h;
    if (x + w + 1 >= UI_ATLAS_DIM) { x = 1; y += row + 1; row = 0; }
    if (y + h + 1 >= UI_ATLAS_DIM) { t->atlas_full = true; return NULL; }
    cairo_scaled_font_t *scaled = pango_cairo_font_get_scaled_font(PANGO_CAIRO_FONT(font));
    if (!scaled) return e;
    // Wrap the entire aligned row. Clip so no neighbouring tile can change.
    cairo_surface_t *surface = cairo_image_surface_create_for_data(
        t->atlas + (size_t)y * UI_ATLAS_DIM, CAIRO_FORMAT_A8, UI_ATLAS_DIM, h, UI_ATLAS_DIM);
    cairo_t *cr = cairo_create(surface);
    cairo_rectangle(cr, x, 0, w, h);
    cairo_clip(cr);
    cairo_set_scaled_font(cr, scaled);
    cairo_glyph_t glyph = { gid, (double)x + 1 - ink.x + bin * .25, 1.0 - ink.y };
    cairo_show_glyphs(cr, &glyph, 1);
    bool ok = cairo_status(cr) == CAIRO_STATUS_SUCCESS;
    cairo_destroy(cr);
    cairo_surface_flush(surface);
    cairo_surface_destroy(surface);
    if (!ok) return e;
    t->shelf_x = x + w + 1;
    t->shelf_y = y;
    t->shelf_h = h > row ? h : row;
    if (y < t->dirty_y0) t->dirty_y0 = y;
    if (y + h > t->dirty_y1) t->dirty_y1 = y + h;
    e->x = x; e->y = y; e->w = w; e->h = h;
    e->bx = ink.x - 1; e->by = 1 - ink.y;
    return e;
}
