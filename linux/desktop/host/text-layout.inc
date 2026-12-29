// Shared by width, atlas shaping and the field stops. All three callers use
// the SDK's quarter-pixel size and the same resolved FreeType family.
#include <pango/pangocairo.h>

static PangoLayout *plasma_layout(FT_Face ft, uint32_t slot, uint32_t q4,
                                  const uint8_t *text, uint64_t len) {
    if (!ft || !ft->family_name || !text || !len || len > 1048576) return NULL;
    // Keep the stock fast path for Western labels and punctuation. Let
    // Pango itemize the whole paragraph even if just one run needs fallback.
    uint64_t i = 0;
    while (i < len && text[i] < 0xcc) ++i;
    if (i == len || !g_utf8_validate((const char *)text, len, NULL)) return NULL;
    if (memchr(text, '\n', len) || memchr(text, '\r', len)) return NULL;
    PangoContext *ctx = pango_font_map_create_context(pango_cairo_font_map_get_default());
    pango_context_set_round_glyph_positions(ctx, FALSE);
    PangoLayout *layout = pango_layout_new(ctx);
    g_object_unref(ctx);
    PangoFontDescription *desc = pango_font_description_new();
    pango_font_description_set_family(desc, ft->family_name);
    PangoWeight weight = (ft->style_flags & FT_STYLE_FLAG_BOLD) ? PANGO_WEIGHT_BOLD : PANGO_WEIGHT_NORMAL;
    if (slot == 1) weight = PANGO_WEIGHT_MEDIUM;
    if (slot == 2) weight = PANGO_WEIGHT_SEMIBOLD;
    if (slot == 3) weight = PANGO_WEIGHT_BOLD;
    if (slot == UI_FACE_LIGHT) weight = PANGO_WEIGHT_LIGHT;
    pango_font_description_set_weight(desc, weight);
    if (ft->style_flags & FT_STYLE_FLAG_ITALIC)
        pango_font_description_set_style(desc, PANGO_STYLE_ITALIC);
    pango_font_description_set_absolute_size(desc, (double)q4 * PANGO_SCALE / 4);
    pango_layout_set_font_description(layout, desc);
    pango_font_description_free(desc);
    pango_layout_set_single_paragraph_mode(layout, TRUE);
    pango_layout_set_text(layout, (const char *)text, (int)len);
    return layout;
}
