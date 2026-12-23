#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
"""Update Revision 030 PCB from Revision 029 for Robu.in substitutions.

Mechanical / footprint / layout changes:
- L1: SWPA8040S -> SWPA6045S at (75.30, 65.00), rot 90
- U3: Texas_DRC0010J -> SOT-583-8 (TPS631000DRLR) at (80.50, 64.80), rot 0
- C32, C33: Values updated to "22u X7R 10V"
- C30, C31: Retained at Rev 029 positions (82.30, 68.55) and (86.70, 65.00)
- R65 (560k 1%), R66 (100k 1%): placed on F.Cu right of U3 for FB divider
- U7: Value updated to "LMV331ILT", R67 (100k) open-drain pull-up added on B.Cu
- U10 removed; replaced on B.Cu with Q6 (AO3401A), Q7 (2N7002), R62, R63, C47, R64
- Syncs Robu_SKU, Robu_Stock, Robu_Unit_INR, Robu_URL properties to PCB footprints
"""

from __future__ import annotations

import math
import re
import shutil
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
REV29 = ROOT.parent / "rev-029-power"
STEM = "portable-dac-a3"

KICAD_FP_DIR = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_rev030 import ROBU_CATALOG


def parse_sch_uuids(sch_path: Path) -> dict[str, str]:
    text = sch_path.read_text()
    uuids: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("(symbol (lib_id "):
            mu = re.search(r'\(uuid "([^"]+)"\)', line)
            mr = re.search(r'\(property "Reference" "([^"]+)"', line)
            if mu and mr:
                uuids[mr.group(1)] = mu.group(1)
    return uuids


def mm_pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def ensure_net(board: pcbnew.BOARD, name: str) -> pcbnew.NETINFO_ITEM:
    net = board.FindNet(name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
    return net


def load_fp(pretty_dir: str, fp_name: str) -> pcbnew.FOOTPRINT:
    fp = pcbnew.FootprintLoad(str(KICAD_FP_DIR / f"{pretty_dir}.pretty"), fp_name)
    if fp is None:
        raise RuntimeError(f"Failed to load footprint {pretty_dir}:{fp_name}")
    fp.SetFPID(pcbnew.LIB_ID(pretty_dir, fp_name))
    return fp


def configure_fp(
    board: pcbnew.BOARD,
    fp: pcbnew.FOOTPRINT,
    ref: str,
    val: str,
    x: float,
    y: float,
    rot: float,
    back: bool,
    sch_uuid: str,
    pad_nets: dict[str, str],
) -> None:
    if fp.GetBoard() is None:
        board.Add(fp)
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.Reference().SetTextHeight(pcbnew.FromMM(0.8))
    fp.Reference().SetTextWidth(pcbnew.FromMM(0.8))
    fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
    fp.Value().SetTextHeight(pcbnew.FromMM(0.8))
    fp.Value().SetTextWidth(pcbnew.FromMM(0.8))
    fp.Value().SetTextThickness(pcbnew.FromMM(0.12))
    fp.SetPosition(mm_pt(x, y))
    if back and fp.GetLayer() != pcbnew.B_Cu:
        fp.Flip(fp.GetPosition(), True)
    elif not back and fp.GetLayer() != pcbnew.F_Cu:
        fp.Flip(fp.GetPosition(), True)
    fp.SetOrientationDegrees(rot)
    if sch_uuid:
        fp.SetPath(pcbnew.KIID_PATH(f"/{sch_uuid}"))
    for p in fp.Pads():
        num = p.GetNumber()
        if num in pad_nets:
            p.SetNet(ensure_net(board, pad_nets[num]))


def set_robu_fields(fp: pcbnew.FOOTPRINT, ref: str) -> None:
    if ref not in ROBU_CATALOG:
        return
    sku, stock, inr, url = ROBU_CATALOG[ref]
    fields = {
        "Robu_SKU": sku,
        "Robu_Stock": stock,
        "Robu_Unit_INR": inr,
        "Robu_URL": url,
    }
    for fname, fval in fields.items():
        fp.SetField(fname, fval)
        for fld in fp.GetFields():
            if fld.GetName() == fname:
                fld.SetVisible(False)
                fld.SetTextHeight(pcbnew.FromMM(0.8))
                fld.SetTextWidth(pcbnew.FromMM(0.8))
                fld.SetTextThickness(pcbnew.FromMM(0.12))


def add_seg(
    board: pcbnew.BOARD,
    layer: int,
    width_mm: float,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    net_name: str,
) -> None:
    if math.hypot(x2 - x1, y2 - y1) < 1e-4:
        return
    tr = pcbnew.PCB_TRACK(board)
    tr.SetLayer(layer)
    tr.SetWidth(pcbnew.FromMM(width_mm))
    tr.SetStart(mm_pt(x1, y1))
    tr.SetEnd(mm_pt(x2, y2))
    tr.SetNet(ensure_net(board, net_name))
    board.Add(tr)


def add_poly(
    board: pcbnew.BOARD,
    layer: int,
    width_mm: float,
    pts: list[tuple[float, float]],
    net_name: str,
) -> None:
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        add_seg(board, layer, width_mm, x1, y1, x2, y2, net_name)


def add_via(
    board: pcbnew.BOARD,
    x: float,
    y: float,
    net_name: str,
    diam_mm: float = 0.55,
    drill_mm: float = 0.30,
) -> None:
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(mm_pt(x, y))
    v.SetWidth(pcbnew.FromMM(diam_mm))
    v.SetDrill(pcbnew.FromMM(drill_mm))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(ensure_net(board, net_name))
    board.Add(v)


def near_any(pt: tuple[float, float], targets: list[tuple[float, float]], tol: float = 0.08) -> bool:
    return any(math.hypot(pt[0] - tx, pt[1] - ty) <= tol for tx, ty in targets)


def in_box(x: float, y: float, x1: float, y1: float, x2: float, y2: float) -> bool:
    return x1 <= x <= x2 and y1 <= y <= y2


def pad_xy(fp: pcbnew.FOOTPRINT, pnum: int | str) -> tuple[float, float]:
    pos = fp.FindPadByNumber(str(pnum)).GetPosition()
    return (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))


def main() -> None:
    pcb_path = ROOT / f"{STEM}.kicad_pcb"
    shutil.copy2(REV29 / f"{STEM}.kicad_pcb", pcb_path)

    txt = pcb_path.read_text()
    txt = txt.replace('(rev "029")', '(rev "030")', 1)
    pcb_path.write_text(txt)

    sch_uuids = parse_sch_uuids(ROOT / f"{STEM}.kicad_sch")
    board = pcbnew.LoadBoard(str(pcb_path))

    for n in ("/REG_FB", "/AUDIO_GATE", "/AUDIO_GATE_N"):
        ensure_net(board, n)

    # Prune ONLY tracks/vias connected to replaced U3, L1, U10 pads + relocated vias
    to_remove = []
    for t in board.GetTracks():
        net = t.GetNetname()
        if isinstance(t, pcbnew.PCB_VIA):
            p = t.GetPosition()
            vx, vy = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
            if near_any((vx, vy), [(84.60, 66.49), (82.97, 66.50)]):
                to_remove.append(t)
            continue

        lay = t.GetLayer()
        s, e = t.GetStart(), t.GetEnd()
        sx, sy = pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)
        ex, ey = pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)

        if net in ("/SW_L1", "/SW_L2"):
            to_remove.append(t)
            continue

        if lay == pcbnew.F_Cu:
            if net == "/GND" and (
                in_box(sx, sy, 81.7, 64.4, 86.5, 66.6) and in_box(ex, ey, 81.7, 64.4, 86.5, 66.6)
            ):
                to_remove.append(t)
                continue
            if net == "/SYS" and (
                (near_any((sx, sy), [(81.80, 66.00), (84.60, 65.00), (85.92, 65.00)]) or
                 near_any((ex, ey), [(81.80, 66.00), (84.60, 65.00), (85.92, 65.00)]))
                and max(sx, ex) <= 86.75
            ):
                to_remove.append(t)
                continue
            if net == "/V3V3" and (
                in_box(sx, sy, 81.5, 62.3, 86.3, 64.2) and in_box(ex, ey, 81.5, 62.3, 86.3, 64.2)
            ):
                to_remove.append(t)
                continue
            if net == "/REG_EN" and min(sx, ex) >= 84.5 and min(sy, ey) >= 65.8:
                to_remove.append(t)
                continue
            if net == "/MODE":
                to_remove.append(t)
                continue

        elif lay == pcbnew.B_Cu:
            if net == "/REG_EN" and (near_any((sx, sy), [(84.60, 66.49)]) or near_any((ex, ey), [(84.60, 66.49)])):
                to_remove.append(t)
                continue
            if net == "/UV_OK" and (
                near_any((sx, sy), [(82.48, 68.94), (85.69, 68.94)]) or
                near_any((ex, ey), [(82.48, 68.94), (85.69, 68.94)])
            ):
                to_remove.append(t)
                continue
            if net == "/AUDIO_3V3" and max(sx, ex) <= 80.55 and min(sy, ey) >= 72.0:
                to_remove.append(t)
                continue
            if net == "/AUDIO_EN" and (
                in_box(sx, sy, 68.8, 71.7, 77.5, 75.5) or in_box(ex, ey, 68.8, 71.7, 77.5, 75.5)
            ):
                to_remove.append(t)
                continue
            if net == "/V3V3" and (
                near_any((sx, sy), [(76.96, 75.85), (76.37, 75.85), (76.03, 75.51)]) or
                near_any((ex, ey), [(76.96, 75.85), (76.37, 75.85), (76.03, 75.51)])
            ):
                to_remove.append(t)
                continue
            if net == "/GND" and (
                near_any((sx, sy), [(77.44, 75.20), (77.80, 74.84), (77.80, 75.56), (76.96, 75.20), (76.56, 76.34), (77.54, 76.34), (76.10, 76.80), (82.97, 66.50)]) or
                near_any((ex, ey), [(77.44, 75.20), (77.80, 74.84), (77.80, 75.56), (76.96, 75.20), (76.56, 76.34), (77.54, 76.34), (76.10, 76.80), (82.97, 66.50)])
            ):
                to_remove.append(t)
                continue
            if net == "/SYS" and (
                near_any((sx, sy), [(81.14, 65.64), (81.21, 65.71)]) or
                near_any((ex, ey), [(81.14, 65.64), (81.21, 65.71)])
            ):
                to_remove.append(t)
                continue

    seen = set()
    for t in to_remove:
        tid = t.m_Uuid.AsString()
        if tid not in seen:
            seen.add(tid)
            board.Remove(t)

    # Remove replaced footprints
    for ref in ("U3", "L1", "U10"):
        fp = board.FindFootprintByReference(ref)
        if fp is not None:
            board.Remove(fp)

    # Update retained part values
    board.FindFootprintByReference("C32").SetValue("22u X7R 10V")
    board.FindFootprintByReference("C33").SetValue("22u X7R 10V")
    board.FindFootprintByReference("U7").SetValue("LMV331ILT")

    # Add L1 = SWPA6045S1R0NT at (74.80, 65.00) rot 90
    l1 = load_fp("Inductor_SMD", "L_Sunlord_SWPA6045S")
    configure_fp(
        board, l1, "L1", "SWPA6045S1R0NT",
        74.80, 65.00, 90.0, False, sch_uuids.get("L1", ""),
        {"1": "/SW_L1", "2": "/SW_L2"},
    )

    # Add U3 = TPS631000DRLR at (79.70, 64.50) rot 0
    u3 = load_fp("Package_TO_SOT_SMD", "SOT-583-8")
    configure_fp(
        board, u3, "U3", "TPS631000DRLR",
        79.70, 64.50, 0.0, False, sch_uuids.get("U3", ""),
        {
            "1": "/V3V3",
            "2": "/SW_L2",
            "3": "/SW_L1",
            "4": "/SYS",
            "5": "/REG_EN",
            "6": "/MODE",
            "7": "/GND",
            "8": "/REG_FB",
        },
    )

    # Add R65 (560k 1%) and R66 (100k 1%) horizontal right of U3 (courtyard >= 63.22 > C32 63.17)
    r65 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r65, "R65", "560k 1%",
        85.02, 65.58, -90.0, False, sch_uuids.get("R65", ""),
        {"1": "/V3V3", "2": "/REG_FB"},
    )

    r66 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r66, "R66", "100k 1%",
        83.38, 64.95, -90.0, False, sch_uuids.get("R66", ""),
        {"1": "/REG_FB", "2": "/GND"},
    )

    # Add R67 (100k) on B.Cu below R33 (UV_OK pull-up to SYS)
    r67 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r67, "R67", "100k",
        83.60, 69.60, 180.0, True, sch_uuids.get("R67", ""),
        {"1": "/SYS", "2": "/UV_OK"},
    )

    # Add discrete AUDIO_3V3 switch: Q6 at U10's spot, Q7/R63/R62/C47, R64 on F.Cu right below C9
    q6 = load_fp("Package_TO_SOT_SMD", "SOT-23")
    configure_fp(
        board, q6, "Q6", "AO3401A",
        77.80, 75.10, 0.0, True, sch_uuids.get("Q6", ""),
        {"1": "/AUDIO_GATE", "2": "/V3V3", "3": "/AUDIO_3V3"},
    )

    q7 = load_fp("Package_TO_SOT_SMD", "SOT-23")
    configure_fp(
        board, q7, "Q7", "2N7002",
        66.50, 80.90, 0.0, True, sch_uuids.get("Q7", ""),
        {"1": "/AUDIO_EN", "2": "/GND", "3": "/AUDIO_GATE_N"},
    )

    r63 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r63, "R63", "10k",
        63.20, 80.90, -90.0, True, sch_uuids.get("R63", ""),
        {"1": "/AUDIO_GATE_N", "2": "/AUDIO_GATE"},
    )

    r62 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r62, "R62", "100k",
        61.20, 80.90, -90.0, True, sch_uuids.get("R62", ""),
        {"1": "/V3V3", "2": "/AUDIO_GATE"},
    )

    c47 = load_fp("Capacitor_SMD", "C_0603_1608Metric")
    configure_fp(
        board, c47, "C47", "100n",
        59.20, 80.90, -90.0, True, sch_uuids.get("C47", ""),
        {"1": "/V3V3", "2": "/AUDIO_GATE"},
    )

    r64 = load_fp("Resistor_SMD", "R_0603_1608Metric")
    configure_fp(
        board, r64, "R64", "10k",
        73.30, 80.35, 180.0, False, sch_uuids.get("R64", ""),
        {"1": "/AUDIO_3V3", "2": "/GND"},
    )

    # Also push Datasheet onto L1 so schematic parity matches
    ds_l1 = ROBU_CATALOG["L1"][3]
    l1_fp = board.FindFootprintByReference("L1")
    l1_fp.SetField("Datasheet", ds_l1)
    for fld in l1_fp.GetFields():
        if fld.GetName() == "Datasheet":
            fld.SetVisible(False)
            fld.SetTextHeight(pcbnew.FromMM(0.8))
            fld.SetTextWidth(pcbnew.FromMM(0.8))
            fld.SetTextThickness(pcbnew.FromMM(0.12))
    for fp in board.GetFootprints():
        set_robu_fields(fp, fp.GetReference())

    # ===== ROUTE =====
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    u3_1, u3_2, u3_3, u3_4 = pad_xy(u3, 1), pad_xy(u3, 2), pad_xy(u3, 3), pad_xy(u3, 4)
    u3_5, u3_6, u3_7, u3_8 = pad_xy(u3, 5), pad_xy(u3, 6), pad_xy(u3, 7), pad_xy(u3, 8)
    l1_1, l1_2 = pad_xy(l1, 1), pad_xy(l1, 2)
    r65_1, r65_2 = pad_xy(r65, 1), pad_xy(r65, 2)
    r66_1, r66_2 = pad_xy(r66, 1), pad_xy(r66, 2)
    r67_1, r67_2 = pad_xy(r67, 1), pad_xy(r67, 2)

    # -- U3 <-> L1 switching nodes with 0.22 mm radial neck fan-out --
    add_poly(board, F, 0.22, [u3_2, (u3_2[0] - 0.85, u3_2[1]), (77.45, 63.60)], "/SW_L2")
    add_poly(board, F, 0.45, [(77.45, 63.60), (76.60, 62.75), l1_2], "/SW_L2")

    add_poly(board, F, 0.22, [u3_3, (u3_3[0] - 0.85, u3_3[1]), (77.45, 65.45)], "/SW_L1")
    add_poly(board, F, 0.45, [(77.45, 65.45), (75.65, 67.25), l1_1], "/SW_L1")

    # -- U3.1 /V3V3 -> C32.1 (83.15, 62.40) -> C33.1 (86.60, 62.50) -> R65.1 --
    add_poly(board, F, 0.22, [u3_1, (u3_1[0], 63.10)], "/V3V3")
    add_poly(board, F, 0.35, [(u3_1[0], 63.10), (79.96, 62.10), (81.65, 62.10), (82.85, 62.10), (83.15, 62.40)], "/V3V3")
    add_poly(board, F, 0.35, [(83.15, 62.40), (83.24, 62.40), (86.10, 62.50), (86.60, 62.50)], "/V3V3")
    add_poly(board, F, 0.25, [r65_1, (r65_1[0], 62.47)], "/V3V3")

    # -- U3.4 /SYS -> C30.1 (82.30, 67.60) --
    add_poly(board, F, 0.22, [u3_4, (u3_4[0], 66.45)], "/SYS")
    add_poly(board, F, 0.35, [(u3_4[0], 66.45), (80.11, 67.60), (82.30, 67.60)], "/SYS")

    # -- U3.8 /REG_FB -> R66.1 (top) -> channel x=84.20 -> R65.2 (bottom) --
    add_poly(board, F, 0.20, [u3_8, (80.80, 63.39), (82.56, 63.39), r66_1, (84.20, r66_1[1]), (84.20, r65_2[1]), r65_2], "/REG_FB")

    # -- U3.7 /GND -> via (82.43, 64.96) -> B.Cu (82.97, 64.42) -> (82.97, 62.50); tie F.Cu GND island to B.Cu C34.2 main GND via (80.70, 66.75) --
    add_poly(board, F, 0.20, [u3_7, (81.80, u3_7[1]), (82.43, 64.88), (82.43, 64.96), (82.43, 65.40), (82.80, r66_2[1]), r66_2], "/GND")
    add_via(board, 82.43, 64.96, "/GND")
    add_poly(board, B, 0.20, [(82.43, 64.96), (82.97, 64.42), (82.97, 62.50)], "/GND")
    add_via(board, 80.70, 66.75, "/GND")
    add_poly(board, B, 0.25, [(80.70, 66.75), (80.78, 67.70)], "/GND")

    # -- U3.6 /MODE -> F.Cu below VIA /GND & R65.2 -> y=67.13 -> R39.2 (87.28, 68.35) --
    add_poly(board, F, 0.20, [u3_6, (80.85, u3_6[1]), (82.40, 66.05), (83.48, 67.13), (86.45, 67.13), (87.28, 67.96), (87.28, 68.35)], "/MODE")

    # -- U3.5 /REG_EN -> via (81.65, 66.30) -> B.Cu R33.1 (83.88, 67.00); B.Cu /SYS shifted north-left around VIA /GND (80.70, 66.75) --
    add_poly(board, F, 0.20, [u3_5, (80.80, u3_5[1]), (81.25, 65.70), (81.25, 66.30), (81.65, 66.30)], "/REG_EN")
    add_via(board, 81.65, 66.30, "/REG_EN")
    add_poly(board, B, 0.20, [(81.65, 66.30), (82.55, 66.30), (83.88, 67.00), (84.09, 67.00), (84.93, 66.15)], "/REG_EN")
    add_poly(board, B, 0.35, [(81.14, 64.95), (80.05, 66.04), (79.22, 66.87), (79.22, 67.70)], "/SYS")
    add_via(board, 79.55, 67.04, "/SYS")
    add_poly(board, B, 0.35, [(79.55, 67.04), (79.22, 67.70)], "/SYS")

    # -- R67 (/SYS <-> /UV_OK) on B.Cu --
    add_poly(board, B, 0.20, [(83.51, 67.94), (84.42, 68.85), r67_1], "/SYS")
    add_poly(board, B, 0.20, [(87.75, 66.89), (86.20, 68.44), (86.20, 70.65), (83.82, 70.65), (82.78, 69.60)], "/UV_OK")
    add_poly(board, B, 0.20, [r67_2, (82.00, 69.60), (79.59, 71.83)], "/UV_OK")

    # -- Q6, Q7, R63, R62, C47 (B.Cu) + R64 (F.Cu below C9) --
    q6_1, q6_2, q6_3 = pad_xy(q6, 1), pad_xy(q6, 2), pad_xy(q6, 3)
    q7_1, q7_2, q7_3 = pad_xy(q7, 1), pad_xy(q7, 2), pad_xy(q7, 3)
    r63_1, r63_2 = pad_xy(r63, 1), pad_xy(r63, 2)
    r62_1, r62_2 = pad_xy(r62, 1), pad_xy(r62, 2)
    c47_1, c47_2 = pad_xy(c47, 1), pad_xy(c47, 2)
    r64_1, r64_2 = pad_xy(r64, 1), pad_xy(r64, 2)

    # /V3V3 on B.Cu: reconnect (76.03, 72.94) -> (74.50, 74.47) -> Q6.2 (76.86, 74.15) & (74.16, 75.51), plus C5.2 -> y=78.55 -> C47.1/R62.1
    add_poly(board, B, 0.35, [(76.03, 72.94), (74.50, 74.47), (74.16, 74.81), (74.16, 75.51)], "/V3V3")
    add_poly(board, B, 0.35, [(74.50, 74.47), (76.50, 74.47), q6_2], "/V3V3")
    add_poly(board, B, 0.20, [(67.45, 77.30), (67.45, 78.55), (59.20, 78.55), c47_1], "/V3V3")
    add_poly(board, B, 0.20, [c47_1, r62_1], "/V3V3")

    # /AUDIO_EN on F.Cu at y=81.15 -> via (65.56, 81.15) -> B.Cu Q7.1; restore R57.1 cleanly
    add_poly(board, F, 0.20, [(52.70, 80.74), (53.11, 81.15), (65.56, 81.15)], "/AUDIO_EN")
    add_via(board, 65.56, 81.15, "/AUDIO_EN")
    add_poly(board, B, 0.20, [(65.56, 81.15), q7_1], "/AUDIO_EN")
    add_poly(board, B, 0.20, [(68.97, 70.97), (69.30, 71.30), (69.30, 72.92), (71.55, 75.17), (72.58, 75.17), (72.58, 76.80)], "/AUDIO_EN")

    # /AUDIO_GATE: B.Cu step to y=82.65 under Q7.1 -> via (72.90, 82.65) -> F.Cu jump over DAC_XSMT to via (74.90, 82.00) -> B.Cu -> Q6.1
    add_poly(board, B, 0.20, [c47_2, r62_2, r63_2, (63.20, 82.25), (63.60, 82.65), (72.90, 82.65)], "/AUDIO_GATE")
    add_via(board, 72.90, 82.65, "/AUDIO_GATE")
    add_poly(board, F, 0.20, [(72.90, 82.65), (74.90, 82.65), (74.90, 82.00)], "/AUDIO_GATE")
    add_via(board, 74.90, 82.00, "/AUDIO_GATE")
    add_poly(board, B, 0.20, [(74.90, 82.00), (75.25, 81.65), (75.25, q6_1[1]), q6_1], "/AUDIO_GATE")

    # /AUDIO_GATE_N: R63.1 -> y=79.15 -> Q7.3
    add_poly(board, B, 0.20, [r63_1, (63.20, 79.15), (67.44, 79.15), q7_3], "/AUDIO_GATE_N")

    # Q7.2 /GND -> via (64.55, 80.20); R57.2 GND via at (72.80, 79.55) -> F /GND (72.12, 79.55); D9.1 GND via (76.85, 81.90)
    add_poly(board, B, 0.25, [q7_2, (64.55, q7_2[1]), (64.55, 80.20)], "/GND")
    add_via(board, 64.55, 80.20, "/GND")
    add_poly(board, B, 0.20, [(74.22, 76.80), (74.22, 79.55), (72.80, 79.55)], "/GND")
    add_via(board, 72.80, 79.55, "/GND")
    add_poly(board, F, 0.20, [(72.80, 79.55), (72.12, 79.55)], "/GND")
    add_poly(board, B, 0.20, [(77.55, 81.25), (76.85, 81.90)], "/GND")
    add_via(board, 76.85, 81.90, "/GND")

    # /AUDIO_3V3: Q6.3 -> (80.50, 72.12), AND F.Cu R64.1 -> C9.1 (73.95, 78.40), R64.2 -> F /GND (72.12, 80.35)
    add_poly(board, B, 0.35, [q6_3, (79.10, q6_3[1]), (79.10, 73.50), (80.50, 72.12)], "/AUDIO_3V3")
    add_poly(board, F, 0.20, [r64_1, (74.12, 78.57), (73.95, 78.40)], "/AUDIO_3V3")
    add_poly(board, F, 0.20, [r64_2, (72.12, r64_2[1])], "/GND")

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(pcb_path), board)
    print(f"Saved updated Rev 030 PCB -> {pcb_path}")


if __name__ == "__main__":
    main()
