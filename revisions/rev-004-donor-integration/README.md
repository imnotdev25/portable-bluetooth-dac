# Donor transplant: placement study only

Use the BCL-QC0875 as a **parts donor**, not a daughterboard. Reuse the actual USB-C socket, charger, protection controller, dual MOSFET and qualified passives on the DAC PCB. Only the cell connects by cable. Retain the A3 charge-only policy (SW1 off while charging); this is not a power-path charger.

Open `portable-dac-a3.kicad_pro` and show `User.Drawings` in PCB Editor. The new top-edge rectangles show a preliminary 18 × 11 mm integration area and an 8.94 × 7.30 mm socket body envelope. They are not land patterns, a copper keepout, or a guaranteed fit. Neither board edge nor copper changed. The copied schematic and J5 still implement the old external protected-input interface; this is not the finished transplant or a fabrication package.

### Proposed placement inside the study area

In top view, the dashed **B: TP4056** box puts the charger on the back under the socket; the solid **F: DW01A** and **F: dual FET** boxes put the protector and switch on the front toward J5. These boxes allocate space, not package dimensions. The back-side option depends on socket anchor holes, enclosure clearance, and room for the charger’s thermal copper. If those conflict, move the charger rather than shrinking its thermal area. The front-side FET box still needs a package courtyard check against C32/C33 near its lower edge. Drawing labels now mark proposed locations for the charger input and battery capacitors (CIN and CBAT), program resistor, and status LEDs with their resistors on the back. The two independent CC resistors and the protector’s supply resistor, bypass capacitor, and CS resistor are marked on the front. These are group locations, not footprints: orient the capacitors to the actual IC pins, and check LED visibility against the enclosure. The keyed cell plug is proposed at the current J5 location (103, 54 mm); no connector footprint or polarity is selected. Do not connect a cell to the existing pads.

## Electrical change to make after donor identification

- Replace the J5 module-output interface with a keyed cell connector. Do not repurpose the existing J5 negative pad/trace as cell negative: it is tied to system GND. Route a distinct CELL_NEG to the protection controller and the cell-side MOSFET source. No copper pour, USB shield, programming return or jack sleeve may bypass the protection FETs.
- Map the two MOSFET gates, sources and drains on the unpowered donor. Reproduce the verified protection circuit, including its sense resistor and local bypass. Feed the existing D6/SYS path from protected output, not USB VBUS.
- Route VBUS to the charger input, BAT to the verified battery positive net, charger GND to protected return. Provide independent CC1 and CC2 sink terminations if verified for this passive connector. Do not infer pad numbering, ground tabs or stake dimensions from the shell width alone.
- Recalculate the PROG resistor for the actual charger and cell; do not reuse an assumed 1 A setting for a 500 mAh cell. Verify the pack's temperature-sensing requirements. No battery-powered test until orientation, polarity, charging limits, protection and thermal behavior are qualified.

## Donor inventory (user-reported typical values, not measured)

R1–R6 below are donor labels, not DAC board reference assignments. No listed value is a released BOM choice.

| Donor item | Reported part or value | Check before transfer |
|---|---|---|
| Charger | TP4056, SOP-8 or ESOP-8 | Identify the vendor, pin 1, exposed pad and its required connection. Verify TEMP and CE wiring; do not assume the donor monitors cell temperature. |
| Protector | DW01A, SOT-23-6 | Match the full marking and pinout. The reported ~4.3 V / ~2.4 V thresholds are fault limits, not normal charge or playback targets. |
| Pack switch | FS8205A, TSSOP-8 or six-pin package | Count leads and identify both gates, sources and the common drain; the two candidate footprints are not interchangeable. |
| R3 (PROG) | 1.2 kΩ (122), 0603; reportedly ~1 A | Not approved for the 500 mAh cell. The reported alternatives (2 kΩ ≈ 580 mA, 3 kΩ ≈ 400 mA) are not approved either; select from the identified charger law, pack rating and USB/thermal limits. |
| R1, R2 and status LEDs | 1 kΩ (102), 0603 per LED | Map CHRG and STDBY to their LEDs; record LED polarity and package. |
| R5 (protector supply) | 100 Ω (101), 0603 | Conflicts with the 470–1500 Ω range in the [existing DW01A reference review](../.pcba-workflow/circuit-review.md). Verify the fitted protector's datasheet and actual resistor; do not freeze 100 Ω. |
| R6 (protector CS) | 1 kΩ (102), 0603 | Series connection from CS to OUT−; not a load-current shunt. Do not bridge OUT− to B−. |
| USB-C CC pull-downs | 2 × 5.1 kΩ (512), 0603 | One from each independently mapped CC pin to protected GND; never join CC1 and CC2. |
| Charger bypass | 2 × 10 µF, 0805 | One at VCC and one at BAT; verify voltage rating and effective capacitance. |
| Protector bypass | 100 nF, 0603 | Place between protector VCC and its cell-side ground (B−), not OUT−. |

## Needed before copper

Before removing parts: photograph both PCB faces, IC markings/pin-1 indicators, connector side and anchors with scale. Record unpowered continuity from B+/B− and OUT+/OUT− to charger ground and the dual FET. Photograph the connector underside after removal or supply its exact drawing. Record the cell label and connector polarity. Use the [existing qualification checklist](../.pcba-workflow/salvage-assessment.md) for verification; older baseline alternatives in that document are not the chosen donor architecture.
