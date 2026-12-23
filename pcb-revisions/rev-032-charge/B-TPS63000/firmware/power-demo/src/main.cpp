// Power bring-up only, not the Bluetooth player. No I2S clocks or unmute.
#include <Arduino.h>
#include <esp_sleep.h>
#include <driver/rtc_io.h>
#include "../../power_button.h"

static constexpr gpio_num_t powerPin = GPIO_NUM_34;  // external R50 pull-up
static constexpr int mutePin = 33;                  // LOW mutes DAC and amp
static constexpr int audioEn = 23;
static dac_button button;

// This demo never attaches the I2S peripheral. A player must hold mute with
// clocks running for the DAC ramp, then detach I2S before calling this.
static void audioOff() {
    digitalWrite(mutePin, LOW);
    pinMode(mutePin, OUTPUT);
    for (int pin = 25; pin <= 27; ++pin) {
        digitalWrite(pin, LOW);
        pinMode(pin, OUTPUT);
    }
    digitalWrite(audioEn, LOW);
    pinMode(audioEn, OUTPUT);
}

void setup() {
    audioOff();
    const bool woke = esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_EXT0;
    if (woke) ESP_ERROR_CHECK(rtc_gpio_deinit(powerPin));
    pinMode(powerPin, INPUT);
    if (woke) digitalWrite(audioEn, HIGH); // muted rail evaluation only
    pinMode(21, OUTPUT);  // D3 shows the awake state for this demo
    digitalWrite(21, woke ? HIGH : LOW);
    button = dac_boot(woke, digitalRead(powerPin) == LOW, millis());
}

void loop() {
    switch (dac_tick(&button, digitalRead(powerPin) == LOW, millis())) {
    case DAC_MUTE:
        digitalWrite(mutePin, LOW);
        digitalWrite(21, LOW);
        break;
    case DAC_SLEEP:
        audioOff();
        ESP_ERROR_CHECK(esp_sleep_enable_ext0_wakeup(powerPin, 0));
        esp_deep_sleep_start();
        break;
    default: break;
    }
    delay(10);
}
