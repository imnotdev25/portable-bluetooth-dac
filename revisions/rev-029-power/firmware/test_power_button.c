#include "power_button.h"
#include <assert.h>
#include <stdio.h>
static void exercise(uint32_t start) {
    dac_button b=dac_boot(false,true,start); /* non-button boot with POWER held */
    assert(dac_tick(&b,true,start+5000)==DAC_NONE);
    assert(dac_tick(&b,false,start+5001)==DAC_NONE);
    assert(dac_tick(&b,false,start+5040)==DAC_NONE);
    assert(dac_tick(&b,false,start+5041)==DAC_SLEEP);
    b=dac_boot(false,false,start); /* cold boot released */
    assert(dac_tick(&b,false,start+39)==DAC_NONE);
    assert(dac_tick(&b,false,start+40)==DAC_SLEEP);
    b=dac_boot(true,true,start); /* wake held longer than active-hold threshold */
    assert(dac_tick(&b,true,start+9000)==DAC_NONE);
    assert(dac_tick(&b,false,start+9010)==DAC_NONE);
    assert(dac_tick(&b,false,start+9049)==DAC_NONE);
    assert(dac_tick(&b,false,start+9050)==DAC_NONE && b.phase==DAC_ACTIVE);
    assert(dac_tick(&b,true,start+9100)==DAC_NONE);
    assert(dac_tick(&b,false,start+9300)==DAC_NONE); /* short active tap */
    assert(dac_tick(&b,true,start+9400)==DAC_NONE);
    assert(dac_tick(&b,false,start+10300)==DAC_NONE);
    assert(dac_tick(&b,true,start+10301)==DAC_NONE); /* bounce resets timer */
    assert(dac_tick(&b,true,start+12299)==DAC_NONE); /* 1998 ms from last low */
    assert(dac_tick(&b,true,start+12300)==DAC_NONE); /* 1999 ms */
    assert(dac_tick(&b,true,start+12301)==DAC_MUTE); /* 2000 ms */
    assert(dac_tick(&b,true,start+20000)==DAC_NONE);
    assert(dac_tick(&b,false,start+20010)==DAC_NONE);
    assert(dac_tick(&b,true,start+20030)==DAC_NONE); /* release bounced */
    assert(dac_tick(&b,false,start+20050)==DAC_NONE);
    assert(dac_tick(&b,false,start+20089)==DAC_NONE);
    assert(dac_tick(&b,false,start+20090)==DAC_SLEEP);
    b=dac_boot(true,false,start);
    assert(dac_tick(&b,false,start+39)==DAC_NONE);
    assert(dac_tick(&b,false,start+40)==DAC_NONE && b.phase==DAC_ACTIVE);
    assert(dac_tick(&b,true,start+100)==DAC_NONE);
    assert(dac_tick(&b,true,start+2099)==DAC_NONE);
    assert(dac_tick(&b,false,start+2100)==DAC_NONE);
}
int main(void) {
    exercise(0);
    exercise(UINT32_MAX-10000u);
    puts("PASS: cold/USB boot, held wake, short taps, bounce/hysteresis, exact 2 s boundary, timer wrap");
}