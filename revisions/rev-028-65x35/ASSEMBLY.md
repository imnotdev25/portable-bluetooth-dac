# Rev 028 — 65 × 35 mm ESP power-button prototype · HOLD

**Engineering review only.** Review thermal pads, solder paste and I²S clock routing before fabrication. Confirm the WROOM antenna, PJ-205 nose and USB plug clear the enclosure. The 65 × 35 mm dimension covers the laminate only. H3, SW3, SW4, J4, SW1 and J3 moved. Use the updated placement for C5–C8 on the back. Battery mounts separately.

**Current-limited source/sink battery simulator only. Do not connect a real LiPo.** Use the Rev 028 PCB, drills, paste, placement and BOM together. The [Rev 025 hardware-latch board](../rev-025-cost-down/) is a different design.

| POWER action | Expected behavior with Rev 028 firmware |
|---|---|
| Tap in standby | SW1 grounds RTC-capable GPIO34 (module pad 6); EXT0 wakes the ESP32. A short press while already awake does nothing. |
| Hold while awake | After 2 seconds of continuously sampled low, mute both audio ICs on GPIO33. Sleep only after 40 ms of stable release so the held level cannot wake the ESP immediately. A held wake press does not double as an off press. |
| Cold boot, reset, or recovery from charge-only USB or low voltage | Non-EXT0 boots stay muted. Wait for a released button, then enter standby. USB inhibit and undervoltage cutoff act on regulator enable independently of software. |

**Standby is not a battery disconnect.** The regulator and audio supply remain powered; measure total standby draw at BT1, not just ESP32 sleep current. Firmware failure can disable button shutdown. BOOT, RESET and PAIR remain separate. R50 = 100 kΩ pulls GPIO34 up externally; GPIO34 has no internal pull-up. R13 holds DAC XSMT and amplifier MUTE low during reset/sleep. U9, Q3 and C43–C45 are absent; do not fit a latch on this board.

**Firmware:** `pio run -d firmware/power-demo` from this directory builds the ESP32 power bring-up demo. Program by 3.3 V UART, not the charge-only USB port. The demo keeps audio muted and lights D3 after a button wake; it does not play Bluetooth audio. For player integration, keep GPIO33 low until I²S clocks and audio are ready; handle `DAC_MUTE` before stopping the stream and `DAC_SLEEP` only after release. The controller must be serviced approximately every 10 ms without blocking. Periodic wakes are not configured.

**Before powering:** confirm exact D9 lot pinout (inline 1=A/GND, 2=K/UV_REF, 3=NC); J4 top-entry **2.54 mm**; bare WROOM-32E and USB-C pin/shell fit; polarity of D4/D6 and correct donor charger/protection packages. Bare PCM5102APWR only. Retain 27 **kΩ** at R20/R21, 27 **Ω** at R14–R16. Keep charge-pump and bypass caps local. Check antenna and jack overhangs, three mounting holes, screw clearance and both switch heights. See the [Rev 026 purchasing reference for the unchanged electrical BOM](../rev-026-esp-power/rev-026-buying-list.xlsx) for unresolved purchasing lines. BT1 is solder pads, not a part to buy. CELL_NEG must not be tied to system GND. No reversed-cell protection.

**Bench sequence:** verify unpowered isolation and shorts; limit current before powering. Check 3.3 V, default mute, standby draw, cold boot with POWER released/held, tap wake, ignored active taps, 2-second shutoff, held-release behavior, USB insertion/removal and slow UV trip/recovery under load. Verify regulated rail really collapses on inhibits without UART back-power. Measure both possible button states and recovery paths. Check R48 fitted (0 Ω), R42 10 kΩ ±1%, independent CC resistors, charger CC/CV, termination, recharge and temperatures. TEMP is grounded; no cell charge limits or thermal qualification are established. Test stereo gain, DC offset and mute transients with dummy loads and working audio firmware before connecting headphones. Digital/CAM sign-off is not powered, mechanical or battery qualification.
