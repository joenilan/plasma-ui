#include <stdint.h>

// Defined by the staged host. A stock Blood host leaves it null.
extern uint32_t blood_linux_window_caps(uint64_t handle) __attribute__((weak));

uint32_t plasma_desktop_window_caps(uint64_t handle) {
    return blood_linux_window_caps ? blood_linux_window_caps(handle) : 0;
}

extern uint32_t blood_linux_window_request(uint64_t, uint32_t, float, float) __attribute__((weak));

uint32_t plasma_desktop_window_request(uint64_t handle, uint32_t op, float x, float y) {
    return blood_linux_window_request ? blood_linux_window_request(handle, op, x, y) : 0;
}

extern uint32_t blood_linux_tray(uint64_t, uint32_t, uint32_t, uint32_t) __attribute__((weak));

uint32_t plasma_desktop_tray(uint64_t handle, uint32_t op, uint32_t accent, uint32_t background) {
    return blood_linux_tray ? blood_linux_tray(handle, op, accent, background) : 0;
}

extern uint32_t blood_linux_preview(uint64_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t) __attribute__((weak));
uint32_t plasma_desktop_preview(uint64_t handle, uint32_t op, uint32_t x, uint32_t y, uint32_t w, uint32_t h) {
    return blood_linux_preview ? blood_linux_preview(handle, op, x, y, w, h) : 0;
}
