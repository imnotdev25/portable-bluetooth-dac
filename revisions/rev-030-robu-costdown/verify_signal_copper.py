"""Run with KiCad's Python. Check actual copper overlap, not merely net names.

This checks signals routed with pads, tracks and vias. Zone connectivity must
also pass KiCad DRC. Duplicate contact numbers on the tactile switches model
internally common terminals, but do not bridge opposite sides of a switch.
"""

import sys
from collections import defaultdict
from importlib import import_module
from pathlib import Path

try:
    p = import_module("pcbnew")
except ModuleNotFoundError as exc:
    raise SystemExit("Run with KiCad's Python interpreter (pcbnew required).") from exc

BOARD = (
    Path(sys.argv[1])
    if len(sys.argv) == 2
    else Path(__file__).with_name("portable-dac-a3.kicad_pcb")
)
board = p.LoadBoard(str(BOARD))
for ref, signal in (("SW1", "/PWR_PB"), ("SW5", "/PAIR")):
    switch = board.FindFootprintByReference(ref)
    if switch is None or str(switch.GetFPID().GetLibItemName()) != "SW_PUSH_6mm_H5mm":
        raise SystemExit(f"{ref}: expected the shared 6 × 6 × 5 mm THT footprint")
    pads = list(switch.Pads())
    if (sorted(pad.GetNumber() for pad in pads) != ["1", "1", "2", "2"]
        or any(pad.GetAttribute() != p.PAD_ATTRIB_PTH
               or pad.GetDrillSize() != p.VECTOR2I(1100000, 1100000)
               or pad.GetNetname() != (signal if pad.GetNumber() == "1" else "/GND")
               for pad in pads)):
        raise SystemExit(f"{ref}: wrong switch pads, drill or contact assignment")
checks = {
    "DAC_LEFT": "U5.6 R17.1",
    "LP_LEFT": "R17.2 C16.1 C20.1",
    "AC_LEFT": "C20.2 R20.1",
    "AMP_LEFT": "R20.2 R22.1 R53.1",
    "SUM_L": "R53.2 R55.1 U6.13",
    "HP_LEFT": "U6.12 R55.2 D7.1 J3.2",
    "DAC_RIGHT": "U5.7 R18.1",
    "LP_RIGHT": "R18.2 C17.1 C21.1",
    "AC_RIGHT": "C21.2 R21.1",
    "AMP_RIGHT": "R21.2 R23.1 R54.1",
    "SUM_R": "R54.2 R56.1 U6.2",
    "HP_RIGHT": "U6.3 R56.2 D5.1 J3.3",
    "AMP_CPP": "U6.8 C24.1",
    "AMP_CPN": "U6.7 C24.2",
    "AMP_VSS": "U6.6 C25.1",
    "RUN_EN": "U8.2 U4.3 R34.2",
    "UV_REF": "D9.2 R52.2 U7.4",
    "UV_SENSE": "R30.2 R31.1 R32.2 U7.3",
    "UV_OK": "U7.1 R32.1 R33.2 R67.2",
    "BOOT": "R11.2 U4.25 SW3.1",
    "RESET_BUTTON": "U8.3 SW4.1",
    "PWR_PB": "U4.6 SW1.1 R50.2",
    "PAIR": "U4.8 R12.2 SW5.1",
    "DAC_XSMT": "U4.9 U5.17 R13.1 U6.5",
    "REG_EN": "Q2.3 R33.1 U3.5",
    "REG_FB": "U3.8 R65.2 R66.1",
    "MODE": "U3.6 R39.2",
    "V3V3": "R50.1 U4.2 R65.1 Q6.2 C47.1 R62.1",
    "SW_L1": "U3.3 L1.1",
    "SW_L2": "U3.2 L1.2",
    "VBUS": "D4.1 U1.4 R48.1",
    "CHG_EN": "R48.2 R47.1 U1.8",
    "PROG": "U1.2 R42.1",
    "USB_VBUS_RAW": "J6.A9 J6.B9 D4.2 Q2.1 D8.1 R51.1",
    "CELL_POS": "Q4.2 Q5.2 R61.2 C41.1 U1.5 D6.2 R43.1",
    "RAW_POS": "BT1.1 Q4.3 Q5.1 R61.1",
    "REV_GATE": "Q4.1 Q5.3 R58.1",
    "AUDIO_EN": "U4.37 R57.1 Q7.1",
    "AUDIO_GATE_N": "Q7.3 R63.1",
    "AUDIO_GATE": "R63.2 R62.2 C47.2 Q6.1",
    "AUDIO_3V3": "Q6.3 R64.1 U5.1 U5.8 U5.20 U6.9 C9.1 C10.1 C11.1 C12.1 C22.1 C23.1 C26.1",
    "TEMP": "U1.1 R59.2 R60.1",
    "NTC_LEAD": "R60.2 RT1.1",
    "CELL_NEG": "BT1.2 U2.6 Q1.2 Q1.3 R58.2",
    "DIS_GATE": "U2.1 Q1.4",
    "CHG_GATE": "U2.3 Q1.5",
}
by_net = defaultdict(list)
for obj in [*board.GetPads(), *board.GetTracks()]:
    by_net[obj.GetNetname()].append(obj)
errors = []
for net, spec in checks.items():
    items = by_net["/" + net]
    labels = defaultdict(list)
    edges = defaultdict(set)
    for idx, obj in enumerate(items):
        if isinstance(obj, p.PAD):
            labels[
                obj.GetParentFootprint().GetReference() + "." + obj.GetNumber()
            ].append(idx)
    for layer in (p.F_Cu, p.B_Cu):
        shapes = [
            (i, o.GetEffectiveShape(layer))
            for i, o in enumerate(items)
            if o.IsOnLayer(layer)
        ]
        for k, (i, shape) in enumerate(shapes):
            for j, other in shapes[:k]:
                if shape.Collide(other):
                    edges[i].add(j)
                    edges[j].add(i)
    pins = spec.split()
    seen = set(labels[pins[0]])
    todo = list(seen)
    while todo:
        new = edges[todo.pop()] - seen
        seen.update(new)
        todo.extend(new)
    missing = [pin for pin in pins if not seen.intersection(labels[pin])]
    if missing:
        errors.append(net + ": " + ", ".join(missing))
if errors:
    raise SystemExit("Copper continuity failed: " + "; ".join(errors))
print(
    f"PASS: {len(checks)} signal nets, including both complete audio chains, flash, power and L1."
)
