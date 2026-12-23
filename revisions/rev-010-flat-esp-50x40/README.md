# 50 × 40 mm two-sided DAC — engineering candidate

Open [the KiCad project](portable-dac-a3.kicad_pro). The rectangular Edge.Cuts toolpath is 50.000 × 40.000 mm, measured on the exported Gerber centerline. The previous [60 × 40 mm revision](../flat-esp-60x40/README.md) is unchanged. The board area drops from 2400 to 2000 mm².

**Placement.** Of the 73 placed footprints, 38 are on the front and 35 on the back, including the DNP enable link and direct battery pads. The ESP32 remains flat, with the nominal antenna tip 0.76 mm inside the bottom edge. Both copper layers still have the antenna exclusion area. J4 remains the left-side, provisional 2.54 mm UART header. J3 remains flush with the new right edge. USB-C, the onboard charging circuit and both status LEDs remain present.

- Front: the PCM5102A DAC (U5) has two same-face capacitor columns, C7/C8/C13/C14 and C9/C10/C15/C11/C12. The buck-boost converter U3 and the L1 study area stay on the front.
- Back: the headphone amplifier (U6) and its C22–C26 column, U7 and its nearby divider resistors, and the I²S series resistors use previously available bottom-side space. Audio signal, return, decoupling and charge-pump loop quality still need electrical review; grouping by column does not qualify a layout.

**Not a fabrication release.** The original schematic still lacks qualified board placements for L1, D5 and SW1/SW3/SW4/SW5; their assembly, accessibility and routing have not been proved to fit. Verify enclosure clearance on both faces, RF performance, the actual connector drawings, and the charger and cell restrictions in the [charger notes](../onboard-charger/README.md). Charging remains disabled by default.
