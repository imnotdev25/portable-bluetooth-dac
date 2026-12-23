# Rev 033A slim DAC case

A **118 × 48 × 14 mm** rectangular enclosure for the **65 × 35 × 1.6 mm** Rev 033A PCB. The rounded corners ease handling. The battery sits beside the board, leaving the USB-C and 2.5 mm headphone connections on their original edges. Behind the board there is room for the overhanging WROOM antenna. The roof has four 12.6 × 1.8 mm slots over the ESP32, two captive top plungers for POWER and PAIR, recessed access holes for BOOT and RESET, LED holes and an opening for the 3.3 V UART header.

## Dimensions

| Feature | Model |
|---|---|
| Battery envelope | 34 × 22 × 9 mm for the 502030 pack and protection wrapping |
| Tape allowance | 1 mm beneath the pack |
| Base floor and lid roof | 1.6 mm each |
| Clearance above the modeled battery and tape | 0.8 mm |
| Clearance between floor and PCB underside | 3.2 mm |
| Clearance between PCB top and lid roof | 6.0 mm outside the cutouts |

The shell is 14 mm high before the buttons. The plungers can extend about 1.1 mm above the lid. A stacked 9 mm pouch, 2 mm PCB and 1 mm tape already use 12 mm before the shell and populated components. The side-by-side layout is what allows the thin case.

## Print and fit

Open **DAC-033A-slim-Bambu.3mf** in Bambu Studio. It contains the base, lid and two plungers. It uses an A1 mini 0.4 mm preset as a placeholder. Select your actual Bambu model and PETG filament profile before slicing. The supplied meshes are also available as individual STLs. Use 0.20 mm layers, four walls and 20% gyroid infill. Place the base floor down, lid outside face down, and both plungers flange down. Supports are off.

Use three M3 × 4 mm screws in the PCB standoffs and four M2.5 × 12 mm screws in the case bosses. The modeled pilot holes can be tapped after printing. Measure screw length from beneath the head. The M2.5 screws have 0.25 mm nominal tip clearance. Use thin washers if needed to keep the tips from bottoming out. Insert the plungers from inside the lid and verify both switches return freely. The nominal plunger clearance is 0.20 mm. If a plunger holds a switch down, adjust its underside to suit the actual actuator height.

Measure your wrapped battery and check the tape and wire bends with the lid fitted. Check PCB underside parts and solder joints against the floor, and ensure the plug overmolds can pass through the openings and seat completely. Check antenna range with the case closed. The 502030 code identifies the nominal pouch size. Verify the pack's actual charge rating against the board's charge-current setting before connecting it.

[PCB mechanical and electrical notes](../../pcb-revisions/rev-033A-pcb-lab/README.md) · [Example 502030 pack drawing](https://www.fpbattery.com/wp-content/uploads/2024/06/fpbattery-502030-3.7V-200mAh-Lithium-Polymer-Battery-Specification.pdf#page=2)
