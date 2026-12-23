"""Generate the A3 early placement from the KiCad XML netlist and footprint libraries."""
import argparse
import math
from importlib import import_module
from pathlib import Path
from xml.etree import ElementTree

try:
    sx = import_module("sexpdata")
except ModuleNotFoundError as exc:
    raise SystemExit("Install the placement generator dependency: pip install sexpdata==1.0.2") from exc

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("netlist", type=Path)
parser.add_argument("footprint_library", type=Path)
args = parser.parse_args()
xml = ElementTree.parse(args.netlist)
sym = sx.Symbol


def forms(form, tag):
    return [child for child in form if isinstance(child, list) and str(child[0]) == tag]


def put(form, tag, *values):
    form[:] = [child for child in form if not (isinstance(child, list) and str(child[0]) == tag)]
    form.append([sym(tag), *values])


def footprint_path(identifier):
    library, name = identifier.split(":")
    folder = HERE if library == "PortableDAC" else args.footprint_library
    return folder / f"{library}.pretty" / f"{name}.kicad_mod"


components = {c.get("ref"): c for c in xml.findall(".//components/comp")}
nets = {}
pin_nets = {}
for n in xml.findall(".//nets/net"):
    name = n.attrib["name"]
    if name.startswith("unconnected-"):
        continue
    code = int(n.attrib["code"])
    nets[name] = code
    for pin in n.findall("node"):
        pin_nets[pin.get("ref"), pin.get("pin")] = (code, name)

board = sx.loads("""(kicad_pcb (version 20240108) (generator "portable_dac_placement")
 (general (thickness 1.6))
 (paper "A4")
 (title_block (title "Portable Bluetooth DAC A3 - preliminary placement") (rev "A3"))
 (layers (0 "F.Cu" signal) 
         (31 "B.Cu" signal) (37 "F.SilkS" user "F.Silkscreen")
         (36 "B.SilkS" user "B.Silkscreen") (40 "Dwgs.User" user "User.Drawings")
         (44 "Edge.Cuts" user) (46 "B.CrtYd" user) (47 "F.CrtYd" user)
         (48 "B.Fab" user) (49 "F.Fab" user))
 (setup (pad_to_mask_clearance 0)))""")
board.extend([sym("net"), code, name] for name, code in nets.items())

def rect(x1, y1, x2, y2, layer):
    board.append(sx.loads(f'(gr_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.1) (type default)) (fill none) (layer "{layer}"))'))


def note(text, x, y):
    board.append(sx.loads(f'(gr_text "{text}" (at {x} {y}) (layer "Dwgs.User") (effects (font (size 0.75 0.75) (thickness 0.12))))'))


rect(50, 50, 110.6, 90, "Edge.Cuts")
rect(50, 59, 64, 80, "Dwgs.User")
note("U4 antenna and edge clearance", 59, 57)
rect(100, 82, 110, 89, "Dwgs.User")
note("J3 PJ-205 / 2.5 mm TRS", 102, 91)
note("J5 protected power from off-board module", 99, 49)
rect(100, 72, 109, 79, "Dwgs.User")
note("Power / pair access", 104.5, 73)
rect(77.6, 63.3, 81, 66.7, "Dwgs.User")
note("L1 land pattern pending", 78, 62.5)

positions = {
    "U4": (59.5, 70, 90), "U3": (83, 65, 0), "U7": (90, 65, 0),
    "U8": (90, 70, 0), "U5": (86, 79, 0), "U6": (93.45, 82.5, 0), "J3": (108.6, 82.5, 180), "J4": (71.5, 87, 180), "J5": (103, 54, 180), "D6": (96, 55, 0),
    "C30": (83, 68.4, -90), "C31": (86.7, 65, 90), "C32": (83, 61.8, 90),
    "C33": (86.5, 61.8, 90), "R39": (86.5, 67.5, 0),
}
candidates = {"U6": "Package_DFN_QFN:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm"}

def row(refs, x, y, pitch=3.5):
    for i, ref in enumerate(refs.split()):
        positions[ref] = (x+i*pitch, y, 0)


row("C5 C6 R11", 72.6, 66)
row("R12", 75, 68.8)
row("R13 R14 R15 R16", 72, 71.5)
row("R24", 75, 77)
row("R30 R31 R32 R33 C34", 91, 60.5, 3.3)
row("R34 C35", 94, 71)
row("C7 C8 C9 C10 C11 C12", 77, 74, 3.7)
row("C13 C14 C15 R17", 77, 84.5, 3.4)
row("R18", 89, 84.8)

row("C16 C17 C20 C21 R20 R21", 77, 87, 3.7)
row("R22 R23", 93, 78, 3.5)
row("C22", 100.0, 73.5)
row("C23", 95.8, 88.4)
row("C24 C25", 102.5, 70, 3.4)
row("C26", 96, 76.3)

# Move small bias/passive parts onto the back. Keep converter, DAC and RF
# bypass parts on the front beside their active devices.
back_refs = {"R11", "R12", "R13", "R18", "R21", "R22", "R23", "R30", "R31", "R32", "R33", "R34"}
positions.update({
    "R11": (74, 66, 0), "R12": (74, 68.8, 0), "R13": (74, 71.5, 0),
    "R22": (95.5, 82.4, 0), "R23": (96, 84.8, 0),
    "R30": (99, 64.5, 0), "R31": (103, 64.5, 0),
    "R32": (99, 68, 0), "R33": (103, 68, 0), "R34": (97, 73, 0),
})


def flip_footprint(form):
    tag = str(form[0])
    if tag in {"at", "start", "mid", "end", "center", "xy"}:
        form[2] = -form[2]
        if tag == "at" and len(form) > 3 and isinstance(form[3], (int, float)):
            form[3] = -form[3]
    elif tag in {"layer", "layers"}:
        for i, name in enumerate(form[1:], start=1):
            if isinstance(name, str) and name.startswith("F."):
                form[i] = "B." + name[2:]
    elif tag == "effects":
        justification = next(iter(forms(form, "justify")), None)
        if justification is None:
            form.append([sym("justify"), sym("mirror")])
        elif sym("mirror") not in justification:
            justification.append(sym("mirror"))
    for item in form:
        if isinstance(item, list):
            flip_footprint(item)


pads = {}
for ref, (x, y, rotation) in positions.items():
    comp = components[ref]
    ident = candidates.get(ref) or comp.findtext("footprint")
    if not ident:
        raise ValueError(f"{ref} is placed without a named footprint")
    fp = sx.loads(footprint_path(ident).read_text())
    fp[1] = ident
    fp[:] = [v for v in fp if not (isinstance(v, list) and str(v[0]) in {"version", "generator", "generator_version", "model"})]
    if ref in back_refs:
        flip_footprint(fp)
    put(fp, "at", x, y, rotation)
    sheet = comp.find('sheetpath')
    stamp = comp.findtext('tstamps')
    if sheet is None or not stamp:
        raise ValueError(f"{ref} has no schematic sheet path or timestamp")
    put(fp, "path", f"{sheet.attrib['tstamps']}{stamp}")
    for prop in forms(fp, "property"):
        if prop[1] == "Reference":
            prop[2] = ref
        if prop[1] == "Value":
            prop[2] = comp.findtext("value")
    for pad in forms(fp, "pad"):
        if (ref, pad[1]) in pin_nets:
            put(pad, "net", *pin_nets[ref, pad[1]])
        if pad[1] and forms(pad, "at"):
            px, py = forms(pad, "at")[0][1:3]
            theta = math.radians(rotation)
            pads[ref,pad[1]] = (round(x+px*math.cos(theta)+py*math.sin(theta), 4),
                                 round(y-px*math.sin(theta)+py*math.cos(theta), 4))
    for zone in forms(fp, "zone"):
        for layers in forms(zone, "layers"):
            layers[:] = [layers[0], "F.Cu", "B.Cu"]
    board.append(fp)


def segments(path, code, width, layer):
    for (x1,y1), (x2,y2) in zip(path, path[1:]):
        board.append(sx.loads(
            f'(segment (start {x1} {y1}) (end {x2} {y2}) (width {width}) (layer "{layer}") (net {code}))'))


def route(ref_a, pin_a, ref_b, pin_b, *waypoints, width=0.25):
    code, name = pin_nets[ref_a, pin_a]
    assert (code, name) == pin_nets[ref_b, pin_b]
    segments([pads[ref_a,pin_a], *waypoints, pads[ref_b,pin_b]], code, width, "F.Cu")


def via(at, code):
    x,y = at
    board.append(sx.loads(f'(via (at {x} {y}) (size 0.75) (drill 0.3) (layers "F.Cu" "B.Cu") (net {code}))'))


# Short candidate converter traces. Switch nodes wait for the verified L1 land pattern.
route("U3", "1", "C32", "1", (81.85, 63.35), (82.45, 62.75))
route("U3", "10", "C32", "1", (84.15, 63.2), (83.75, 62.8), (83.05, 62.8), width=0.25)
route("C32", "1", "C33", "1", (83.7, 62.95), (85.8, 62.95))
route("U3", "5", "C30", "1", (81.85, 66.35), (82.55, 67.45))
route("U3", "8", "C31", "1", (85.3, 65), (86.2, 65.95))
# Carry the protected module output through D6 to the regulator and return.
route("J5", "1", "D6", "2", (103, 56.7), (101.7, 58), (99.3, 58),
      (98.1, 56.8), (98.1, 55.6), width=0.5)
sys = pin_nets["D6", "1"][0]
gnd = pin_nets["J5", "2"][0]
source_via = (93.1,55)
input_via = (84.3,67.45)
return_via = (83,70.3)
for location, net in ((source_via,sys),(input_via,sys),(return_via,gnd)):
    via(location,net)
segments([pads["D6","1"], source_via],sys,0.5,"F.Cu")
segments([source_via,(92.1,56),(92.1,59.7),(84.35,67.45),input_via],sys,0.5,"B.Cu")
segments([input_via,pads["C30","1"]],sys,0.5,"F.Cu")
segments([pads["J5","2"],(101,57),(87.7,70.3),return_via],gnd,0.5,"B.Cu")
segments([return_via,pads["C30","2"]],gnd,0.5,"F.Cu")

# Audio fanout to the JBL drawing. Confirm pin 2/3 channel order on the sample.
def jack_signal(amp_pin, jack_pin, start_via, end_via, *back_path):
    net = pin_nets["J3",jack_pin][0]
    assert pin_nets["U6",amp_pin][0] == net
    via(start_via,net)
    via(end_via,net)
    segments([pads["U6",amp_pin],start_via],net,0.25,"F.Cu")
    segments([start_via,*back_path,end_via],net,0.25,"B.Cu")
    segments([end_via,pads["J3",jack_pin]],net,0.25,"F.Cu")


jack_signal("16","2",(92.7,80.05),(101.1,85.25),(98.4,80.05),(98.4,84.8),(100.65,84.8))
jack_signal("5","3",(92.7,85.35),(101.1,75.5),(91.85,84.5),(91.85,76.0),(92.35,75.5))
jack_signal("2","1",(90.9,82.25),(107.15,87.35),(90.9,88.85),(105.65,88.85))
board_path = HERE / "portable-dac-a3.kicad_pcb"
board_path.write_text(sx.dumps(board) + "\n")
print(f"Placed {len(positions) - len(back_refs)} front and {len(back_refs)} back footprints.")
