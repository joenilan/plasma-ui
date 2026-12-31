// Linux static labels. Pango owns BiDi, itemization, shaping and font fallback.
// No callbacks, external pointers or native layout objects cross the Blood ABI.
#include <pango/pangocairo.h>
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

enum { OK, GROW, INVALID, NARROW, LIMIT, FAILED };

// Include overhanging ink as well as logical line boxes in the texture.
static PangoRectangle bounds(PangoLayout *layout) {
    PangoRectangle ink, logical;
    pango_layout_get_pixel_extents(layout, &ink, &logical);
    if (ink.width == 0 || ink.height == 0) return logical;
    int x = MIN(ink.x,logical.x), y = MIN(ink.y,logical.y);
    return (PangoRectangle) {
        x, y, MAX(ink.x+ink.width,logical.x+logical.width)-x,
        MAX(ink.y+ink.height,logical.y+logical.height)-y
    };
}

// Pango's negative height is a per-paragraph limit. Our limit covers the
// entire label, including explicit newlines. Re-shape the retained prefix
// with the ellipsis so the final line gets correct ordering and kerning.
static int fit(PangoLayout **inout, const char *text, int width, int lines, uint32_t *end) {
    PangoLayout *full = *inout;
    int count = pango_layout_get_line_count(full);
    if (count <= lines && bounds(full).width <= width) return OK;
    const PangoLayoutLine *last = pango_layout_get_line_readonly(full, MIN(lines,count)-1);
    if (!last) return FAILED;
    const char *pos = text+last->start_index+last->length;
    const PangoLogAttr *attrs = pango_layout_get_log_attrs_readonly(full,NULL);
    int index = (int)g_utf8_pointer_to_offset(text,pos);
    PangoLayout *trial = pango_layout_copy(full);
    GString *prefix = g_string_new_len(text,pos-text);
    int result = NARROW;
    for (;;) {
        if (attrs[index].is_cursor_position && (!index || !attrs[index-1].is_white)) {
            g_string_truncate(prefix,pos-text);
            g_string_append(prefix,"…");
            pango_layout_set_text(trial,prefix->str,(int)prefix->len);
            if (pango_layout_get_line_count(trial) <= lines && bounds(trial).width <= width) {
                *end = (uint32_t)(pos-text);
                *inout = trial;
                trial = full;
                result = OK;
                break;
            }
        }
        if (!index) break;
        pos = g_utf8_prev_char(pos);
        index--;
    }
    g_string_free(prefix,TRUE);
    g_object_unref(trial);
    return result;
}

// Cairo ARGB32 is native-endian and premultiplied. Blood accepts straight
// sRGB RGBA8. The caller's byte slice does not promise uint32_t alignment.
static uint8_t straight(uint32_t c, uint32_t a) {
    return a ? (uint8_t)MIN(255u,((c&255u)*255u+a/2)/a) : 0;
}

static int paint(PangoLayout *layout, PangoRectangle box, uint32_t rgb, uint8_t *out) {
    // Paint directly into reusable Blood storage if it meets Cairo's native
    // alignment and stride requirements. Keep the ABI valid for sliced buffers.
    int pitch = cairo_format_stride_for_width(CAIRO_FORMAT_ARGB32,box.width);
    cairo_surface_t *surface;
    if ((uintptr_t)out % _Alignof(max_align_t) == 0 && pitch == 4*box.width) {
        memset(out,0,(size_t)pitch*box.height);
        surface = cairo_image_surface_create_for_data(out,CAIRO_FORMAT_ARGB32,box.width,box.height,pitch);
    } else {
        surface = cairo_image_surface_create(CAIRO_FORMAT_ARGB32,box.width,box.height);
    }
    cairo_t *cr = cairo_create(surface);
    cairo_set_source_rgb(cr,((rgb>>16)&255)/255.,((rgb>>8)&255)/255.,(rgb&255)/255.);
    cairo_move_to(cr,-box.x,-box.y);
    pango_cairo_show_layout(cr,layout);
    cairo_surface_flush(surface);
    int result = FAILED;
    if (cairo_status(cr)==CAIRO_STATUS_SUCCESS && cairo_surface_status(surface)==CAIRO_STATUS_SUCCESS) {
        const uint8_t *data = cairo_image_surface_get_data(surface);
        int stride = cairo_image_surface_get_stride(surface);
        for (int y=0; y<box.height; y++) {
            const uint8_t *row = data+y*stride;
            for (int x=0; x<box.width; x++) {
                uint32_t pixel;
                memcpy(&pixel,row+4*x,sizeof pixel);
                uint32_t a=pixel>>24;
                *out++=straight(pixel>>16,a);
                *out++=straight(pixel>>8,a);
                *out++=straight(pixel,a);
                *out++=(uint8_t)a;
            }
        }
        result=OK;
    }
    cairo_destroy(cr);
    cairo_surface_destroy(surface);
    return result;
}

uint32_t plasma_typeset_render(const uint8_t *bytes, uint64_t length,
        float width, float size, float scale, uint32_t lines, uint32_t rgb,
        uint32_t *info, uint64_t slots, uint8_t *out, uint64_t capacity) {
    if (!bytes || !length || !info || slots < 6 || !isfinite(width) || width <= 0 ||
        !isfinite(size) || size < 6 || size > 128 || !isfinite(scale) || scale < .5f ||
        scale > 4 || lines < 1 || lines > 32) return INVALID;
    if (length > 8192 || width*scale > 4096) return LIMIT;
    const char *text=(const char *)bytes;
    if (!g_utf8_validate(text,(gssize)length,NULL)) return INVALID;
    int pixels=(int)floorf(width*scale);
    if (pixels < 1) return NARROW;
    PangoContext *context=pango_font_map_create_context(pango_cairo_font_map_get_default());
    // The texture is transparent, so a desktop's LCD smoothing would leave
    // colored edges on the text. Its hinting choices still apply.
    cairo_font_options_t *smooth=cairo_font_options_create();
    cairo_font_options_set_antialias(smooth,CAIRO_ANTIALIAS_GRAY);
    pango_cairo_context_set_font_options(context,smooth);
    cairo_font_options_destroy(smooth);
    PangoLayout *layout=pango_layout_new(context);
    g_object_unref(context);
    PangoFontDescription *font=pango_font_description_new();
    pango_font_description_set_family(font,"sans-serif");
    pango_font_description_set_absolute_size(font, size*scale*PANGO_SCALE);
    pango_layout_set_font_description(layout,font);
    pango_font_description_free(font);
    pango_layout_set_width(layout,pixels*PANGO_SCALE);
    pango_layout_set_wrap(layout,PANGO_WRAP_WORD_CHAR);
    pango_layout_set_text(layout,text,(int)length);
    uint32_t end=(uint32_t)length;
    int status=fit(&layout,text,pixels,(int)lines,&end);
    if (status==OK) {
        PangoRectangle box=bounds(layout);
        if (box.width < 1) box.width=1;
        if (box.height < 1 || box.height > 2048 || box.width > pixels ||
            (uint64_t)box.width*box.height > 4194304) {
            status=LIMIT;
        } else {
            info[0]=(uint32_t)box.width;
            info[1]=(uint32_t)box.height;
            info[2]=(uint32_t)(pango_layout_get_baseline(layout)/PANGO_SCALE-box.y);
            info[3]=(uint32_t)pango_layout_get_line_count(layout);
            info[4]=end;
            info[5]=(uint32_t)pango_layout_get_unknown_glyphs_count(layout);
            if (!out || capacity < 4ull*info[0]*info[1]) status=GROW;
            else status=paint(layout,box,rgb,out);
        }
    }
    g_object_unref(layout);
    return (uint32_t)status;
}
