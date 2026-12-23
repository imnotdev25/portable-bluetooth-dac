#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
: "${PLATFORMIO_CORE_DIR:=$HOME/.platformio}"
nm_path="$PLATFORMIO_CORE_DIR/packages/toolchain-xtensa-esp32/bin/xtensa-esp32-elf-nm"
symbols="$("$nm_path" --defined-only .pio/build/rev033a/firmware.elf)"
# ESP32 Bluetooth uses shared RF power helpers. Block Wi-Fi driver and role startup.
if grep -E ' [[:alpha:]] esp_wifi_(init|start|set_mode|connect|scan_start|ap_start|sta_start)([._[:space:]]|$)' <<<"$symbols"; then
  echo "Unexpected Wi-Fi driver code in the Bluetooth-only firmware." >&2
  exit 1
fi
echo "PASS: no Wi-Fi initialization, startup, station/AP control or scan entry points."
