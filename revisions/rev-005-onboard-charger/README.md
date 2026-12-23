# Onboard USB-C charger — engineering candidate only

Open `portable-dac-a3.kicad_pro` **in this directory**. The older `hardware/`, `routing-candidate/` and `donor-integration/` versions do not have this circuit. No external charger board or donor-module connector is required by this design. The cell leads solder directly to BT1; there is no battery socket. [Top 3D view](pcb-top.png) · [Underside 3D view](pcb-bottom.png). J3 (audio jack) and U3 (converter) have no body models in these views; the cell and enclosure are not shown. Do not fabricate or power this revision without the checks below.

| Function | Board references and design choice |
|---|---|
| USB input | J6, GCT USB4125 family six-contact top mount, four through-hole shield tabs. A5 and B5 each have their own 5.1 kΩ pull-down (R40/R41). Both VBUS contacts feed the charger. Shield and USB returns land on protected GND. Not a USB data or PD port. |
| Charging | U1 TP4056 exposed-pad package, C40/C41 local 10 µF, D1/D2 and R45/R46 for CHRG/STDBY. R42 is 10 kΩ (about 130 mA typical in the linked datasheet), **not 1 A**. R47 pulls CE low; R48 is **do not populate** on the schematic and PCB. Charging is disabled in the default assembly. |
| Protection | U2 Pingjing DW01A, R43 470 Ω, R44 2 kΩ, C42 100 nF. Q1 Fortune FS8205A TSSOP-8: raw negative at S1 pins 2/3, protected GND at S2 pins 6/7; gates 4/5 to OD/OC; common drains internally connected, no external connection. |
| Cell and DAC | BT1 consists of two plated solder holes: **B+ (1) = CELL_POS; B− (2) = CELL_NEG**. B− is not system GND. CELL_POS feeds the charger BAT pin and D6 anode. The DAC uses protected GND. No VBUS-to-SYS power path or automatic load sharing. |

## Before assembly or applying power

- Buy parts matching the chosen land patterns, or identify and measure the actual salvaged parts before fitting them. The CA-033-TC module outline is not used. Check USB shell leg slots, overhang, seating plane and enclosure; ESOP exposed pad dimensions; Q1 marking, pitch and pin 1; and polarity of the actual cell leads. Check wire fit in the 0.75 mm holes and provide strain relief in the enclosure; do not solder directly to a pouch cell. Similar six-pin sockets and '8205A' devices are not automatically interchangeable.
- Qualify the 1S cell's chemistry, 4.2 V limit, allowed charge current and required temperature supervision. TEMP is grounded: chip thermal regulation does **not** monitor the cell. If the pack needs a thermistor, redesign this interface before enabling charging. The 10 kΩ choice is a design target, not a pack approval. Leave R48 absent until qualified. Charge only with playback off; SW1 is not a USB interlock.
- Check regulator switch loops, charger heat spreading, current-carrying trace widths, pad/via fabrication limits, USB input current budget and enclosure temperature. Check FET polarity, both cutoff directions, reconnect behavior, and absence of any low-impedance path bypassing Q1. Use appropriate current-limited bench equipment before any real-cell evaluation.
- The inherited DAC is unfinished: L1, D5 and four switch footprints including SW1 were absent from the routed baseline. This revision focuses on the charging subsystem, not a release of those unrelated blocks.

## Design references

- [TP4056 datasheet and RPROG table](https://dlnmh9ip6v2uc.cloudfront.net/datasheets/Prototyping/TP4056.pdf)
- [Fortune FS8205A, Rev 1.2, page 3 pin diagram](https://www.ic-fortune.com/upload/Download/FS8205A-DS-12_EN.pdf)
- [Pingjing DW01A Rev 3.0, pinout and application resistor ranges](https://uelectronics.com/wp-content/uploads/2021/05/Datasheet-DW01A.pdf)
- Footprint: KiCad 10 `Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal`; use the exact mating part drawing, not generic donor dimensions.

`python3 check_charger.py` (KiCad CLI 10 and Python `defusedxml`) compares 62 charger/interface connections in an exported schematic netlist with the saved board pads and checks the charge-enable DNP state. It does not test the physical parts or cell.
