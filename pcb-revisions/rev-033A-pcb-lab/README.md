# Portable Bluetooth DAC · Rev 033A

**PCB LAB geometry checks passed. Fabrication release pending.** This is the TPS631000DRLR variant. Both copper layers are routed. Components occupy both faces. The bare ESP32-WROOM-32E-N4 antenna overhangs the lower edge. The off-board 500 mAh cell and the enclosure are outside the 65 × 35 mm outline. Use only a current-limited battery simulator that can sink charging current during bring-up.

[KiCad project](portable-dac-a3.kicad_pro) · [PCB](portable-dac-a3.kicad_pcb) · [Schematic](verification/schematic.pdf) · [BOM](bom.csv) · [Placement](verification/placement.csv) · [Gerber and drill ZIP](Rev-033A-PCB-LAB-Gerbers-REVIEW.zip)

[Top copper](verification/front-traces.png) · [Bottom copper viewed through the board](verification/back-traces.png) · [Top render](verification/top.png) · [Bottom render](verification/bottom.png) · [Actual-size top fit sheet](verification/top-fit-1to1.pdf)

## Changes from 032A

| Feature | Rev 033A | [PCB LAB minimum](https://pcblab.in/maker/design-rules) |
|---|---|---|
| Trace and different-net gap | 0.20 mm tracks and default spacing, 0.15 mm spacing for vias | 0.15 mm each |
| 90 through vias, 6 U1 thermal holes and 12 U4 thermal holes | 0.35 mm drill, 0.65 mm land, 0.15 mm nominal ring | 0.35 mm drill, 0.15 mm ring |
| J6 plated shell slots | Four at 0.80 × 1.40 mm, 1.16 × 1.76 mm lands and 0.18 mm ring | 0.80 mm wide, 0.15 mm ring |
| Hole edge to other holes | 0.363 mm smallest measured gap | 0.30 mm |
| Hole to unrelated copper | 0.30 mm clearance rule including refilled ground at J3 | 0.30 mm |
| Copper to edge | 0.50 mm design rule | 0.30 mm |
| Mask between separate openings | Front 0.20 mm, back 0.22 mm | 0.15 mm |
| Legend | 0.15 mm stroke, 0.80 mm text rule and 0.15 mm clearance | 0.15 mm stroke, 0.60 mm text, 0.15 mm to pads |

I moved one SYS via and the CC1 via, adjusted CHG_EN, CHRG, VBUS and local connections, aligned the via centres to the 0.001 mm drill grid, inset one U5 legend line and refilled both ground pours. Keep the .kicad_dru file with the project for the via spacing rule. No change to the parts, their placement, or their electrical connections. The project library includes modified KiCad footprints with thicker legends. The BOM uses their new names. Prices and stock fields are inherited snapshots.

## USB-C fit and ordering

The [GCT USB4125 drawing](https://gct.co/files/drawings/usb4125.pdf) is a reference for the six-contact connector. The revised slots are 0.20 mm wider and longer than the original 0.60 × 1.20 mm pattern. The four centres stay on an 8.64 × 3.80 mm rectangle. The larger slots provide 0.10 mm extra nominal clearance per side. Solder cannot correct incompatible tab positions, insertion depth, or pin order.

Print the fit sheet at actual size with scaling off. Verify 65 mm along the long outline before comparing the actual connector. Check shell tab centres, body seating and the six signal contacts. Confirm the two CC pins separately reach R40 and R41, each 5.1 kΩ to ground, and verify VBUS and GND in both orientations. A paper check cannot establish plated fit or retention under plug forces. Confirm the PJ-205 and charging component packages as well. Some bodies are absent from the 3D renders.

Request a two-layer 1.6 mm FR-4, 1 oz quote with both sides masked and printed. Confirm four **plated** routed slots, finished 0.35 mm holes, minimum 0.15 mm rings and the intentional merged U4 ground-pad mask windows. Confirm thermal hole solder wicking and paste coverage before assembly. Gerbonara warned about G90 following the Excellon header in KiCad output. It read all 128 plated features and five non-plated holes. Confirm them in the supplier preview. The archive contains nine bare-board files. No stencil or assembly files are included. The [maker offer](https://pcblab.in/maker/) lists up to 50 × 50 mm. Get separate pricing for this outline.

## Verification and limitations

[KiCad tests](verification/tests.txt) · [ERC](verification/erc.rpt) · [Saved DRC](verification/drc.json) · [Refilled DRC](verification/refill.json) · [Drills](verification/drill-report.txt) · [Gerber readback](verification/gerbers.txt) · [Copper groups](verification/copper.txt) · [Revision comparison](verification/comparison.txt)

KiCad 10.0.9 found zero ERC or DRC messages under the project settings. See the raw reports for the inherited ignored check categories. No individual DRC exclusions were added. The comparison covered 326 terminals, 98 nets and 107 placements. The independent copper check passed 44 signal nets. Use bash tools/test.sh with KiCad 10 and its Python interpreter. After replotting the seven Gerbers and separate metric routed PTH/NPTH drills, run python3 tools/check_cam.py with Gerbonara 1.5.0. This rebuilds the review ZIP.

Charging remains enabled with R48 fitted and R42 at 5.00 kΩ for a nominal 250 mA target. U1 TEMP is grounded. There is no cell-temperature sensing. Verify charging and protection IC identities, polarity, protection trips, charging current and voltage, termination, thermal behavior and the cell's operating limits before connecting a real battery. USB inhibits playback. Verify the provisional 500 mA rail under radio bursts at low battery. No physical fit, powered testing, supplier acceptance or production approval is implied.
