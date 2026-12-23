# Verification of the TSC008 DFM candidate

Saved PCB SHA-256: `79c6d57a35ebb23b02deef02fec77413abe063fa7db247c94f9fa611aca7feaa`. KiCad 10.0.9. No hardware measurements were made.

| Check | Result |
|---|---|
| [Board-wide DRC](../routed-drc.json), zone refill, all track errors, schematic parity | 0 physical violations, 0 unconnected items, 0 parity findings; no per-item exclusions. The report lists the project's inherited ignored rule categories. |
| [ERC](erc.json) | 0 violations. |
| Physical copper | `verify_signal_copper.py` passed 18 net checks: both DAC/filter/amplifier/jack chains, BOOT, RESET, POWER, DAC mute, regulator enable, off timer, and both L1 switch nodes. Pads, tracks and vias are checked by layer and copper-shape intersection; zone connectivity is checked by DRC. |
| Charger and firmware | 74 pin mappings, cell-return isolation and R48 DNP interlock passed. The status-LED C host test built with warnings as errors and exited zero. Neither constitutes a powered test. |
| Negative controls | Removing the POWER net's tracks in a disposable copy failed **both** KiCad DRC and the physical copper test. Removing the R48 board DNP attribute in a separate fault case failed the charger checker. |
| [Board statistics](board-stats.json) | 65.00 × 45.00 mm centerline outline, 1.60 mm nominal thickness, min trace 0.2000 mm, min track-to-track clearance 0.2016 mm, min drill 0.3000 mm. USB_VBUS_RAW, VBUS, CELL_POS, CELL_NEG, SYS and V3V3 each include 0.80 mm sections, with narrower necks down to 0.20 mm. No load-current or thermal rating inferred. |
| CAM readback | Opened all nine final Gerber layers in a second parser (Gerbonara). The four profile lines close on a 65 × 45 mm rectangle. Reopened both drills: 152 plated round holes + 4 plated slots; 2 × 1.8 mm jack locators + 3 × 3.2 mm non-plated mounting holes at the specified locations. The bottom stencil has no flashes at R48; its pads remain in copper. |
| Package integrity | ZIP contents matched all files in `prototype-handoff/gerbers` byte for byte; all manifest hashes verified. The electrical-test netlist is supplied for the fabricator to compare against CAM. |

**Decision:** send for fabricator/assembler review, not volume production. Charging is intentionally disabled. See [ASSEMBLY.md](../ASSEMBLY.md) for release gates and the battery-free first-power procedure.
