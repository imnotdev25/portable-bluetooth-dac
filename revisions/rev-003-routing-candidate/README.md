# A3 routed candidate — engineering review only

Open `portable-dac-a3.kicad_pro` in this folder. The original placement in `../hardware/` is unchanged. The candidate keeps its 60.6 × 40 mm two-layer outline, connectors and ESP32 antenna rule area. Both copper layers have filled GND zones.

KiCad 10.0.9, on the saved board: **0 unconnected items among the 55 placed footprints**, down from 119. Recheck with `kicad-cli pcb drc --schematic-parity --severity-all portable-dac-a3.kicad_pcb`. The accompanying `routing-drc.json` is the report for this board.

**Not for fabrication.** No copper clearance violations or shorts are reported, but the board does not implement the full schematic. The 35 schematic-parity findings include six absent footprints (L1, D5 and SW1/SW3/SW4/SW5), the U6 footprint assignment mismatch and 28 no-connect representation differences. The 50 physical findings are 12 undersized drills on U4 pad 39 and 38 silkscreen warnings. No board rules were relaxed.

Before layout freeze: qualify and place L1, the jack protection and four switches; reroute their nets. Inspect the converter switching loops and power neck-downs, I²S and analog return paths, RF clearance in the assembled enclosure, and jack contact order. Refill, recheck parity and connectivity, and rerun DRC after these changes. Zero opens on the present pads is not a functional, thermal or manufacturing sign-off. Do not run the original placement generator over this candidate.
