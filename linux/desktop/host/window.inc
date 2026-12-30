// Private to the staged shell. Bit layout shared with desktop/window.blood.
enum {
    BAR_MOVE = 1, BAR_MIN = 2, BAR_MAX = 4, BAR_MENU = 8, BAR_DECORATE = 16,
    BAR_MAXIMIZED = 32, BAR_FULL = 64, BAR_ACTIVE = 128, BAR_CLIENT = 256,
    BAR_RESTORE = 512, BAR_UNDECORATE = 1024, BAR_RESIZE = 2048
};
typedef struct {
    uint32_t state, pending, serial, menu_serial, menu_key;
    xcb_atom_t supported, move, hidden, horiz, vert, menu, motif, change, active;
    int16_t root_x, root_y;
    bool left;
} PlasmaWindow;
