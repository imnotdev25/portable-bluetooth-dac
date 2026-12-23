# 65 × 45 mm carrier — three mounting holes, 3 mm antenna overhang

Open `portable-dac-a3.kicad_pro`. Dimensions are **65 mm left-to-right × 45 mm from the USB edge to the antenna edge**, measured between outline centerlines. The on-board charger, long-press button, USB playback inhibit and amplifier schematic are unchanged from the 50 × 40 mm RC2. The headphone jack still projects 2 mm past the right edge.

## Flashing switches

SW3 (BOOT) and SW4 (RESET) use BZCN `TSC008A1718A`. SW1 (long-press POWER) and SW5 (PAIR) were not changed. The [manufacturer drawing supplied with the part](https://robu-prod-media.s3.ap-south-1.amazonaws.com/products/attachments/uPXu2YXViXLyRclEx0uc2giQGIR5RbUVnDdQkzlh.pdf), PDF page 2, specifies four 1.30 × 0.90 mm lands on 6.10 × 3.70 mm centers. Pins 1/2 are common, and 3/4 are common; pressing the button connects the two rows. The local footprint maps each common pair to one schematic pin. The drawing shows a 5.15 mm square body, 6.4 mm lead span, and code 17 = 1.7 mm height. Force code 18 means 180 gf nominal, with ±50 gf tolerance, not 50 gf nominal. Confirm the physical lot and panel actuator fit before ordering the enclosure.

## Enclosure dimensions

Hole centers measured from the upper-left corner of the carrier (USB edge at y = 0; antenna edge at y = 45), in mm:

| Hole | x | y |
|---|---:|---:|
| H1 | 4 | 4 |
| H2 | 61 | 4 |
| H3 | 51 | 41 |

No fourth hole is provided at the lower-left ESP antenna corner. H3 is inset to clear the jack. M3 is an assumption: each hole is unplated, 3.2 mm diameter, with a nominal 6.5 mm screw-head exclusion for routing and pours on both faces. Check actual heads, washers, standoffs, and plug access before enclosure manufacture.

The antenna tip is 3.00 mm past the antenna edge and all module solder pads remain on the carrier. The antenna region is about 6.19 mm long; **3.19 mm of it is still above carrier material**. The WROOM-32E footprint's antenna keepout is retained; clipping the RF keepout to the antenna tip alone would allow nearby copper where the footprint forbids it. There is no extra carrier extension beyond the rectangular outline. Keep the battery, screws and enclosure metal away and test Bluetooth range in the actual enclosure. If no board material under any of the antenna is required, use a notch or more overhang.

Engineering candidate, not a fabrication release. Check the routed DRC report for the current board, not a previous revision. Keep charge-enable R48 unpopulated pending cell qualification. A passing pin-mapping check is not a powered charger or audio test.
