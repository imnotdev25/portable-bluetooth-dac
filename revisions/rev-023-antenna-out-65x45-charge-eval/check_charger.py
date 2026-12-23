"""Check charging topology on the native KiCad-exported XML and saved PCB (KiCad 10)."""

import re
import subprocess
import tempfile
from pathlib import Path

from defusedxml import ElementTree as ET

here = Path(__file__).resolve().parent
project = here / "portable-dac-a3"
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "circuit.xml"
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            str(out),
            str(project.with_suffix(".kicad_sch")),
        ],
        check=True,
    )
    xml = ET.parse(out)

nodes = {
    (p.get("ref"), p.get("pin")): net.get("name")
    for net in xml.findall(".//nets/net")
    for p in net.findall("node")
}
# Explicitly reject reversed terminals, a shared CC resistor, and accidental raw GND returns.
expected = {
    "BT1": ["CELL_POS", "CELL_NEG"],
    "U1": ["GND", "PROG", "GND", "VBUS", "CELL_POS", "STDBY", "CHRG", "CHG_EN", "GND"],
    "U2": ["DIS_GATE", "PACK_CS", "CHG_GATE", None, "PROT_VCC", "CELL_NEG"],
    "Q1": [None, "CELL_NEG", "CELL_NEG", "DIS_GATE", "CHG_GATE", "GND", "GND", None],
    "R40": ["CC1", "GND"],
    "R41": ["CC2", "GND"],
    "R42": ["PROG", "GND"],
    "R43": ["CELL_POS", "PROT_VCC"],
    "R44": ["PACK_CS", "GND"],
    "R45": ["VBUS", "RED_A"],
    "R46": ["VBUS", "GRN_A"],
    "R47": ["CHG_EN", "GND"],
    "R48": ["VBUS", "CHG_EN"],
    "C40": ["VBUS", "GND"],
    "C41": ["CELL_POS", "GND"],
    "C42": ["PROT_VCC", "CELL_NEG"],
    "D1": ["CHRG", "RED_A"],
    "D2": ["STDBY", "GRN_A"],
    "D6": ["SYS", "CELL_POS"],
    "Q2": ["USB_VBUS_RAW", "GND", "REG_EN"],
    "Q3": ["USB_VBUS_RAW", "GND", "PWR_KILL"],
    "R51": ["USB_VBUS_RAW", "GND"],
    "D8": ["USB_VBUS_RAW", "GND"],
    "D4": ["VBUS", "USB_VBUS_RAW"],  # 1 = cathode, 2 = anode
}
checks = {(r, str(i)): n for r, ns in expected.items() for i, n in enumerate(ns, 1)}
checks.update(
    {
        ("J6", p): n
        for p, n in {
            "A5": "CC1",
            "B5": "CC2",
            "A9": "USB_VBUS_RAW",
            "B9": "USB_VBUS_RAW",
            "A12": "GND",
            "B12": "GND",
            "SH": "GND",
        }.items()
    }
)
assert {p for p,n in nodes.items() if n == '/USB_VBUS_RAW'} == {('J6', 'A9'), ('J6', 'B9'), ('D4', '2'), ('Q2','1'), ('Q3','1'), ('R51','1'), ('D8','1')}
board = project.with_suffix(".kicad_pcb").read_text()
seen = set()
for block in re.findall(r"(?ms)^\t\(footprint .*?^\t\)$", board):
    match = re.search(r'\(property "Reference" "([^"]+)"', block)
    assert match is not None
    ref = match[1]
    assert ref != "J5", "obsolete socket on PCB"
    if ref == "BT1":
        assert '(footprint "PortableDAC:Cell_Leads_P2mm"' in block
        assert '(model ' not in block
        assert all(f'(fp_text user "{label}"' in block for label in ("B+", "B-"))
        assert block.count('(drill 0.75)') == 2
        assert xml.find(".//components/comp[@ref='J5']") is None
    for pad in re.findall(r"(?ms)^\t\t\(pad .*?^\t\t\)", block):
        match = re.search(r'\(pad "([^"]*)"', pad)
        assert match is not None
        key = ref, match[1]
        net = re.search(r'\(net "([^"]+)"\)', pad)
        if net and net[1] == "/CELL_NEG":
            assert key in checks and checks[key] == "CELL_NEG", key
        if key not in checks:
            continue
        name = checks[key]
        assert net and net[1] == nodes[key], key
        assert (
            nodes[key] == "/" + name if name else nodes[key].startswith("unconnected-")
        ), key
        seen.add(key)
    values = {"R42": "10k 1%", "R47": "100k", "R48": "0R"}
    if ref in values:
        comp = xml.find(f".//components/comp[@ref='{ref}']")
        if (comp is None or comp.findtext('value') != values[ref]
            or comp.find("property[@name='dnp']") is not None
            or f'(property "Value" "{values[ref]}"' not in block
            or re.search(r'\(attr [^)]*\bdnp\b', block)):
            raise ValueError(f'{ref}: incorrect charge-evaluation value or DNP state')
assert seen == set(checks), set(checks) - seen
print(
    f"PASS: {len(seen)} charger-interface pin mappings, raw-cell return isolation and fitted charger-enable components (simulator evaluation)."
)
