#include <stdint.h>

// Defined by the staged host. A stock Blood host leaves it null.
extern uint32_t blood_linux_window_caps(uint64_t handle) __attribute__((weak));

uint32_t plasma_desktop_window_caps(uint64_t handle) {
    return blood_linux_window_caps ? blood_linux_window_caps(handle) : 0;
}
