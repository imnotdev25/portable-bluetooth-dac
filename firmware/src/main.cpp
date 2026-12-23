#include <Arduino.h>
#include <BluetoothA2DPSink.h>
#include <driver/gpio.h>
#include <driver/rtc_io.h>
#include <esp_bt.h>
#include <esp_sleep.h>

#include "cue_output.h"
#include "idle_timer.h"
#include "power_button.h"
#include "status_led.h"

namespace {
constexpr gpio_num_t powerPin = GPIO_NUM_34;  // External pull-up on Rev 033A.
constexpr gpio_num_t mutePin = GPIO_NUM_33;   // LOW mutes both audio ICs.
constexpr int audioEnablePin = 23;
constexpr int pairPin = 32;
constexpr int bitClockPin = 25;
constexpr int wordClockPin = 26;
constexpr int dataOutPin = 27;
constexpr uint32_t pairWindowMs = DAC_UNPAIRED_SLEEP_MS;
constexpr uint32_t unmuteDelayMs = 120;
constexpr uint32_t frameTimeoutMs = 250;
constexpr uint32_t buttonDebounceMs = 40;

class ClassicAudioSink final : public BluetoothA2DPSink {
public:
    using BluetoothA2DPSink::BluetoothA2DPSink;

protected:
    bool bt_start() override {
        // Arduino's default controller starts in dual mode. A2DP needs Classic only.
        esp_bt_controller_config_t config = BT_CONTROLLER_INIT_CONFIG_DEFAULT();
        config.mode = ESP_BT_MODE_CLASSIC_BT;
        return esp_bt_controller_init(&config) == ESP_OK &&
               esp_bt_controller_enable(ESP_BT_MODE_CLASSIC_BT) == ESP_OK;
    }
};

CueOutput output(mutePin);
ClassicAudioSink sink(output);
dac_button powerButton;
portMUX_TYPE audioLock = portMUX_INITIALIZER_UNLOCKED;

struct AudioState {
    bool connected = false;
    bool streaming = false;
    bool receiving = false;
    bool stopping = false;
    uint32_t firstFrame = 0;
    uint32_t lastFrame = 0;
};
AudioState audio;

bool started = false;
bool pairing = false;
uint32_t pairingSince = 0;
dac_idle standbyTimer{};
bool pairSample = false;
bool pairStable = false;
uint32_t pairChanged = 0;

void setLowOutput(int pin) {
    digitalWrite(pin, LOW);
    pinMode(pin, OUTPUT);
}

void powerOffAudio() {
    setLowOutput(mutePin);
    setLowOutput(bitClockPin);
    setLowOutput(wordClockPin);
    setLowOutput(dataOutPin);
    setLowOutput(audioEnablePin);
}

void connectionChanged(esp_a2d_connection_state_t state, void *) {
    portENTER_CRITICAL(&audioLock);
    audio.connected = state == ESP_A2D_CONNECTION_STATE_CONNECTED;
    if (!audio.connected) {
        audio.streaming = false;
        audio.receiving = false;
        gpio_set_level(mutePin, 0);
    }
    portEXIT_CRITICAL(&audioLock);
}

void audioChanged(esp_a2d_audio_state_t state, void *) {
    portENTER_CRITICAL(&audioLock);
    audio.streaming = state == ESP_A2D_AUDIO_STATE_STARTED;
    audio.receiving = false;
    gpio_set_level(mutePin, 0);
    portEXIT_CRITICAL(&audioLock);
}

void receivedAudio() {
    portENTER_CRITICAL(&audioLock);
    if (audio.streaming && !audio.stopping) {
        const uint32_t now = millis();
        if (!audio.receiving || now - audio.lastFrame >= frameTimeoutMs) {
            audio.firstFrame = now;
        }
        audio.receiving = true;
        audio.lastFrame = now;
    }
    portEXIT_CRITICAL(&audioLock);
}

void muteForShutdown() {
    portENTER_CRITICAL(&audioLock);
    audio.stopping = true;
    gpio_set_level(mutePin, 0);
    portEXIT_CRITICAL(&audioLock);
    digitalWrite(DAC_STATUS_LED_GPIO, LOW);
}

void openPairingWindow(bool audible = true) {
    sink.set_discoverability(ESP_BT_GENERAL_DISCOVERABLE);
    pairingSince = millis();
    dac_idle_touch(&standbyTimer, pairingSince);
    pairing = true;
    Serial.println("Pairing available for 2 minutes: Portable DAC");
    if (audible) output.play(Cue::Pairing);
}

void startPlayer() {
    pinMode(pairPin, INPUT_PULLUP);
    pairSample = pairStable = digitalRead(pairPin) == LOW;
    pairChanged = millis();

    digitalWrite(audioEnablePin, HIGH);
    delay(20);  // Keep XSMT low during analog rail startup.
    i2s_pin_config_t pins{};
    pins.mck_io_num = I2S_PIN_NO_CHANGE;
    pins.bck_io_num = bitClockPin;
    pins.ws_io_num = wordClockPin;
    pins.data_out_num = dataOutPin;
    pins.data_in_num = I2S_PIN_NO_CHANGE;
    sink.set_pin_config(pins);
    sink.set_on_connection_state_changed(connectionChanged);
    sink.set_on_audio_state_changed(audioChanged);
    sink.set_on_data_received(receivedAudio);
    // Wi-Fi is never initialized. The only radio client is the Classic BT sink.
    sink.start("Portable DAC", false);
    if (esp_bt_controller_get_status() == ESP_BT_CONTROLLER_STATUS_ENABLED) {
        const esp_err_t sleepStatus = esp_bt_sleep_enable();
        if (sleepStatus != ESP_OK) {
            Serial.printf("Bluetooth modem sleep status: %s\n", esp_err_to_name(sleepStatus));
        }
    }
    sink.set_volume(25);  // Conservative startup level. Adjust on the source device.
    started = true;
    output.play(Cue::PowerOn);
    openPairingWindow(false);
}

void pollPairButton(bool connected, uint32_t now) {
    const bool down = digitalRead(pairPin) == LOW;
    if (down != pairSample) {
        pairSample = down;
        pairChanged = now;
    }
    if (down != pairStable && now - pairChanged >= buttonDebounceMs) {
        pairStable = down;
        if (down) {
            if (connected) sink.disconnect();
            openPairingWindow();
            return;
        }
    }
    if (pairing && now - pairingSince >= pairWindowMs) {
        sink.set_discoverability(ESP_BT_NON_DISCOVERABLE);
        pairing = false;
    }
}

bool updatePlayer() {
    portENTER_CRITICAL(&audioLock);
    const uint32_t now = millis();
    const bool playing = audio.connected && audio.streaming && audio.receiving &&
                         now - audio.lastFrame < frameTimeoutMs;
    const bool ready = playing && now - audio.firstFrame >= unmuteDelayMs &&
                       !audio.stopping;
    gpio_set_level(mutePin, ready);
    const bool connected = audio.connected;
    portEXIT_CRITICAL(&audioLock);

    static bool previousConnected = false;
    static bool previousPlaying = false;
    static uint32_t ledStateSince = 0;
    if (connected != previousConnected) {
        if (!playing) output.play(connected ? Cue::Connected : Cue::Disconnected);
        if (connected) {
            sink.set_discoverability(ESP_BT_NON_DISCOVERABLE);
            pairing = false;
        }
        ledStateSince = now;
        previousConnected = connected;
    }
    if (playing != previousPlaying) {
        ledStateSince = now;
        previousPlaying = playing;
    }
    const bool showStatus = connected || pairing;
    digitalWrite(DAC_STATUS_LED_GPIO,
                 dac_status_led_level(showStatus, connected, playing, now - ledStateSince));
    pollPairButton(connected, now);
    const bool buttonDown = digitalRead(powerPin) == LOW || digitalRead(pairPin) == LOW;
    return dac_idle_tick(&standbyTimer, millis(), connected, playing, pairing, buttonDown);
}

[[noreturn]] void enterStandby() {
    muteForShutdown();
    if (started) {
        // Preserve the end of a music stream rather than cutting across it with a cue.
        output.play(Cue::PowerOff);
        delay(30);  // Give the DAC time to ramp down before removing I²S clocks.
        sink.end(false);
    }
    powerOffAudio();
    ESP_ERROR_CHECK(esp_sleep_enable_ext0_wakeup(powerPin, 0));
    esp_deep_sleep_start();
    __builtin_unreachable();
}
}  // namespace

void setup() {
    powerOffAudio();
    setLowOutput(DAC_STATUS_LED_GPIO);
    Serial.begin(115200);
    const bool buttonWake = esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_EXT0;
    if (buttonWake) ESP_ERROR_CHECK(rtc_gpio_deinit(powerPin));
    pinMode(powerPin, INPUT);
    powerButton = dac_boot(buttonWake, digitalRead(powerPin) == LOW, millis());
    if (buttonWake) startPlayer();
}

void loop() {
    switch (dac_tick(&powerButton, digitalRead(powerPin) == LOW, millis())) {
        case DAC_MUTE: muteForShutdown(); break;
        case DAC_SLEEP: enterStandby();
        case DAC_NONE: break;
    }
    if (started && powerButton.phase == DAC_ACTIVE && updatePlayer()) {
        Serial.println("Idle timeout. Entering standby.");
        enterStandby();
    }
    delay(10);
}
