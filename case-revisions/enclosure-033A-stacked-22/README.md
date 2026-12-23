# Rev 033A DAC case with battery beneath the board · 22 mm

The shell is **75 × 51.1 × 22 mm**, excluding the raised button caps. It houses the **65 × 35 × 1.6 mm** Rev 033A PCB and a **34 × 22 × 9 mm** wrapped battery envelope. The cell lies flat on 1 mm of tape on the floor, directly underneath the PCB. The pouch is rotated so it clears U7 in plan, while keeping the 1 mm tape allowance. Standoffs keep the pouch below the populated underside. Route the battery wires around the board edge so the lid and standoffs cannot pinch them.

| Stack from the floor up | Height |
|---|---:|
| Case floor | 1.4 mm |
| Adhesive allowance | 1.0 mm |
| Battery | 9.0 mm |
| Space for underside components, solder and clearance | 1.6 mm |
| PCB | 1.6 mm |
| Space above PCB for components and button mechanism | 6.0 mm |
| Lid roof | 1.4 mm |
| **Shell height** | **22.0 mm** |

- The lid has only the POWER and PAIR button caps and four vents over the ESP32. There are no BOOT, RESET, LED or programming openings on top. Programming is accessed with the lid removed.
- Use four M3 × 16 mm low-head bolts, heads up to 6.3 mm in diameter and 3.1 mm tall. Slide 5.5 mm across-flats M3 hex nuts into the lid traps from inside and insert the screws from underneath. Use three M3 × 4 mm PCB screws in the standoffs after checking the pilot fit.
- The side headphone opening is 4.4 mm for a nominal 4 mm diameter, with a recess for the plug body. The vertical axis is provisional at 2.5 mm above the PCB. Check the actual jack and plug seat. The front USB-C opening is 14 × 9 mm and admits the molded cable housing.
- Use the supplied Bambu 3MF for the base, lid and two button caps. It uses an A1 mini 0.4 mm placeholder preset. Select your actual Bambu Lab model and PETG profile. Starting settings are 0.20 mm layers, four walls, 20% gyroid infill, and supports off. Inspect the nut slots and port bridges in the slicer. The STLs are already oriented for printing.
- Confirm the wrapped battery height, solder and underside component clearance, and free button travel on the first print. The 1.6 mm gap is the entire allowance for underside components, solder, and a thin insulating barrier. Fit the board on its standoffs and measure the tallest point above the battery before installing the pack. Keep the pouch free of pressure from the PCB, sharp solder joints, and the case. The print gate checks envelopes. This tight stack needs a physical clearance check. The lid should close without exerting pressure on the pouch. Follow the PCB's electrical bring-up notes before using the battery.

[Rev 033A PCB notes](../../pcb-revisions/rev-033A-pcb-lab/README.md)
