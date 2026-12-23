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
    "RUN_EN": "U8.2 U4.3 U6.5 R34.2",
    "UV_REF": "D9.2 R52.2 U7.4",
    "UV_SENSE": "R30.2 R31.1 R32.2 U7.3",
    "UV_OK": "U7.1 R32.1 R33.2",
    "BOOT": "R11.2 U4.25 SW3.1",
    "RESET_BUTTON": "U8.3 SW4.1",
    "PWR_PB": "U9.2 SW1.1",
    "PAIR": "U4.8 R12.2 SW5.1",
    "DAC_XSMT": "U4.9 U5.17 R13.1",
    "REG_EN": "Q2.3 R33.1 U3.6 U9.6",
    "OFF_TIME": "C44.1 U9.7",
    "SW_L1": "U3.4 L1.1",
    "SW_L2": "U3.2 L1.2",
    "VBUS": "D4.1 U1.4 R48.1",
    "CHG_EN": "R48.2 R47.1 U1.8",
    "PROG": "U1.2 R42.1",
    "USB_VBUS_RAW": "J6.A9 J6.B9 D4.2 Q2.1 Q3.1",
    "PWR_KILL": "Q3.3 U9.5 U9.8 R50.2",
    "CELL_POS": "BT1.1 U1.5 D6.2 R43.1",
    "CELL_NEG": "BT1.2 U2.6 Q1.2 Q1.3",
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
