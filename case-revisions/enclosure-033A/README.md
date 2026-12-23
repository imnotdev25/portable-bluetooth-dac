# Rev 033A portable DAC enclosure

The enclosure is 78 × 48 × 24.4 mm with a 2.2 mm wall. Press caps extend above the nominal height. It uses the 65 × 35 × 1.6 mm Rev 033A board and accommodates the ESP32 module's antenna overhang. Dimensions are referenced to the KiCad board outline and component land patterns.

## Print

Open the 3MF in Bambu Studio and select your Bambu model and filament profile before slicing. The project uses an A1 mini 0.4 mm preset as a placeholder. It contains one base, one lid and two plungers. Each part is also available as an individual STL. All are oriented on the bed. The lid prints with its outside face down, the base with its floor down and the plungers with their flanges down. The starting profile is PETG, 0.4 mm nozzle, 0.20 mm layers, four perimeters, 20% infill and supports off. Set temperatures from the filament manufacturer's profile. Check the slicer's first layer and hole dimensions.

## Fit and assembly

1. Dry-fit the populated board on its three standoffs. Check the bottom-side parts, the battery wire route and the depth of all seven screw holes. Use three M3 × 6 mm screws for the PCB after tapping or sizing the printed pilots. Stop if a screw binds or reaches the bottom of its pilot.
2. Compare the actual LiPo, including tape, protection board, and lead exit, with the 34 × 22 × 6.5 mm allowance for a 502030 pack. The modeled envelope includes up to 2 mm of added length beyond a 32 mm protected-pack reference and leaves 3.8 mm below the PCB underside. Allow for the mounting strip and lead bend. A thin removable adhesive strip can retain the cell between the low rails. Check separation between the pouch and PCB underside. Verify the actual pack's label and charge-current rating before use. The 502030 size code alone does not establish 500 mAh or the allowable charge current. See the PCB release notes.
3. Fit the two plungers from inside the lid, narrow stems toward the outside. Check that both buttons return freely after closing the case. Use a slim nonconductive tool for BOOT and RESET. The rectangular top opening exposes the UART header. Three smaller top openings align with the LED locations.
4. Check the actual USB-C receptacle, 2.5 mm PJ-205 jack and cable overmolds with the case closed. The wall openings allow for plug bodies as well as the receptacles. The nominal receptacle faces are recessed about 3.4 mm at USB-C and 4.5 mm at the headphone jack. Confirm plugs seat fully with no pressure against the board. Close the lid with four M2.5 × 16 mm screws suitable for tapped plastic pilots. Keep metal hardware in its intended positions away from the antenna and cell. Check Bluetooth range with the battery and lid in place.

Edit `battery` for the measured battery envelope, `usb_slot` and `jack_slot` for the plugs, and `switch_height` and `stem_h` for the measured actuators in the OpenSCAD source. Select each `part` when exporting. Fastener fit, port mating, battery fit and switch feel require a physical check. No fit print has been made.

[Example 502030 pack drawing](https://www.fpbattery.com/wp-content/uploads/2024/06/fpbattery-502030-3.7V-200mAh-Lithium-Polymer-Battery-Specification.pdf#page=2)

[Rev 033A PCB and electrical notes](../../pcb-revisions/rev-033A-pcb-lab/README.md)
