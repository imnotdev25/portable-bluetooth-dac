# Rev 027 · Compact portable Bluetooth DAC

**Fabrication hold.** This is a routed engineering candidate. Use [the project](portable-dac-a3.kicad_pro) with its local libraries. [CAM](review-cam/) is for supplier review only. The native board is the design source. The power button remains ESP32-controlled with the same circuit and 92 fitted parts as Rev 026. The off-board cell connects to BT1. Do not connect a real cell during evaluation.

## Mechanical changes

The rectangular Edge.Cuts centerline measures **65 × 35 mm** (2,275 mm²), down 650 mm² from Rev 026. The job file includes the 0.10 mm profile stroke in its 65.1 × 35.1 mm bounding box. The [Gerber centerline](review-cam/gerbers/portable-dac-a3-Edge_Cuts.gm1) closes at the intended dimensions. Stack assumption is 1.6 mm, two copper layers. Finish, panel, manufacturing process and enclosure remain open.

Coordinates below are in mm from the upper-left laminate corner, positive right and down. Recheck the enclosure and cable paths using the actual hardware.

| Feature | Location / constraint |
|---|---|
| H1, H2, H3 | Ø3.2 mm at (4,4), (61,4), (3.65,28.45). H3 moved to the left. Check screw head clearance and RF proximity. |
| Bare WROOM-32E | Center (17.4,26.75). Nominal 18 × 25.5 × 3.1 mm body projects 4.5 mm below the board. Both copper layers have an antenna keepout. Keep metal and battery away. A breakout carrier will not fit. |
| J3 | PJ-205 at right edge y=27.5. Allow about 2 mm extra for its nose. Verify pin 1 sleeve, 2 tip and 3 ring on the purchased unit. |
| J6, J4 | USB-C on top edge, 3.3 V UART top entry at upper left. Confirm USB4125 shell and CC contacts and provisional header pitch. |
| Controls | BOOT and RESET moved to the left. POWER and PAIR remain accessible from the front. C5–C8 moved to the back near U4. |

[Top](verification/top.png) · [Bottom](verification/bottom.png) · [Front copper](verification/F.pdf) · [Back copper](verification/B.pdf) · [Schematic](verification/schematic.pdf). The renders omit some component bodies including J3. They cannot establish enclosure fit.

## Verification and open issues

- [KiCad 10 checks](verification/result.txt) recorded zero ERC issues, zero saved and refilled DRC issues, zero opens and zero schematic parity mismatches under the project rules. [Build log](verification/checks.log) includes 36 signal continuity checks, 71 charger mappings and the two host firmware tests. The demo remains muted and does not play Bluetooth audio.
- [Copper inspection](verification/copper.txt) found one connected group each for GND, SYS, 3.3 V, USB, cell rails, both switch nodes and the three I²S lines. Routing includes 0.20 mm sections on power nets. Review current paths, converter loops and the interrupted ground pours. The first layout left four open ground connections. The saved layout routes ground explicitly in addition to both pours.
- **Assembly hold.** Of 105 routed vias (0.60/0.30 mm), 36 distinct drill positions intersect SMD lands, including U3's thermal pad. Locations in copper.txt use KiCad absolute coordinates in nm. Drills in thermal footprints need separate stencil review. The alternative with pad keepouts had unresolved connections and was excluded. Obtain written process confirmation for filled, planarized and plated-over vias where needed, or reroute for a conventional process. Open holes risk [solder wicking](https://jlcpcb.com/blog/via-in-pad-pcb). No process waiver assumed.
- [Drill report](review-cam/drill-report.txt) includes 143 plated features with four slots and five nonplated holes. [BOM](review-cam/engineering-bom.csv) and [placement](review-cam/placement-mm.csv) agree on all 92 entries, 47 front and 45 back. Placement and paste differ from Rev 026. The 12 review ZIP members match the plotted files. No supplier DFM approval.
- **Power hold.** Check TPS63031 low-battery droop under simultaneous radio and audio load at the provisional 500 mA target. GPIO34 sleep leaves the audio rail powered. Check standby current and USB inhibit. Verify charger markings, protection thresholds, D9 pinout, charger current, temperature limits and fault behavior. TEMP is grounded. No cell reversal protection. Follow the [simulator-only sequence](ASSEMBLY.md).
