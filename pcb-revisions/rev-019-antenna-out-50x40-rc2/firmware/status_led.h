#ifndef DAC_STATUS_LED_H
#define DAC_STATUS_LED_H

#include <stdbool.h>
#include <stdint.h>

#define DAC_STATUS_LED_GPIO 21

/* Call from the application LED task, using a consistent snapshot of the
 * A2DP sink state. elapsed_ms is monotonic time since the last state change. */
static inline bool dac_status_led_level(bool ready, bool connected,
                                        bool streaming, uint32_t elapsed_ms)
{
    if (!ready) return false;
    if (!connected) return elapsed_ms % 2000u < 100u;
    if (!streaming) return true;
    return elapsed_ms % 1000u >= 100u;
}

#endif
