#pragma once

#include <Arduino.h>
#include <BluetoothA2DPOutput.h>
#include <cmath>
#include <driver/gpio.h>
#include <freertos/semphr.h>

enum class Cue { PowerOn, Pairing, Connected, Disconnected, PowerOff };

class CueOutput final : public BluetoothA2DPOutputLegacy {
public:
    explicit CueOutput(gpio_num_t mutePin) : mutePin_(mutePin) {}

    bool begin() override {
        lock_ = xSemaphoreCreateMutexStatic(&lockStorage_);
        Guard guard(lock_);
        ready_ = BluetoothA2DPOutputLegacy::begin();
        running_ = ready_;
        return ready_;
    }

    void end() override {
        Guard guard(lock_);
        if (ready_) BluetoothA2DPOutputLegacy::end();
        ready_ = running_ = activeStream_ = false;
    }

    void set_sample_rate(int rate) override {
        Guard guard(lock_);
        if (ready_) BluetoothA2DPOutputLegacy::set_sample_rate(rate);
    }

    void set_output_active(bool active) override {
        Guard guard(lock_);
        if (!ready_) return;
        activeStream_ = active;
        if (active) {
            startClocks();
        } else {
            stopClocks();
        }
    }

    size_t write(const uint8_t *data, size_t size) override {
        Guard guard(lock_, pdMS_TO_TICKS(12));
        if (!guard || !ready_ || !startClocks()) return 0;
        activeStream_ = true;
        return BluetoothA2DPOutputLegacy::write(data, size);
    }

    // Cues are generated locally at low amplitude and only take over idle I²S.
    // Queue access and transport changes cannot race the tone writer.
    bool play(Cue cue, bool interruptPlayback = false) {
        Guard guard(lock_, pdMS_TO_TICKS(30));
        if (!guard || !ready_ || (activeStream_ && !interruptPlayback) || !startClocks()) {
            return false;
        }

        gpio_set_level(mutePin_, 0);
        i2s_zero_dma_buffer(i2s_port);
        bool ok = note(0, 75);
        if (ok) {
            gpio_set_level(mutePin_, 1);
            ok = melody(cue) && note(0, 100);
        }
        gpio_set_level(mutePin_, 0);
        activeStream_ = false;
        stopClocks();
        return ok;
    }

private:
    class Guard {
    public:
        explicit Guard(SemaphoreHandle_t lock, TickType_t timeout = portMAX_DELAY)
            : lock_(lock), held_(lock && xSemaphoreTake(lock, timeout) == pdTRUE) {}
        ~Guard() { if (held_) xSemaphoreGive(lock_); }
        explicit operator bool() const { return held_; }
    private:
        SemaphoreHandle_t lock_;
        bool held_;
    };

    bool startClocks() {
        if (!running_) running_ = i2s_start(i2s_port) == ESP_OK;
        return running_;
    }

    void stopClocks() {
        if (!running_) return;
        i2s_stop(i2s_port);
        i2s_zero_dma_buffer(i2s_port);
        running_ = false;
    }

    bool note(unsigned hz, unsigned durationMs) {
        constexpr unsigned blockFrames = 120;
        int16_t stereo[blockFrames * 2];
        const unsigned rate = i2s_config.sample_rate;
        const unsigned frames = rate * durationMs / 1000;
        const unsigned ramp = rate / 250;  // 4 ms attack/release.
        const float step = 6.2831853f * hz / rate;
        for (unsigned offset = 0; offset < frames; offset += blockFrames) {
            const unsigned size = min(blockFrames, frames - offset);
            for (unsigned i = 0; i < size; ++i) {
                const unsigned frame = offset + i;
                const unsigned distance = min(frame, frames - frame - 1);
                const float gain = min(1.0f, float(distance) / ramp);
                const int16_t pcm = hz ? int16_t(1200 * gain * sinf(step * frame)) : 0;
                stereo[i * 2] = stereo[i * 2 + 1] = pcm;
            }
            const size_t bytes = size * sizeof(int16_t) * 2;
            size_t written = 0;
            if (i2s_write(i2s_port, stereo, bytes, &written, pdMS_TO_TICKS(40)) != ESP_OK ||
                written != bytes) return false;
        }
        return true;
    }

    bool melody(Cue cue) {
        switch (cue) {
            case Cue::PowerOn: return note(440, 72) && note(660, 105);
            case Cue::Pairing: return note(660, 65) && note(0, 45) && note(660, 65);
            case Cue::Connected: return note(520, 65) && note(780, 95);
            case Cue::Disconnected: return note(780, 60) && note(460, 95);
            case Cue::PowerOff: return note(660, 65) && note(330, 100);
        }
        return false;
    }

    gpio_num_t mutePin_;
    StaticSemaphore_t lockStorage_{};
    SemaphoreHandle_t lock_ = nullptr;
    bool ready_ = false;
    bool running_ = false;
    bool activeStream_ = false;
};
