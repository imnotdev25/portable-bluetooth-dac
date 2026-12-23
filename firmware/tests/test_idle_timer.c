#include "idle_timer.h"
#include <assert.h>

int main(void)
{
    dac_idle idle = {0};
    assert(!dac_idle_tick(&idle, DAC_UNPAIRED_SLEEP_MS, false, false, true, false));
    assert(!dac_idle_tick(&idle, DAC_UNPAIRED_SLEEP_MS - 1, false, false, false, false));
    assert(dac_idle_tick(&idle, DAC_UNPAIRED_SLEEP_MS, false, false, false, false));

    const uint32_t joined = DAC_UNPAIRED_SLEEP_MS + 1;
    assert(!dac_idle_tick(&idle, joined, true, false, false, false));
    assert(!dac_idle_tick(&idle, joined + DAC_PAUSED_SLEEP_MS - 1, true, false, false, false));
    assert(dac_idle_tick(&idle, joined + DAC_PAUSED_SLEEP_MS, true, false, false, false));

    const uint32_t playing = joined + 2 * DAC_PAUSED_SLEEP_MS;
    assert(!dac_idle_tick(&idle, playing, true, true, false, false));
    assert(!dac_idle_tick(&idle, playing + DAC_PAUSED_SLEEP_MS - 1, true, false, false, false));

    const uint32_t disconnected = playing + DAC_PAUSED_SLEEP_MS;
    assert(!dac_idle_tick(&idle, disconnected, false, false, false, false));
    assert(dac_idle_tick(&idle, disconnected + DAC_UNPAIRED_SLEEP_MS, false, false, false, false));
    assert(!dac_idle_tick(&idle, disconnected + DAC_UNPAIRED_SLEEP_MS, false, false, false, true));

    const uint32_t reopened = UINT32_MAX - DAC_UNPAIRED_SLEEP_MS / 2;
    dac_idle_touch(&idle, reopened);
    assert(!dac_idle_tick(&idle, reopened + DAC_UNPAIRED_SLEEP_MS - 1, false, false, false, false));
    assert(dac_idle_tick(&idle, reopened + DAC_UNPAIRED_SLEEP_MS, false, false, false, false));
    return 0;
}
