# Portable Bluetooth DAC · Native KiCad schematic · A3

Open [portable-dac-a3.kicad_pro](portable-dac-a3.kicad_pro) in KiCad and launch the [schematic](portable-dac-a3.kicad_sch). This engineering schematic captures a harness connection to the intact BCL-QC0875 charger and protection module, TPS63031 regulator, undervoltage cutoff, rail supervisor, bare ESP32-WROOM-32E-N4, PCM5102A, headphone amplifier and manual UART programming. The bare WROOM is the active build. The daughterboard stays off the carrier and uses its own USB-C receptacle.

The [schematic generator](generate_schematic.py) is the editable source for this capture. Run `python3 generate_schematic.py` from this directory after editing it. The project-local symbol library and [DSK0010A land pattern](PortableDAC.pretty/Texas_DSK0010A.kicad_mod) are linked through the library tables. Select and verify any remaining device footprints during schematic finalization. J5 is the two-pin protected-output harness. J3 uses the routed JBL PJ-205 five-pad land pattern for a 2.5 mm TRS plug.

## U4 mechanical envelope

The bare ESP32-WROOM-32E-N4 module measures **18 × 25.5 × 3.1 mm**, with **±0.15 mm on each dimension**. See the [PCB outline and clearance assumptions](../pcb-outline.md#placement-budget) and [Espressif datasheet v1.6, Figure 8](https://cdn.sparkfun.com/assets/6/b/d/9/0/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en_v1-6.pdf#page=25).

## Current verification

- KiCad 10.0.9 native [ERC](portable-dac-a3.erc.rpt) passed with zero errors and zero warnings after the daughterboard change.
- Checked U3 land pattern dimensions against the DSK0010A example and checked that its 11 pad identifiers match the schematic. This does not qualify stencil, reflow or assembled thermals.
- The [rail analysis](../.pcba-workflow/tps63031-rail.md) documents the provisional 500 mA total design target, which reaches the published boost-mode figure. Bench validation at the actual system peak and low battery is required before proceeding with the requested regulator.

## A3 PCB placement

The [editable KiCad board](portable-dac-a3.kicad_pcb) retains the provisional 60.6 × 40 mm outline with two copper layers. Of 55 placed footprints, 43 are on the front and 12 are on the back. The ESP32, converter, DAC, amplifier and their local bypass parts stay on the front. The intact protection and charger daughterboard is mounted off the carrier and connected by a two-wire J5 harness. D6 provides series reverse-polarity blocking on its positive lead. This update routes J5 polarity protection through to the regulator input capacitor and routes the input and return through separate traces on B.Cu. Allow enclosure access to the daughterboard's own USB-C socket. Use SW1 off while charging.

The [placement DRC](portable-dac-a3.placement-drc.rpt) reports no shorts, copper-clearance or courtyard violations. It has 119 open connections and 50 drill and silkscreen findings. A continuous ground return, final routing and enclosure clearance for back-side components still need review. Routing and fabrication remain blocked.

The JBL PJ-205 footprint carries routed left, right and sleeve ground. Match the purchased socket to JBL's drawing and verify channel order before release.

## Remaining blockers

| Item | Evidence needed to advance |
|---|---|
| U3 low-battery operation | Measured load profile, rail droop, EN and RUN_EN behavior, worst source impedance and thermal margin. Demonstrate usable margin at the measured worst-case load within the supported battery range, or revise the power design. |
| charger USB-C and output | Confirm the actual board's battery and protected-output terminals and tested orientation behavior. Check the daughterboard and cable fit in the enclosure. |
| PJ-205 J3 | Confirm the purchased socket matches the JBL five-pad drawing; check 2.5 mm TRS plug channel order and trial fit. |
| ESP32 build | The current schematic uses the bare WROOM. To build around the owned breakout, identify it, measure board and headers, check supply path and UART contention, then rework its host connections and RF keepout. |
| Battery and charger | Exact 500 mAh 1S pack ratings, allowable charging temperature and current, connector polarity, actual protection cutoff behavior, and enclosure fit. |
| CAD and fabrication | Final stackup, mechanical drawing and other qualified footprints. Place and route, run DRC, reconcile netlist/board, then generate and independently inspect fresh Gerber, drill and assembly outputs. |

The historical A2 mechanical Gerbers are useful for fit checks only. The A3 board is partially routed. Its placement DRC has open items, and fabrication export remains blocked.
