# Rev 033A ESP32 player firmware

This PlatformIO Arduino project targets the **4 MB ESP32-WROOM-32E-N4** on the Rev 033A board. It receives Classic Bluetooth A2DP audio using the pinned ESP32-A2DP library and sends stereo I²S to the PCM5102A. The default Bluetooth name is **Portable DAC**.

| Signal | ESP32 GPIO | Use |
|---|---:|---|
| I²S BCK, LRCK, data | 25, 26, 27 | Audio to the PCM5102A |
| AUDIO_EN | 23 | Enable the switched audio rail |
| DAC_XSMT | 33 | Active-low mute for DAC and amp |
| POWER | 34 | Active-low button and EXT0 wake, with PCB pull-up |
| PAIR | 32 | Active-low pairing button |
| Status LED | 21 | Pairing, connected and streaming state |
| UART TX, RX | 1, 3 | Serial flashing through the PCB header |
| BOOT | 0 | Manual ROM bootloader entry with RESET |

## Pair a phone, tablet, or computer

1. Tap **POWER**. Wait for the rising power-on tone. The DAC advertises as **Portable DAC** over Bluetooth Classic for two minutes.
2. Open your device's Bluetooth settings and select **Portable DAC**. The firmware exposes the standard A2DP sink service for stereo audio. Select the DAC as your media output if the device keeps routing audio to its speakers.
3. Start playback at a low volume. The firmware starts muted and waits for actual audio frames before unmuting the DAC and amplifier.
4. For a different device, press **PAIR**. The DAC disconnects the current source and opens discovery again. If an old pairing fails, use **Forget This Device** on the source and pair again. Previously paired devices can select the DAC from their saved Bluetooth list after it wakes.

| Cue | Meaning |
|---|---|
| Rising two tones | Power-on |
| Two equal tones | Pairing requested while the audio bus is idle |
| Rising connection tone | Connected |
| Falling tone | Disconnected |
| Low falling two tones | Shutting down from idle |

Cues use short synthesized tones through the headphone output. Cues yield to an active stream. Rev 033A has a hardware undervoltage cutoff, with no battery ADC or early low-battery signal routed to the ESP32. Battery percentage and a low-battery sound require a sense input on a later hardware revision.

## Power behavior

- Cold power-up or recovery enters standby. Tap POWER to wake. Hold POWER for two seconds to mute and release to stop audio and enter deep sleep.
- Wi-Fi stays uninitialized and the controller runs in Classic-only mode. Firmware requests Bluetooth modem sleep, closes discovery when a device connects or the pairing window ends, and enters deep sleep after **two minutes without a connection** or **five minutes connected without audio**. A pairing window is allowed to finish before standby, and active playback keeps the DAC awake. Deep sleep switches the audio rail off. The firmware build fails if Wi-Fi startup, station or AP control, or scan code is linked.
- The PCB inhibits playback while USB charging input is present. For initial checks use the documented simulator setup. The UART header and BOOT/RESET are under the lid.

## Build or flash

Install the pinned tools in an environment and build from the repository root.

```sh
python -m pip install -r firmware/requirements-build.txt
pio run --project-dir firmware -e rev033a
bash firmware/tools/check-radio.sh
bash firmware/tools/package-release.sh
```

Use a **3.3 V UART adapter**. Cross adapter TX and RX with the board's RX and TX and connect ground. Power the board from its approved bring-up supply. Hold BOOT, pulse RESET, then release BOOT. For a development upload use `pio run --project-dir firmware -e rev033a -t upload`.

The [GitHub Releases](https://github.com/imnotdev25/portable-bluetooth-dac/releases) page carries the merged flash image, the application image and SHA-256 checksums. Prefer the full image for an initial flash because it includes the bootloader and matching partition table. It overwrites the initial flash region including pairing/settings data. The standalone application image goes at `0x10000` only with the matching bootloader and partition layout.

```sh
python -m esptool --chip esp32 --port /dev/ttyUSB0 write_flash 0x0 portable-dac-rev033a-esp32-full.bin
```

Use the serial device appropriate to your machine. After flashing, reset, then tap POWER to wake the player. GitHub Actions builds on firmware changes, uploads binaries to the run, and publishes the same files to a prerelease for tags named `firmware-v*`.

**Prototype status.** The build and automated logic checks cover the software and pin map. Test Bluetooth pairing, speaker-channel order, mute timing, standby drain and low-battery performance on a physical Rev 033A board before relying on the binary.
