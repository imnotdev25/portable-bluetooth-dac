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

## Behavior

- Cold boot or recovery enters standby after POWER is released. Tap POWER to wake and open a two-minute discovery window. Tap PAIR to reopen the window. If a source is connected, PAIR disconnects it first.
- The audio rail starts muted. Firmware waits for incoming frames before unmuting and mutes again on pause, disconnect or frame timeout.
- Hold POWER for two seconds to mute. Release it to stop I²S, switch off the audio rail and enter deep sleep.
- The PCB inhibits playback while USB charging input is present. For flashing and initial playback checks, use the board's documented simulator setup. The UART header and BOOT/RESET are under the enclosure lid.

- Wi-Fi stays uninitialized and the Bluetooth controller runs in Classic-only mode. Firmware requests Bluetooth modem sleep, stops advertising when the pairing window closes, and enters deep sleep after five minutes without incoming audio or button activity. Deep sleep shuts off the switched audio rail. Measure current draw on hardware to quantify savings.

## Build or flash

Install the pinned tools in an environment and build from the repository root.

```sh
python -m pip install -r firmware/requirements-build.txt
pio run --project-dir firmware -e rev033a
bash firmware/tools/package-release.sh
```

Use a **3.3 V UART adapter**. Cross adapter TX and RX with the board's RX and TX and connect ground. Power the board from its approved bring-up supply. Hold BOOT, pulse RESET, then release BOOT. For a development upload use `pio run --project-dir firmware -e rev033a -t upload`.

The [GitHub Releases](https://github.com/imnotdev25/portable-bluetooth-dac/releases) page carries the merged flash image, the application image and SHA-256 checksums. Prefer the full image for an initial flash because it includes the bootloader and matching partition table. It overwrites the initial flash region including pairing/settings data. The standalone application image goes at `0x10000` only with the matching bootloader and partition layout.

```sh
python -m esptool --chip esp32 --port /dev/ttyUSB0 write_flash 0x0 portable-dac-rev033a-esp32-full.bin
```

Use the serial device appropriate to your machine. After flashing, reset, then tap POWER to wake the player. GitHub Actions builds on firmware changes, uploads binaries to the run, and publishes the same files to a prerelease for tags named `firmware-v*`.

**Prototype status.** The build and automated logic checks cover the software and pin map. Test Bluetooth pairing, speaker-channel order, mute timing, standby drain and low-battery performance on a physical Rev 033A board before relying on the binary.
