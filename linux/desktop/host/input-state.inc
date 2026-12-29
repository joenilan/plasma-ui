    struct wl_touch *wl_touch;
    uint8_t touch_opcode;
    struct {
        uint64_t deadline;
        uint32_t count, id, mods;
        double start_x, start_y, x, y;
        bool pressed;
    } touch;
