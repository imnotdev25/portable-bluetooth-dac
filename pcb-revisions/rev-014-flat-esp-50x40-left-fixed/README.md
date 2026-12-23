# 50 × 40 mm DAC — left headphone output repaired

This revision routes HP_LEFT from U6 pad 16 on the back to J3 pad 2 on the front, using 0.20 mm copper and three 0.50/0.30 mm through vias. Two 0.60/0.30 mm GND stitching vias join isolated pours. No schematic or component placement changed relative to `flat-esp-50x40-jack-2mm/`. The routed DRC report has zero unconnected items and no shorts, but still has 136 board findings and 33 schematic-to-PCB findings; it is not fabrication-ready.

This revision retains the [hardware long-press button](../flat-esp-50x40-longpress/README.md). J3's front housing datum is on the right PCB edge (X = 100 mm). The modeled PJ-205 barrel ends at X = 102 mm. The nearest solder pad ends 2.20 mm inside the edge; the nearest 1.8 mm locator hole ends 2.10 mm inside. These are footprint dimensions, not proof of enclosure fit. Check the actual socket, panel thickness, opening diameter and plug shoulder together.

D4 is a series Schottky between the USB-C input and the charger. Pad 2 (anode) faces J6 A9/B9 on `USB_VBUS_RAW`; pad 1 (striped cathode) faces C40 and the TP4056 input on `VBUS`. CC resistors, protected system ground and the bidirectional battery path are unchanged. A reversible USB-C connector does not reverse polarity in normal use. D4 blocks a negative voltage applied to VBUS relative to board ground; it is not protection against arbitrary miswiring, ESD, overvoltage or a reversed cell.

The proposed `SS36-JSCJ-60V` uses a provisional SMA land pattern: qualify the exact manufacturer's package and pad dimensions before ordering. The diode consumes voltage headroom. Keep charge enable R48 DNP until the cell is qualified and a current-limited supply test at minimum USB voltage, worst-case cable drop and near-full cell voltage confirms adequate charger input headroom. Static connectivity checks cannot establish that charging will complete.

Open `portable-dac-a3.kicad_pro`; `routed-drc.json` is the board-wide check. This is an engineering revision, not a fabrication release.
