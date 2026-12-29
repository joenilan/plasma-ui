// The shape cache keeps compact indices into window-owned, sized fonts.
// Never recycle a glyph key while the current frame can still reference it.
static uint16_t plasma_font(UiText *t, PangoFont *font) {
    for (unsigned i = 0; i < t->run_count; ++i)
        if (t->run_fonts[i] == font) return i + 1;
    if (t->run_count == PLASMA_RUN_FONTS) {
        t->atlas_full = true;
        return 0;
    }
    t->run_fonts[t->run_count++] = g_object_ref(font);
    return t->run_count;
}

static bool plasma_shape(UiText *t, PangoLayout *layout, unsigned *count, float *width) {
    PangoLayoutLine *line = pango_layout_get_line_readonly(layout, 0);
    if (!line) return false;
    uint32_t need = 0;
    for (GSList *r = line->runs; r; r = r->next) {
        PangoGlyphItem *item = r->data;
        need += item->glyphs->num_glyphs;
    }
    if (!need || ensure_shaped(t, need) < need) return false;
    uint32_t n = 0;
    int64_t advance = 0;
    for (GSList *r = line->runs; r; r = r->next) {
        PangoGlyphItem *item = r->data;
        PangoGlyphString *gs = item->glyphs;
        uint16_t index = plasma_font(t, item->item->analysis.font);
        if (!index) return false;
        for (int j = 0; j < gs->num_glyphs; ++j) {
            const PangoGlyphInfo *info = &gs->glyphs[j];
            PangoGlyphGeometry geo = info->geometry;
            t->shaped[n++] = (Shaped){
                .gid = (info->glyph & PANGO_GLYPH_UNKNOWN_FLAG) ? 0 : info->glyph,
                .blank = info->glyph == PANGO_GLYPH_EMPTY,
                .run_font = index,
                .cluster = item->item->offset + gs->log_clusters[j],
                .adv = (float)geo.width / PANGO_SCALE,
                .dx = (float)geo.x_offset / PANGO_SCALE,
                .dy = -(float)geo.y_offset / PANGO_SCALE,
            };
            advance += geo.width;
        }
    }
    *width = (float)advance / PANGO_SCALE;
    *count = n;
    return true;
}

// Compute all logical character edges in one pass over the visual runs.
// This avoids asking Pango to walk the entire line for every cursor stop.
// Blood supplies grapheme boundaries. A cluster like e + acute or a joined
// emoji gets a single extent even when it contains several scalar values.
typedef struct {
    int64_t leading, trailing;
    unsigned level;
} PlasmaEdge;

uint64_t plasma_field_x(UiText *t, float scale, const uint8_t *text, uint64_t len,
                        float size, uint32_t slot, const uint64_t *bytes, uint64_t count,
                        float *out, uint64_t cap) {
    if (!t || !text || !len || len > 1048576 || !out || !bytes || !count || cap < count ||
        !isfinite(size) || size <= 0 || !isfinite(scale) || scale < .25f) return 0;
    bool full = count <= cap / 3 && bytes[0] == 0 && bytes[count-1] == len;
    bool cacheable = full && len <= 4096 && count <= len + 1;
    if (cacheable) {
        for (unsigned i = 0; i < PLASMA_STOP_CACHE; ++i) {
            const PlasmaStops *item = &t->stop_cache[i];
            if (!item->data || item->len != len || item->count != count || item->slot != slot ||
                item->size != size || item->scale != scale) continue;
            const uint8_t *data = item->data;
            if (!memcmp(data, text, len) && !memcmp(data + len, bytes, count * sizeof(*bytes))) {
                memcpy(out, data + len + count * sizeof(*bytes), 3 * count * sizeof(*out));
                return 3 * count;
            }
        }
    }
    if (!full && count == len + 1 && count == cap) return 0;
    for (uint64_t i = 0; i < count; ++i)
        if (bytes[i] > len || (i && bytes[i] < bytes[i-1]) ||
            (bytes[i] < len && (text[bytes[i]] & 0xc0) == 0x80)) return 0;
    uint16_t sm = size >= 1023.984375f ? 65535 : (uint16_t)fmax(1, round((double)size * 64));
    SizedFont *f = get_font(t, slot, sm);
    if (!f) return 0;
    float q4 = roundf(fmaxf((float)sm / 64, 6) * scale * 4);
    PangoLayout *layout = plasma_layout(f->ft, slot, (uint32_t)fminf(65535, fmaxf(24,q4)), text, len);
    if (!layout) return 0;
    const char *s = (const char *)text;
    PangoLayoutLine *line = pango_layout_get_line_readonly(layout, 0);
    int chars = pango_layout_get_character_count(layout);
    PlasmaEdge *edges = g_try_new0(PlasmaEdge, chars + 2);
    int *widths = g_try_new(int, chars);
    uint64_t result = 0;
    if (!line || !edges || !widths || chars < 1) goto done;
    int64_t pen = 0;
    for (GSList *node = line->runs; node; node = node->next) {
        PangoGlyphItem *run = node->data;
        int n = run->item->num_chars;
        unsigned level = run->item->analysis.level;
        int run_width = pango_glyph_string_get_width(run->glyphs);
        int64_t x = (level & 1) ? pen + run_width : pen;
        pango_glyph_item_get_logical_widths(run, s, widths);
#if PANGO_VERSION_CHECK(1,54,0)
        int k = pango_item_get_char_offset(run->item);
#else
        int k = g_utf8_pointer_to_offset(s, s + run->item->offset);
#endif
        if (k < 0 || n < 0 || k > chars - n) goto done;
        for (int j = 0; j < n; ++j) {
            int64_t next = x + ((level & 1) ? -(int64_t)widths[j] : widths[j]);
            edges[k+j+1] = (PlasmaEdge){ x, next, level };
            x = next;
        }
        pen += run_width;
    }
    bool rtl = pango_layout_line_get_resolved_direction(line) == PANGO_DIRECTION_RTL;
    edges[0].trailing = rtl ? pen : 0;
    edges[chars+1].leading = rtl ? 0 : pen;
    edges[0].level = edges[chars+1].level = rtl;
    const float unit = 1.0f / (PANGO_SCALE * scale);
    const char *p = s;
    int k = 0;
    for (uint64_t i = 0; i < count; ++i) {
        while (p < s + bytes[i]) { p = g_utf8_next_char(p); ++k; }
        PlasmaEdge a = edges[k], b = edges[k+1];
        // Prefer the side with the paragraph direction at a bidi boundary.
        out[i] = ((a.level & 1) == rtl ? a.trailing : b.leading) * unit;
        if (full) {
            out[count+i] = b.leading * unit;
            out[2*count+i] = b.leading * unit;
            if (i) out[2*count+i-1] = a.trailing * unit;
        }
    }
    result = full ? count * 3 : count;
    if (cacheable) {
        size_t offsets = count * sizeof(*bytes), floats = result * sizeof(*out);
        uint8_t *data = malloc(len + offsets + floats);
        if (data) {
            memcpy(data, text, len);
            memcpy(data + len, bytes, offsets);
            memcpy(data + len + offsets, out, floats);
            PlasmaStops *item = &t->stop_cache[t->next_stop++ % PLASMA_STOP_CACHE];
            free(item->data);
            *item = (PlasmaStops){ slot, size, scale, len, count, data };
        }
    }
done:
    g_free(edges);
    g_free(widths);
    g_object_unref(layout);
    return result;
}
