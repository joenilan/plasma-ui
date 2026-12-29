// Stock diagnostic and staged assertions. Build against the exact source staged by plasma_sdk.
#include "linux/text_linux.c"

int main(void) {
    const char *strings[] = {"Launch 🚀", "קיצורים · Shortcuts", "Shortcuts"};
    const float scales[] = {1.0f, 1.25f, 2.0f};
    for (unsigned k = 0; k < 3; ++k) {
        float scale = scales[k];
        UiText *t = ui_text_create(scale);
        if (!t) return 1;
        SizedFont *f = get_font(t, 0, 64*20);
        SizedFont *fb = get_font(t, FALLBACK_SLOT, 64*20);
        if (!f || !fb) return 2;
        printf("primary=%s fallback=%s\n", f->ft->family_name, fb->ft->family_name);
        for (size_t i = 0; i < 3; ++i) {
            const uint8_t *s = (const uint8_t *)strings[i];
            size_t len = strlen(strings[i]);
            const Shaped *g = NULL;
            float width = 0;
            uint32_t n = shape(t, f, fb, s, len, &width, &g);
            float measured = ui_text_measure(t, scale, s, len, 20, 0, NULL, 0);
            unsigned missing = 0, latin = 0, hebrew = 0;
            const char *expected = i == 0 ? "Launch" : "Shortcuts";
            bool staged = getenv("PLASMA_EXPECT_RUNS") != NULL;
            printf("%gx %s measured=%.3f drawn_advance=%.3f visual_latin=",scale,strings[i],measured,width/scale);
            for (uint32_t j=0; j<n; j++) {
                if (!g[j].gid) missing++;
                if (g[j].cluster >= len) return 5;
                uint8_t c = s[g[j].cluster];
                if (staged && c == 0xd7 && (hebrew >= 7 || g[j].cluster != 12 - 2 * hebrew++)) return 6;
                if ((c>='a' && c<='z') || (c>='A' && c<='Z')) {
                    if (staged && expected[latin++] != c) return 7;
                    putchar(c);
                }
            }
            printf(" missing=%u\n", missing);
            if (staged && (missing || expected[latin] || (i == 1 && hebrew != 7))) return 4;
#ifdef PLASMA_STOP_CACHE
            if (i == 1) {
                uint64_t bytes[64] = {0};
                unsigned count = 1;
                for (size_t j=1; j<=len; ++j)
                    if (j == len || (s[j] & 0xc0) != 0x80) bytes[count++] = j;
                float x[192], warm[192];
                if (plasma_field_x(t, scale, s, len, 20, 0, bytes, count, x, 192) != 3*count) return 8;
                if (fabsf(x[0]-measured) > .01f || fabsf(x[count-1]) > .01f) return 9;
                for (unsigned j=0; j<7; ++j) if (x[count+j] <= x[2*count+j]) return 10;
                unsigned slot = t->next_stop;
                for (unsigned j=0; j<1000; ++j) {
                    if (plasma_field_x(t, scale, s, len, 20, 0, bytes, count, warm, 192) != 3*count ||
                        memcmp(warm, x, 3*count*sizeof(float)) || t->next_stop != slot) return 11;
                }
                bytes[1] = 1; // Interior of a Hebrew scalar must not alias the cached result.
                if (plasma_field_x(t, scale, s, len, 20, 0, bytes, count, x, 192)) return 12;
                puts("RTL field bounds and 1000 cached reads passed");
            }
#endif
            if (!n || measured <= 0 || fabsf(measured-width/scale) > 0.01f) return 3;
        }
        ui_text_destroy(t);
    }
    return 0;
}
