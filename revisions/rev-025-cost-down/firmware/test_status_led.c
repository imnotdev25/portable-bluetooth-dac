#include "status_led.h"
#include <assert.h>

int main(void)
{
    for (unsigned i = 0; i < 4; ++i)
        assert(!dac_status_led_level(false, i & 1u, i & 2u, 0));
    assert(dac_status_led_level(true, false, false, 99));
    assert(!dac_status_led_level(true, false, false, 100));
    assert(!dac_status_led_level(true, false, true, 1999)); /* stale stream */
    assert(dac_status_led_level(true, false, false, 2000));
    assert(dac_status_led_level(true, true, false, UINT32_MAX));
    assert(!dac_status_led_level(true, true, true, 99));
    assert(dac_status_led_level(true, true, true, 100));
    assert(dac_status_led_level(true, true, true, 999));
    assert(!dac_status_led_level(true, true, true, 1000));
    return 0;
}
