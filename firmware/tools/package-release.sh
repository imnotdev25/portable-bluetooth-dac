#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
build=.pio/build/rev033a
mkdir -p dist

# PlatformIO Arduino upload layout for the 4 MB ESP32-WROOM-32E.
: "${PLATFORMIO_CORE_DIR:=$HOME/.platformio}"
boot_app="$PLATFORMIO_CORE_DIR/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin"
python -m esptool --chip esp32 merge_bin   --flash_mode dio --flash_size 4MB --flash_freq 40m   -o dist/portable-dac-rev033a-esp32-full.bin   0x1000 "$build/bootloader.bin"   0x8000 "$build/partitions.bin"   0xe000 "$boot_app"   0x10000 "$build/firmware.bin"
cp "$build/firmware.bin" dist/portable-dac-rev033a-esp32-app.bin
(cd dist && shasum -a 256 *.bin > SHA256SUMS)
