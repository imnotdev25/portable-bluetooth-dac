# Portable Bluetooth DAC

A battery-powered Bluetooth headphone DAC built around an ESP32-WROOM-32E module, a separate stereo I²S DAC, and a headphone amplifier. This repository archives the KiCad and printable enclosure revisions from the first mechanical study through the compact Rev 033A prototype.

**Build status:** Rev 033A passes the recorded KiCad and Gerber geometry checks. The PCB remains on fabrication hold pending connector fit, battery-charging, and low-battery rail validation. The current enclosure passes digital mesh and fit checks. Print a dry-fit sample before installing the battery.

## Start here

| Item | Files |
|---|---|
| PCB Rev 033A, 65 × 35 mm | [Design notes](../pcb-revisions/rev-033A-pcb-lab/README.md) · [KiCad project](../pcb-revisions/rev-033A-pcb-lab/portable-dac-a3.kicad_pro) |
| Schematic and BOM | [Schematic PDF](../pcb-revisions/rev-033A-pcb-lab/verification/schematic.pdf) · [BOM CSV](../pcb-revisions/rev-033A-pcb-lab/bom.csv) · [Assembly placement CSV](../pcb-revisions/rev-033A-pcb-lab/verification/placement.csv) |
| Review manufacturing package | [Gerbers and plated/non-plated drills](../pcb-revisions/rev-033A-pcb-lab/Rev-033A-PCB-LAB-Gerbers-REVIEW.zip) · [Gerber verification](../pcb-revisions/rev-033A-pcb-lab/verification/gerbers.txt) |
| Current 75 × 51.1 × 22 mm enclosure | [Print and assembly notes](../case-revisions/enclosure-033A-stacked-22/README.md) · [Bambu Studio project](../case-revisions/enclosure-033A-stacked-22/DAC-033A-stacked-22-Bambu.3mf) · [OpenSCAD source](../case-revisions/enclosure-033A-stacked-22/DAC-033A-stacked-22.scad) |
| Player firmware | [ESP32 firmware source and flashing guide](../firmware/) · [Firmware downloads](https://github.com/imnotdev25/portable-bluetooth-dac/releases) |
| Design history | [33 numbered PCB revisions](../pcb-revisions/README.md) and [six enclosure revisions](#enclosure-revisions) |

![Rev 033A PCB](../pcb-revisions/rev-033A-pcb-lab/verification/top.png)

## Hardware

- **Bluetooth and controls.** The bare ESP32-WROOM-32E-N4 is the Bluetooth controller. The circuit provides POWER and PAIR buttons and an internal 3.3 V UART programming header with BOOT and RESET access. The enclosure lid covers programming access. Remove it before attaching a programmer.
- **Audio path.** The ESP32 sends I²S to the TI PCM5102APWR DAC. A TPA6138A2PWR amplifier drives the PJ-205 2.5 mm stereo headphone socket. Check the actual socket's contacts and fit before assembly.
- **Power.** Rev 033A uses the adjustable TPS631000DRLR buck-boost converter on the 3.3 V rail. Check the provisional 500 mA target against radio bursts, both audio channels, and low battery.
- **Charging and protection.** The six-contact USB-C receptacle is for 5 V charging, with separate 5.1 kΩ CC pull-downs. The design uses a TP4056-style charger, a DW01-family protection IC and dual MOSFET, with USB insertion inhibiting playback. Confirm the selected parts, protection thresholds and charge behavior before use.
- **Assembly decision after the Rev 033A export.** Fit 5.1 kΩ ±1% at R42 if the specified 5.00 kΩ part is unavailable. The historical KiCad BOM retains 5.00 kΩ. The TP4056 reference formula estimates about 235 mA with 5.1 kΩ. Measure the installed charger on a suitable battery simulator before connecting a cell. The design has no cell-temperature sensing.

The current player app lives in [firmware/](../firmware/). It implements Bluetooth Classic A2DP receive, I²S playback, pairing, mute sequencing and automatic or button-triggered standby. Wi-Fi and BLE stay off. The revision folders retain the earlier [power-button and LED demo](../pcb-revisions/rev-033A-pcb-lab/firmware/power-demo/) and tests. GitHub Actions builds the app and packages flash images for firmware tags. The player still needs bench validation on a populated board.

## PCB revisions and verification

The archive runs from **Rev 001 through Rev 033A**, with A and B regulator variants in Revs 031 and 032. Intermediate revisions cover charger integration, power control, antenna placement, routing, and the move from larger outlines to 65 × 35 mm. Each revision retains its own design and available review outputs. Use the schematic, PCB, BOM, placement and CAM files from the same revision.

Rev 033A adapts the two-layer board to the checked PCB LAB manufacturing limits. It uses 0.35 mm via and thermal drills, 0.15 mm nominal annular rings, and four 0.80 × 1.40 mm plated USB-C mounting slots. The recorded KiCad 10.0.9 checks found zero ERC/DRC messages, zero unconnected items and zero schematic mismatches. The supplier has yet to approve the mechanical fit and production release. See the [technical report](../pcb-revisions/rev-033A-pcb-lab/README.md).

## Enclosure revisions

| Folder | Layout and purpose |
|---|---|
| [Original](../case-revisions/enclosure-033A/) | 78 × 48 × 24.4 mm, early battery-under-board enclosure |
| [Slim](../case-revisions/enclosure-033A-slim/) | 118 × 48 × 14 mm, side-by-side battery and PCB |
| [Rear bay](../case-revisions/enclosure-033A-rear/) | 83 × 68 × 18 mm, rear battery bay and concealed M3 hardware |
| [Shortened rear bay](../case-revisions/enclosure-033A-short/) | 75 × 68 × 18 mm, compact rear-bay footprint |
| [Stacked 25 mm](../case-revisions/enclosure-033A-stacked/) | 75 × 51.1 × 25 mm, battery directly beneath PCB |
| [Stacked 22 mm](../case-revisions/enclosure-033A-stacked-22/) | **Current enclosure**, 75 × 51.1 × 22 mm with tighter vertical clearance |

The current enclosure takes a 34 × 22 × 9 mm wrapped battery envelope with a 1 mm tape allowance. The lid has two button caps, four ESP32 vents, and concealed nuts for M3 bolts inserted from below. External openings are for USB-C and the headphone plug. The 1.6 mm allowance over the pouch includes underside parts, solder and insulation. Check actual component heights, plug fit, and battery clearance on a first print.

Print one base, one lid and two caps. The supplied 3MF uses an A1 mini 0.4 mm placeholder. Select your actual printer and PETG profile before slicing. Starting settings are 0.20 mm layers, four walls and 20% gyroid infill. A full shell set is estimated at 28–29 g of PETG before purge or brim. Use the slicer for the exact estimate.

![Exploded render of the 22 mm enclosure](../case-revisions/enclosure-033A-stacked-22/case-preview.png)

![22 mm enclosure with battery under the PCB](../case-revisions/enclosure-033A-stacked-22/battery-stack.png)

## Working with the archive

- Open the relevant `.kicad_pro` in KiCad. Keep the project-local symbol, footprint and design-rule files beside it.
- Open an enclosure's `.scad` in OpenSCAD to edit dimensions. Use the part selector to export the base, lid or cap, or use the supplied STLs and 3MF.
- Treat archived Gerbers as review artifacts. Confirm the footprint and fabrication status in the corresponding revision notes before use.
- This public archive includes technical revision files. It omits local caches, editor state, personal purchasing records and duplicate bundles.
