#ifndef DAC_POWER_BUTTON_H
#define DAC_POWER_BUTTON_H
#include <stdbool.h>
#include <stdint.h>

/* GPIO34 has an external pull-up. Feed the raw (active-low) button at ~10 ms.
 * Cold/USB recovery enters standby; only EXT0 wake starts the application.
 * Require a stable release before sleep and before timing another press. */
typedef enum { DAC_START_RELEASE, DAC_ACTIVE, DAC_OFF_RELEASE } dac_phase;
typedef enum { DAC_NONE, DAC_MUTE, DAC_SLEEP } dac_action;
typedef struct { dac_phase phase; bool sample; uint32_t since; } dac_button;
static inline dac_button dac_boot(bool button_wake, bool down, uint32_t now) {
    return (dac_button){button_wake ? DAC_START_RELEASE : DAC_OFF_RELEASE, down, now};
}
static inline dac_action dac_tick(dac_button *b, bool down, uint32_t now) {
    if (down != b->sample) { b->sample = down; b->since = now; }
    uint32_t t = now - b->since;
    if (b->phase == DAC_ACTIVE && down && t >= 2000u) {
        b->phase = DAC_OFF_RELEASE; return DAC_MUTE;
    }
    if (!down && t >= 40u) {
        if (b->phase == DAC_OFF_RELEASE) return DAC_SLEEP;
        if (b->phase == DAC_START_RELEASE) b->phase = DAC_ACTIVE;
    }
    return DAC_NONE;
}
#endif
