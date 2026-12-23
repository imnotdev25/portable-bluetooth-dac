# Portable Bluetooth DAC · Rev 032

**Fabrication hold. Use a current-limited battery simulator only. The assembly now enables charging when USB is present.** Both boards are 65 × 35 mm, two copper layers with components on both sides. Each has its own routed PCB, schematic, BOM and Gerbers. Keep the files for each option together.

| | 032A · lower recorded cost | 032B · requested TPS63000 |
|---|---|---|
| U3 | [TPS631000DRLR](https://www.ti.com/lit/ds/symlink/tps631000.pdf), SOT-583, 8 pins | [TPS63000DRCR](https://www.ti.com/lit/ds/symlink/tps63000.pdf), DRC VSON, 10 pins plus ground pad |
| Robu record, GST included | [R216325](https://robu.in/product/tps631000drlr-texas-instruments-2a-1-2v5-3v-1-6v5-5v-sot-583-dc-dc-converters-rohs/) ₹58 | [R216289](https://robu.in/product/tps63000drcr-texas-instruments-boost-type-adjustable-1-2v5-5v-1-8v5-5v-1200ma-son-10-ep3-1x3-1-dc-dc-converters-rohs/) ₹143 |
| Incomplete one-board estimate | [₹299.15](A-TPS631000/costs.md) · [cost lines](A-TPS631000/costs.csv) | [₹373.15](B-TPS63000/costs.md) · [cost lines](B-TPS63000/costs.csv) |
| L1 | SWPA6045S1R0NT, 1 µH | [SWPA6045S2R2NT](https://robu.in/wp-content/uploads/2021/12/20131105104051839.pdf), 2.2 µH |
| Feedback | Pin 8, no C48 | Pin 10, C48 across R65 |
| Source | [Project](A-TPS631000/portable-dac-a3.kicad_pro) · [PCB](A-TPS631000/portable-dac-a3.kicad_pcb) · [BOM](A-TPS631000/bom.csv) | [Project](B-TPS63000/portable-dac-a3.kicad_pro) · [PCB](B-TPS63000/portable-dac-a3.kicad_pcb) · [BOM](B-TPS63000/bom.csv) |
| PDF and plots | [Schematic](A-TPS631000/verification/schematic.pdf) · [Gerber ZIP](Rev-032A-TPS631000-Gerbers-REVIEW.zip) | [Schematic](B-TPS63000/verification/schematic.pdf) · [Gerber ZIP](Rev-032B-TPS63000-Gerbers-REVIEW.zip) |
| Copper from Gerbers, viewed from above | [Front](A-TPS631000/verification/front-copper.svg) · [Back](A-TPS631000/verification/back-copper.svg) | [Front](B-TPS63000/verification/front-copper.svg) · [Back](B-TPS63000/verification/back-copper.svg) |
| Verification | [Checks](A-TPS631000/verification/tests.txt) · [Net changes](A-TPS631000/verification/net-changes.csv) · [CAM](A-TPS631000/verification/gerbers.txt) | [Checks](B-TPS63000/verification/tests.txt) · [Net changes](B-TPS63000/verification/net-changes.csv) · [CAM](B-TPS63000/verification/gerbers.txt) |

**Select A for cost.** U3 saves ₹85 in the saved Robu listings. Both were recorded in stock on 22 December 2026. Live stock and checkout prices could not be reconfirmed. Other prices are inherited from Rev 030. The subtotal difference is ₹74 because A includes an ₹11 inductor while B has no quote for L1 or C48. Common gaps include R42, U5, D3, D6, out-of-stock D5/D7/D8, resistor packs, conditional reuse and shipping. No parts have been ordered.

## Assembly changes from Rev 031

| Reference | Previous build | Rev 032 default | Purpose |
|---|---|---|---|
| R48 | Unpopulated | 0 Ω fitted, 0603 bottom | Connect protected VBUS to U1 pin 8 to enable charging |
| R42 | 10 kΩ | 5.00 kΩ 1% fitted, 0603 top | Program charge current on U1 pin 2 |
| R47 | 10 kΩ | 10 kΩ retained | Pull CE down if R48 is omitted |

**Nominal target of 250 mA for the 500 mAh cell (0.5C).** The [Top Power TP4056 application table on page 9](https://www.toppwr.com/uploadfile/file/20230304/640301eae1260.pdf#page=9) lists 5 kΩ for 250 mA. Its formula gives 240 mA. Confirm the actual charge current on the installed charger before connecting a cell. Do not transfer the original high-current PROG resistor or leave it in parallel with R42. R42 has no confirmed Robu quote. The ₹0.22 jumper is counted once.

The assembly change is in the schematic, footprint values, BOM and placement file. There are zero pin-to-net changes. Each of the nine plotted files has the same geometry as its Rev 031 counterpart. A bare-board ZIP alone cannot specify resistor values. [Charging review and verification limits](.pcba-workflow/circuit-review.md).

## Retained design

- Both boards retain the bare ESP32-WROOM-32E-N4, PCM5102APWR, TPA6138A2PWR, PJ-205 2.5 mm socket, UART0, BOOT and RESET. The off-board cell uses BT1 solder pads. SW1 on GPIO34 wakes firmware from standby. GPIO23 switches the audio rail via Q7/Q6. Standby still draws current. The firmware demo covers control functions only.
- U3 uses a 560 kΩ R65 from V3V3 to REG_FB and a 100 kΩ R66 from REG_FB to ground. Nominal output is 0.500 × (1 + 560/100) = 3.300 V. With 1% resistors alone the range is 3.245–3.357 V. Verify R66 tolerance before sourcing. C30 is 10 µF and C32/C33 are 22 µF each. Confirm effective capacitance at bias. R39 selects power save.
- On B, the fixed TPS63001 direct feedback tie would give the wrong output. U3 pin 1 is V3V3, pins 2 and 4 go to L1, pins 3, 9 and the exposed pad go to GND, pins 5 and 8 go to SYS, pin 6 is REG_EN and pin 7 is MODE. Pin 10 senses the divider. C48 is 3.9 pF C0G per TI equation 2, 2.2 µs / 560 kΩ. Recheck parasitics, VINA bypass, inductor saturation and switching loop returns. The feedback accuracy specified with PS/SYNC high needs separate verification in power save. The advertised 1.2 A belongs to buck operation. TI gives up to 800 mA at 3.3 V in boost above 2.4 V input.
- U7 now follows [ST LMV331ILT Fig. 1](https://www.st.com/resource/en/datasheet/lmv331.pdf). Pin 1 is UV_SENSE (+), 2 GND, 3 UV_REF (−), 4 UV_OK and 5 SYS. Rev 030 used the previous comparator pin numbering. R67 pulls up the open-drain output. Check cutoff and restart with real source resistance, including operation near the comparator's 2.7 V supply minimum.
- RT1, R59 and R60 are absent. U1 TEMP is grounded. The [reference TP4056](https://datasheet.lcsc.com/datasheet/pdf/d328ee101cbb1f3719611cd61db479c2.pdf?productCode=C16581) disables cell-temperature sensing in this configuration. Chip thermal regulation does not measure cell temperature. U2/Q1 provide a separate fault path. Q2 inhibits playback on USB insertion. There is no simultaneous playback and charging path.

## Checks and release blockers

KiCad 10.0.9 ERC and both saved and refilled DRC runs reported zero violations, opens and parity differences under the inherited project rules. Each layout passed 44 direct copper continuity checks. A has 90 vias and 107 placement rows. B has 84 vias and 108 placement rows. Via diameter/drill is 0.55/0.30 mm. No via drill intersects an SMD pad in the geometry scan. See each verification folder for project-rule exclusions, netlists, placement, drill reports and renders. R48 is included in both placement files. The native schematic and board are the editable sources. Run bash tools/test.sh within an option using KiCad 10 and its Python, then python3 review.py from this directory with Rev 031 available for the comparison. Regenerate plots and hashes after edits.

Both bare-board review ZIPs contain front and back copper, mask and legend, the profile, PTH and NPTH drills. They omit stencil and assembly data. Gerbonara read back each file. The profile is 65 × 35 mm on the centreline. KiCad job metadata includes the 0.10 mm plot stroke and is outside the ZIP. The reader warned about G90 placement after the Excellon header. Counts matched the KiCad reports, including four plated slots. Confirm slot interpretation with the fabricator. The project assumes 1.6 mm thickness. Finish, stackup and assembly process are open.

1. Validate 3.3 V at the module during startup, radio bursts and both audio channels at low battery. The 500 mA rail is a target. At 85% assumed efficiency, 1.65 W requires about 647 mA at 3.0 V SYS or 776 mA at 2.5 V SYS after protection and D6. These are stress calculations. Cutoff may stop operation earlier. Check voltage drop on the 0.20 mm rail sections, ground return paths, ripple, thermal rise and audio noise.
2. Verify the actual 4056H, possible DW01S and 8205A markings, packages, pinouts and trip behavior. Before connecting any cell, verify the charge current, final voltage, termination, restart and heat rise on a suitable sinking battery simulator. Check the reverse connection and USB fault cases. Confirm a 4.2 V single-cell chemistry, permissible charging conditions and an appropriate means of enforcing the temperature limits. A generic 1 A claim alone cannot establish them.
3. Match the actual USB-C receptacle to the USB4125 pattern, anchors, VBUS, return and independent 5.1 kΩ CC1/CC2 paths in both orientations. Confirm PJ-205 TRS sleeve and switches, UART pitch, WROOM antenna and enclosure clearances, and the charging and protection footprints. Some custom packages lack 3D models. Check actual dimensions against drawings. Resolve all missing quotes, out-of-stock lines and fit checks before purchase or fabrication.
