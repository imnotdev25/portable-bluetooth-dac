# Flat ESP32 and left-side UART header — engineering revision

Open `portable-dac-a3.kicad_pro` here, not the earlier `onboard-charger/` project. [Top 3D view](pcb-top.png) · [Board rule report](routed-drc.json).

U4 stays flat on the front. Its long axis now runs top-to-bottom along the left side, with the antenna projecting past the lower edge. Keep the cell, wiring and conductive enclosure parts away from the antenna. This rearranges the layout; it does not shrink the 60.6 × 40 mm board outline.

J4 is a top-entry male UART header with a vertical row in top view. Pin 1 is at (54.50, 54.50) mm; pins 2 and 3 progress toward the ESP. Pinout: **1 GND, 2 board TX, 3 board RX**. Use 3.3 V UART logic. J4 has no power pin.

The custom footprint uses the requested **2.54 mm** pitch (5.08 mm between pins 1 and 3). The shroud, drill and 3D body are provisional; the render uses a genuine 2.50 mm XH model as a visual proxy. Confirm the purchased header's drawing, latch orientation, wire exit and enclosure height. If buying genuine JST XH, use its 2.50 mm footprint instead.

The [onboard charger assembly restrictions](../onboard-charger/README.md) still apply. D1 is the red charge indicator and D2 the green standby indicator; cell leads solder at BT1. Charging is disabled by default. The board and render are not fabrication or RF sign-off.
