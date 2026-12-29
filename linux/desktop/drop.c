#include <stdint.h>

// Defined by the staged host. A stock Blood host leaves it null.
extern uint32_t blood_linux_drop_ready(uint64_t handle) __attribute__((weak));

uint32_t plasma_desktop_drop_ready(uint64_t handle) {
    return blood_linux_drop_ready ? blood_linux_drop_ready(handle) : 0;
}

extern uint32_t blood_linux_drop_next(uint64_t, float *, uint64_t) __attribute__((weak));
extern uint64_t blood_linux_drop_read(uint64_t, uint8_t *, uint64_t) __attribute__((weak));
extern void blood_linux_drop_finish(uint64_t, uint32_t) __attribute__((weak));

uint32_t plasma_desktop_drop_next(uint64_t host, float *xy, uint64_t cap) {
    return blood_linux_drop_next ? blood_linux_drop_next(host, xy, cap) : 0;
}

uint64_t plasma_desktop_drop_read(uint64_t host, uint8_t *out, uint64_t cap) {
    return blood_linux_drop_read ? blood_linux_drop_read(host, out, cap) : 0;
}

void plasma_desktop_drop_finish(uint64_t host, uint32_t ok) {
    if (blood_linux_drop_finish) blood_linux_drop_finish(host, ok);
}
