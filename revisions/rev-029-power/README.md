# Rev 029 · Portable Bluetooth DAC power revision

**Engineering prototype on hold. Keep R48 unpopulated. Use a current-limited source/sink simulator only.** No cell or donor was identified by a traceable part number. No hardware measurements, battery certification, supplier DFM approval or fabrication release are included.

[KiCad project](portable-dac-a3.kicad_pro) · [Schematic PDF](verification/schematic.pdf) · [BOM](bom.csv) · [Placement](verification/placement.csv) · [Test results](verification/checks.txt) · [Copper measurements](verification/copper.txt)

## Operating states

| Condition | Expected hardware and firmware response |
|---|---|
| Reset or standby | R57 pulls GPIO23 / AUDIO_EN low. U10 disconnects the DAC and headphone amplifier. R13 holds mute low. The WROOM, supervisor, converter and battery monitor remain connected. |
| POWER wake | SW1 pulls GPIO34 low. The demo enables GPIO23 only on EXT0 wake and keeps GPIO33 muted. BOOT, RESET, PAIR and 3.3 V UART are unchanged. |
| Long press | Firmware mutes after two seconds, waits for stable release, drives GPIO25/26/27 low and removes audio power before sleep. |
| USB present | Q2 pulls converter enable down. USB remains charge-only. R47 pulls CE low with R48 omitted, so this build intentionally does not charge. |
| Undervoltage | U7 acts on SYS downstream of D6. Check trip, restart and load rebound independently of the separate U2/Q1 cell fault circuit. |

### Standby

U10 is a [TPS22919DCKR](https://www.ti.com/lit/ds/symlink/tps22919.pdf) with QOD tied to its output, C46 on its input and R57 as the enable pull-down. [ESP32-WROOM-32E](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf) pad 37 is GPIO23. The previous muted [amplifier](https://www.ti.com/lit/ds/symlink/tpa6138a2.pdf) alone drew 14 mA typical per its datasheet. R39 now grounds PS/SYNC for light-load operation. Residual monitor current remains. At SYS = 3.6 V and 1.235 V reference, R52 alone draws about 46 µA. Measure total standby at BT1 with the UART disconnected. Check AUDIO_3V3 decay, wake inrush and leakage through I²S or control signals. Check power-save ripple during playback.

The [updated demo](firmware/power-demo/src/main.cpp) builds with PlatformIO and exercises the power rail. It does not stream audio. In player firmware, stabilize the rail and clocks before unmuting. Follow the [PCM5102A mute timing](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf), stop and detach I²S, then drive its pins low before switching the rail off. Repeat on reset and brownout.

### Regulator margin

U3 changes to [TPS63001DRCR](https://www.ti.com/lit/ds/symlink/tps63001.pdf), fixed 3.3 V, DRC0010J 3 × 3 mm, with a new local footprint, 1.65 × 2.4 mm exposed pad, direct FB to output, 1.5 µH L1, C30 10 µF and C32/C33 20 µF nominal combined. Do not substitute TPS63031 on this footprint. TI lists up to 800 mA boost output above 2.4 V. This gives 300 mA nominal headroom against the 500 mA total target. It is conditional on input voltage, component limits, temperature and layout. Verify L1 saturation and losses, effective capacitance after bias and pad heat spreading. U3 has no via drilled through its exposed pad.

[Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html) recommends at least 500 mA supply capability for ESP32. Use 650 mA as an additional stress case, allowing 150 mA for audio, LEDs and controls on top of that allocation. This is a test envelope, not a measured maximum. At SYS 3.15 V and assumed 85% efficiency the 500/650 mA cases need 616/801 mA before quiescent loads. Measure voltage at U4 during TX, audio startup and simultaneous loaded playback from full charge through cutoff. Include D6, protection FETs, cell ESR and wiring. Verify U8 reset margin, thermal rise and regulator recovery. A 1 A charge claim does not specify discharge capability.

### Cell temperature and current

The stated 1 A rating would be 2C on 500 mAh. Establish whether it describes the donor or the cell. The [reference TP4056](https://www.digikey.co.uk/htmldatasheets/production/2049110/0/0/1/TP4056.pdf) lists 130 mA with R42 = 10 kΩ, about 0.26C. This is a provisional programmed value only. Verify 4056H identity, TEMP and CE behavior, PROG scaling, end voltage, termination, recharge and thermal limits. Identify the DW01 variant and dual FET pinout and verify charge/discharge fault limits separately. No direct connection from CELL_NEG to GND is permitted.

RT1 is a remote insulated 10 kΩ NTC, B3950, nominal 1% resistance and beta tolerances. Attach it in thermal contact with the pouch using a cell-approved method. Use its two dedicated T pads, never a return shared with the battery negative. R59 feeds TEMP from VBUS through 6.49 kΩ. R60 adds 330 Ω in series with the NTC to GND. The nominal 45–80% comparator window corresponds to 5.2–41.6 °C. A disconnected sensor gives 100%, a short across its leads gives 4.84%. Both should inhibit a conforming charger. A direct TEMP-to-ground short can defeat sensing. Passive-only corners in the report exclude IC error, thermal lag and sensor coupling. This window is not the cell specification.

**Before considering R48** obtain the exact cell chemistry, maximum charge voltage, charge/discharge currents and temperature range. Verify CE low actually disables the donor. Use a simulator and controlled sensor substitution to verify open, short, hot, cold and in-range operation, USB insertion, cutoff and fault recovery. At an assumed 5 V charger input, 3 V cell and 130 mA the linear stage dissipates roughly 0.26 W before allowances. Check junction and enclosure temperatures.

### Reversed leads

Q4 and Q5 use [AO3401A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) P-channel MOSFETs following [Analog Devices AN-171, Figure 7](https://www.analog.com/en/resources/app-notes/an-171.html). Q4 drain faces raw BT1 positive and source faces CELL_POS. R58 pulls the gate toward CELL_NEG. Q5 senses raw polarity and clamps Q4 gate to source on reversal. R61 biases the sense gate with no battery and permits a small leakage path, about 8.4 µA at 8.4 V differential. Check possible charger-first latch-off with a depleted battery, hot-plug transients, gate stress and reverse leakage using limited simulated sources with USB both absent and present. Do not reverse a real cell. Key and polarity-check the harness.

## Layout and release

65 × 35 mm laminate, two copper layers, three mounting holes, bare WROOM with nominal 4.5 mm antenna overhang, remote cell. The I²S bit-clock after R14 is 8.73 mm versus 99.76 mm on Rev 028. C13 was moved beside the DAC charge-pump pins. KiCad reports 78 routed vias at 0.55/0.30 mm. No routed via drill intersected an SMD pad in the shape check. Review the 0.125 mm annulus, integral thermal holes, paste and plane interruptions with the supplier. Verify J3, J4, J6, D9, switch and donor fit. [Front](verification/top.png) and [back](verification/bottom.png) omit some 3D bodies.

102 BOM entries comprise 100 board placements, one remote thermistor and R48 DNP. BT1 is bare pads. Do not reuse any earlier placement, stencil, price list or Gerbers. The native PCB is authoritative. Run `bash tools/test.sh` with KiCad 10, its Python interpreter, Python 3 and a C compiler. The schematic generator uses adjacent Rev 028 as input. The schematic and local libraries are included for standalone editing.
