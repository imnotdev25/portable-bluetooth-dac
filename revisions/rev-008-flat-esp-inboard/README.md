# Inboard antenna revision — engineering candidate

[KiCad project](portable-dac-a3.kicad_pro) · [Top 3D view](pcb-top.png) · [DRC report](routed-drc.json)

The antenna end of U4 is now **0.76 mm inside** the lower PCB edge (nominal F.Fab body); the 60.6 × 40 mm outline and J4 pinout are unchanged. A two-layer rule area reserves the board material under and around the antenna. Keep the battery, leads and conductive enclosure parts away; confirm RF range with the assembled enclosure. The custom J4 is a provisional 2.54 mm top-entry header, not a guaranteed fit for genuine 2.50 mm JST XH.

R24 (TX series resistor) is closer to J4. R34 (EN pull-up), U8 (reset supervisor) and C35 are grouped on the header side. RX remains direct. Relative to `flat-esp`, total routed TX length across R24 fell from 62.30 to 33.53 mm, and RX from 30.08 to 23.17 mm. The branched RUN_EN net **grew** from 64.53 to 84.92 mm. RESET_BUTTON has no completed trace to a switch; SW4 is still unplaced.

## Protection decisions

- No SS36 in series with USB VBUS: the [TP4056 datasheet](https://dlnmh9ip6v2uc.cloudfront.net/datasheets/Prototyping/TP4056.pdf) specifies that no external blocking diode is required. A series rectifier is not an ESD or overvoltage clamp. If the threat is connector ESD, specify USB-rated transient protection for VBUS and the exposed CC pins. A sustained overvoltage requires a disconnect, not a shunt TVS alone.
- No SS36 in the shared battery lead: that lead must conduct both when charging and when supplying the DAC. Keep the DW01A and back-to-back FS8205A for pack fault protection; do not rely on them to tolerate reversed cell leads at BT1. For reverse-insertion tolerance, qualify a low-resistance, charger-compatible bidirectional protection circuit that remains safe with USB already applied.
- D6 is a PMEG2010ER-Q on the discharge-only CELL_POS-to-SYS branch. It is not in the TP4056 BAT sense path. If reducing battery loss is the priority, evaluate a low-quiescent-current ideal diode here, checking voltage drop, reverse blocking, low-cell startup and cutoff behavior before replacing D6. D1/D2 are indicators and D5 is an ESD candidate; an SS36 is not a substitute for them.

[Charger assembly restrictions](../onboard-charger/README.md) still apply. Do not fabricate or apply battery power: the full board DRC/parity checks are not clean, and qualification of the actual cell, port and thermal design is outstanding.
