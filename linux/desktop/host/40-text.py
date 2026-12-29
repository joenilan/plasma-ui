"""Use Pango runs for mixed text in a disposable Blood 0.0.26 Linux host."""
from pathlib import Path
import sys
import shutil

ui = Path(sys.argv[1])
linux = ui / 'linux'
for name in ('text-layout.inc', 'text-shape.inc', 'text-raster.inc'):
    shutil.copy(Path(__file__).with_name(name), linux / name)


def change(source, anchor, replacement):
    if source.count(anchor) != 1:
        raise SystemExit(f'Unexpected Blood text source at {anchor!r}')
    return source.replace(anchor, replacement.replace('@', anchor))


# Include the native libraries even in probes that do not use plasma.typeset.
package = ui / 'package.blood'
package.write_text(change(package.read_text(), '"optional=harfbuzz",',
    '@\n                "pangocairo-1.0", "pango-1.0", "cairo", "gobject-2.0", "glib-2.0",'))
draw = linux / 'text_linux.c'
s = change(draw.read_text(), '#include "hb_linux.h"', '@\n#include "text-layout.inc"')
s = change(s, '    bool     blank;', '@\n    uint16_t run_font;')
s = change(s, 'struct UiText {', '''#define PLASMA_RUN_FONTS 256u
// Keep a small per-window cache for text fields that rebuild without edits.
typedef struct {
    uint32_t slot;
    float size, scale;
    uint64_t len, count;
    void *data;
} PlasmaStops;
#define PLASMA_STOP_CACHE 8u
@
    PlasmaStops stop_cache[PLASMA_STOP_CACHE];
    unsigned next_stop;
    PangoFont *run_fonts[PLASMA_RUN_FONTS];
    uint16_t run_count;''')
s = change(s, 'static void forget_shapes(UiText *t) {', '''@
    for (unsigned i = 0; i < t->run_count; ++i) g_object_unref(t->run_fonts[i]);
    t->run_count = 0;
    for (unsigned i = 0; i < PLASMA_STOP_CACHE; ++i) {
        free(t->stop_cache[i].data);
        t->stop_cache[i].data = NULL;
    }''')
s = change(s, '    if (!t || !t->atlas_full) return false;', '''@
    if (t->run_count == PLASMA_RUN_FONTS) forget_shapes(t);''')
s = change(s, 'static const GlyphEntry *raster(', '#include "text-raster.inc"\n@')
s = change(s, '    GlyphEntry *e = &t->glyphs[ix];', '''@
    if (f->key & 0x80000000u) {
        unsigned index = (f->key >> 16) & 0x7fffu;
        return plasma_raster(t, e, key, t->run_fonts[index-1], gid, subbin);
    }''')
s = change(s, 'static uint32_t shape(', '#include "text-shape.inc"\n@')
s = change(s, '    ui_hb_shape_utf8(f->hb, f->ft, t->buf, s, len);', '''    PangoLayout *layout = plasma_layout(f->ft, f->key >> 16, f->key & 65535u, s, len);
    unsigned mixed = 0;
    float advance = 0;
    if (layout) {
        bool ok = plasma_shape(t, layout, &mixed, &advance);
        g_object_unref(layout);
        if (!ok) mixed = 0;
    }
    if (!mixed) ui_hb_shape_utf8(f->hb, f->ft, t->buf, s, len);''')
for fn in ('infos', 'positions'):
    getter = f'hb_buffer_get_glyph_{fn}(t->buf, &count)'
    s = change(s, getter, 'mixed ? NULL : @')
s = change(s, '    uint32_t n = ensure_shaped(t, (uint32_t)count);\n    float w = 0.0f;\n    for (uint32_t i = 0; i < n; i++) {',
'''    if (mixed) count = mixed;
    uint32_t n = ensure_shaped(t, (uint32_t)count);
    float w = mixed ? advance : 0.0f;
    for (uint32_t i = 0; !mixed && i < n; i++) {''')
s = change(s, '        if (!g->blank) emit_glyph(t, em, g->fb ? fb : f, g->gid, pen + g->dx, base_px, g->dy);',
'''        if (!g->blank && g->run_font) {
            SizedFont pf = { .key = 0x80000000u | ((uint32_t)g->run_font << 16) | (f->key & 65535u) };
            emit_glyph(t, em, &pf, g->gid, pen + g->dx, base_px, g->dy);
        } else if (!g->blank) emit_glyph(t, em, g->fb ? fb : f, g->gid, pen + g->dx, base_px, g->dy);''')
draw.write_text(s)

measure = linux / 'wgpu_linux.c'
s = change(measure.read_text(), '#include "hb_linux.h"', '@\n#include "text-layout.inc"')
s = change(s, '    ui_hb_shape_utf8(f->hb, f->ft, g_measure.buf, text, (uint32_t)text_len);',
'''    PangoLayout *layout = plasma_layout(f->ft, face, px_q4, text, text_len);
    if (layout) {
        int width;
        pango_layout_get_size(layout, &width, NULL);
        g_object_unref(layout);
        float points = (float)width / (PANGO_SCALE * sc);
        if (cacheable) ui_measure_width_store(&g_measure.widths[wslot], owner_id, wh, points,
            px_q4, scale_bits, size_milli, face, text, (size_t)text_len);
        pthread_mutex_unlock(&g_measure_mu);
        return points;
    }
@''')
measure.write_text(s)

shell = linux / 'shell_linux.c'
s = change(shell.read_text(), '''// Linux has no native caret map: pkg/ui/field_offsets.blood lays the line out in Blood
// over blood_ui_measure_text when this returns 0.''', '''// Plain text and unsupported hosts keep the portable Blood layout.''')
s = change(s, '    (void)host; (void)text; (void)len; (void)size; (void)face; (void)bytes; (void)count; (void)out; (void)cap;',
'''#if UI_LINUX_HAS_SHELL && UI_LINUX_HAS_TEXT
    extern uint64_t plasma_field_x(UiText *, float, const uint8_t *, uint64_t, float, uint32_t,
                                   const uint64_t *, uint64_t, float *, uint64_t);
    BORROW_SHELL(s, host);
    if (s && s->gpu && face <= UINT32_MAX)
        return plasma_field_x(ui_gpu_text(s->gpu), effective_scale(s), text, len, size,
                              face & 255u, bytes, count, out, cap);
#else
@
#endif''')
shell.write_text(s)
