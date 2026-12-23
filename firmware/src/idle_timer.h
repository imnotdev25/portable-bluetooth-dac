#ifndef DAC_IDLE_TIMER_H
#define DAC_IDLE_TIMER_H

#include <stdbool.h>
#include <stdint.h>

enum {
    DAC_UNPAIRED_SLEEP_MS = 2 * 60 * 1000,
    DAC_PAUSED_SLEEP_MS = 5 * 60 * 1000,
};

typedef struct {
    uint32_t last_activity;
    bool connected;
} dac_idle;

static inline void dac_idle_touch(dac_idle *idle, uint32_t now)
{
    idle->last_activity = now;
}

static inline bool dac_idle_tick(dac_idle *idle, uint32_t now,
                                 bool connected, bool playing,
                                 bool pairing, bool button_down)
{
    if (connected != idle->connected || playing || button_down)
        dac_idle_touch(idle, now);
    idle->connected = connected;

    const uint32_t timeout = connected ? DAC_PAUSED_SLEEP_MS : DAC_UNPAIRED_SLEEP_MS;
    return !pairing && now - idle->last_activity >= timeout;
}

#endif
