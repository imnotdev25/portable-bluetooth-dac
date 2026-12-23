# 60 × 40 mm flat-ESP candidate

Open [the KiCad project](portable-dac-a3.kicad_pro). This is the 60 × 40 mm revision, not the 60.6 mm predecessor. The closed rectangular Edge.Cuts toolpath runs from (50, 50) to (110, 90) mm. Its **centerline** defines the nominal finished outline; the plotted line thickness is not added to the board size. Allow for the fabricator’s tolerances in enclosure design.

The right edge and J3 moved left by 0.6 mm to keep the audio jack flush. The USB-C position, cell solder pads, UART header and flat ESP32 placement are unchanged. The nominal antenna tip remains 0.76 mm inside the bottom edge. See [the preceding revision’s notes](../flat-esp-inboard/README.md) for RF and battery qualification requirements.

Engineering candidate only. Verify the enclosure, actual component fit and remaining [DRC findings](routed-drc.json) before fabrication. Do not apply battery power before qualification.
