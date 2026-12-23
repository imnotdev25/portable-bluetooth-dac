# Rev 033A rear-battery DAC enclosure

The rectangular shell is **83 × 68 × 18 mm**, excluding the raised POWER and PAIR caps. It uses the 65 × 35 × 1.6 mm Rev 033A board. The rear bay behind the board holds the 34 × 22 × 9 mm battery envelope and 1 mm tape. This arrangement allows a low case while preserving clearance over the populated board and around the ESP32 antenna. Four through-vents are aligned over the WROOM body.

- The top has POWER and PAIR plungers and ESP32 vents. BOOT, RESET and the programming header have no enclosure openings. Leave the upright UART header unpopulated if it isn't needed and use the board's pads with the lid open for programming.
- The 2.5 mm headphone jack has a 4.4 mm case throat, allowing 0.2 mm radial clearance against a nominal 4 mm diameter. The outer recess admits the plug housing. The modeled throat centre is 2.5 mm above the PCB and is provisional until the actual jack is measured. Check that the plug seats fully. Charge through the front USB-C opening.
- Use four **M3 × 10 mm low-head screws**, with heads up to 6.3 mm in diameter and 3.1 mm tall. Slide standard M3 hex nuts (5.5 mm across flats, approximately 2.4 mm thick) into the lid tabs from the inside. Close the lid and insert the bolts from the underside. The bolt heads sit in bottom recesses. The top above each fastener stays solid. Secure the PCB separately using three M3 × 4 mm screws in the printed standoffs after checking the pilot fit.
- Install the two printed caps from the lid interior with stems facing out. Check they return freely. Confirm the real cell, wire bend, connector dimensions and fastener fit on a first print. Use the PCB release notes for electrical bring-up and confirm the actual cell charging limits before use.

Open the 3MF in Bambu Studio. It includes one base, one lid and two caps, using an A1 mini 0.4 mm placeholder preset. Choose your actual Bambu Lab printer and PETG filament. The suggested process is 0.20 mm layers, four walls, 20% gyroid infill and supports off as a starting point. Inspect bridging at the nut traps, bolt-head recesses, and headphone opening in the slicer preview. The STLs are also arranged on the bed plane individually. The lid prints with the outside face against the bed.

[Rev 033A PCB notes](../../pcb-revisions/rev-033A-pcb-lab/README.md)
