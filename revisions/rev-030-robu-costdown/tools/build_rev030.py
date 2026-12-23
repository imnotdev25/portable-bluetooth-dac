#!/usr/bin/env python3
"""Generate Revision 030 (Robu.in cost-down & in-stock IC substitutions) from Rev 029.

Changes from Rev 029 (keeping U5 PCM5102APWR unchanged):
1. U3: TPS63001DRCR (unavailable on Robu) -> TPS631000DRLR (INR 58.00, SKU R216325, SOT-583-8)
   - R65 (560k 1%) + R66 (100k 1%) feedback divider -> 3.300 V (VFB = 0.500 V)
   - L1: SWPA8040S1R5NT -> SWPA6045S1R0NT (1.0 uH, 5.6 A, INR 11.00, SKU R114017)
   - C32, C33: 10u X7R -> 22u X7R 10V (GRM21BZ71A226ME15L, INR 13.00, SKU R233496)
2. U10: TPS22919DCKR (unavailable on Robu) -> Discrete high-side P-FET switch
   - Q6 (AO3401A, INR 3.37, SKU R233544) + Q7 (2N7002, INR 2.28, SKU R193161)
   - R62 (100k), R63 (10k), C47 (100n soft-start), R64 (10k discharge)
3. U7: MCP6541T-I/OT (INR 59.00) -> LMV331ILT (INR 27.00, SKU R187182, SOT-23-5)
   - R67 (100k) open-drain pull-up from UV_OK to SYS
4. Adds Robu_URL, Robu_SKU, Robu_Stock, Robu_Unit_INR properties to schematic symbols.
"""

from __future__ import annotations

import csv
import re
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV29 = ROOT.parent / "rev-029-power"
STEM = "portable-dac-a3"


def uid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{STEM}/rev030/{name}"))


# Verified Robu.in catalog entries (checked 2026-12-22)
ROBU_CATALOG = {
    "U1": ("R192496", "In Stock", "27.00", "https://robu.in/product/tp4056-top-power-asic-4-2v-1a-standalone-linear-li-ion-battery-charger-with-thermal-regulation-sop8/"),
    "U2": ("1086455", "In Stock", "4.19", "https://robu.in/product/dw01a-4-3v-lithium-ion-lithium-polymer-battery-protection-ic-6pin-sot-23/"),
    "U3": ("R216325", "In Stock", "58.00", "https://robu.in/product/tps631000drlr-texas-instruments-2a-1-2v5-3v-1-6v5-5v-sot-583-dc-dc-converters-rohs/"),
    "U4": ("Owned / Verify", "Verify (N4 OOS; N8/N16 In Stock)", "359.00", "https://robu.in/product/espressif-esp32-wroom-32e-8m-64mbit-flash-wifi-bluetooth-module/"),
    "U5": ("Search", "Verify on Robu", "", "https://robu.in/?s=PCM5102APWR&post_type=product"),
    "U6": ("R225974", "In Stock", "44.00", "https://robu.in/product/tpa6138a2pwr-texas-instruments-dual-channel-40mwx232%cf%89-ab-class-amplifier-tssop-14-audio-amplifiers-rohs/"),
    "U7": ("R187182", "In Stock", "27.00", "https://robu.in/product/lmv331ilt-stmicroelectronics-analogue-comparator-rail-to-rail-low-voltage-1-channels-200-ns-2-7v-to-5v-sot-23-5-pins/"),
    "U8": ("R180006", "In Stock", "50.00", "https://robu.in/product/stm811tw16f-stmicroelectronics-reset-circuit-1-2v-5-5v-supply-3-08v-threshold-20%c2%b5s-delay-active-low-push-pull-sot-143-4/"),
    "Q1": ("Owned / Alt", "Verify TSSOP-8 (SOT-23-6 In Stock)", "5.00", "https://robu.in/?s=FS8205A&post_type=product"),
    "Q2": ("R193161", "In Stock", "2.28", "https://robu.in/product/2n7002-slkor-60v-115ma-7-5%cf%895v50ma-225mw-2-5v250ua-1-n-channel-sot-23-mosfets-rohs/"),
    "Q7": ("R193161", "In Stock", "2.28", "https://robu.in/product/2n7002-slkor-60v-115ma-7-5%cf%895v50ma-225mw-2-5v250ua-1-n-channel-sot-23-mosfets-rohs/"),
    "Q4": ("R233544", "In Stock", "3.37", "https://robu.in/product/ao3401a-umwyoutai-semiconductor-co-ltd-30v-4-2a-50m%cf%8910v-1-4w-400mv-1-piece-p-channel-sot-23-mosfets-rohs/"),
    "Q5": ("R233544", "In Stock", "3.37", "https://robu.in/product/ao3401a-umwyoutai-semiconductor-co-ltd-30v-4-2a-50m%cf%8910v-1-4w-400mv-1-piece-p-channel-sot-23-mosfets-rohs/"),
    "Q6": ("R233544", "In Stock", "3.37", "https://robu.in/product/ao3401a-umwyoutai-semiconductor-co-ltd-30v-4-2a-50m%cf%8910v-1-4w-400mv-1-piece-p-channel-sot-23-mosfets-rohs/"),
    "L1": ("R114017", "In Stock", "11.00", "https://robu.in/product/swpa6045s1r0nt-sunlord-1uh-30-5-6a-100khz-6x6x4-5mm-wire-wound-power-inductor-smd/"),
    "D1": ("R199346", "In Stock", "0.68", "https://robu.in/product/xl-1608surc-04-xinglight-20ma-360mcd-colorless-transparent-lens-615nm625nm-20%e2%84%8385%e2%84%83-positive-stick-red-120-50mw-2-4v-0603-led-indication-discrete-rohs/"),
    "D2": ("R199348", "In Stock", "0.63", "https://robu.in/product/xl-1608ugc-04-xinglight-20ma-810mcd-colorless-transparent-lens-independent-diode-515nm535nm-20%e2%84%8385%e2%84%83-positive-stick-emerald-120-70mw-3-3v-0603-led-indication-discrete-rohs/"),
    "D3": ("Search", "Verify on Robu", "", "https://robu.in/?s=amber+0603+top+view+LED&post_type=product"),
    "D4": ("R193134", "In Stock (Slkor alt)", "3.75", "https://robu.in/product/ss36-slkor-60v-750mv3a-3a-smado-214ac-schottky-diodes-rohs/"),
    "D5": ("R191293", "OOS (Alt SLPESDR0561D R192946 ₹2.68 In Stock)", "3.20", "https://robu.in/product/pesd5v0s1ba115-nexperia-pesd5v0s1ba115-esd-protection-device-tvs-10-v-sod-323-2-pins-5-v/"),
    "D7": ("R191293", "OOS (Alt SLPESDR0561D R192946 ₹2.68 In Stock)", "3.20", "https://robu.in/product/pesd5v0s1ba115-nexperia-pesd5v0s1ba115-esd-protection-device-tvs-10-v-sod-323-2-pins-5-v/"),
    "D8": ("R191293", "OOS (Alt SLPESDR0561D R192946 ₹2.68 In Stock)", "3.20", "https://robu.in/product/pesd5v0s1ba115-nexperia-pesd5v0s1ba115-esd-protection-device-tvs-10-v-sod-323-2-pins-5-v/"),
    "D6": ("Search", "Verify low-Vf SOD-123W", "", "https://robu.in/?s=PMEG2010ER-Q&post_type=product"),
    "D9": ("R201605", "In Stock", "10.00", "https://robu.in/product/lm385-hlf-1-2v-micropower-voltage-reference-to92-ic"),
    "J3": ("1883435", "In Stock", "12.00", "https://robu.in/product/audio-jack-pj205-2-5mm-female-connector/"),
    "J4": ("530828", "In Stock", "13.00", "https://robu.in/product/3-pin-jst-xh-2-54mm-pitch-plug-and-socket-with-cable-10-pcs/"),
    "J6": ("Owned", "Verify on Robu", "", "https://robu.in/?s=USB+Type+C+6+pin+SMD&post_type=product"),
    "SW1": ("618182", "In Stock (Pack of 10)", "19.00", "https://robu.in/product/6x6x5-tactile-push-button-switch/"),
    "SW5": ("618182", "In Stock (Pack of 10)", "19.00", "https://robu.in/product/6x6x5-tactile-push-button-switch/"),
    "SW3": ("R180956", "In Stock", "0.79", "https://robu.in/product/tsc008a1718a-bzcn-4x4x1-7mm-50ma-round-button-50gf-12v-smd-tactile-switches-rohs/"),
    "SW4": ("R180956", "In Stock", "0.79", "https://robu.in/product/tsc008a1718a-bzcn-4x4x1-7mm-50ma-round-button-50gf-12v-smd-tactile-switches-rohs/"),
    "RT1": ("R211389", "In Stock", "30.00", "https://robu.in/product/haiwang-mf58-10k-3950-1-ntc-thermistor-temperature-sensor/"),
    "BT1": ("Pads only", "Not bought", "0.00", ""),
}

# Passives groups
for r in ("C5", "C7", "C9", "C11", "C26", "C30", "C40", "C41"):
    ROBU_CATALOG[r] = ("R109354", "In Stock", "1.49", "https://robu.in/product/c0805c106k8ractu-kemet-smd-multilayer-ceramic-capacitor-10-%25c2%25b5f-10-v-0805-2012-metric-%25c2%25b1-10-x7r-c-series-kemet/")
for r in ("C32", "C33"):
    ROBU_CATALOG[r] = ("R233496", "In Stock", "13.00", "https://robu.in/product/grm21bz71a226me15l-murata-electronics-10v-22uf-x7r-%c2%b120-0805-multilayer-ceramic-capacitors-mlcc-smd-smt-rohs/")
for r in ("C6", "C8", "C10", "C12", "C15", "C23", "C31", "C34", "C35", "C42", "C47"):
    ROBU_CATALOG[r] = ("R109343", "In Stock", "1.48", "https://robu.in/product/c1608x7r1h104k-tdk-ceramic-capacitor-0-1uf-50v-x7r-10-0603/")
for r in ("C13", "C14", "C20", "C21"):
    ROBU_CATALOG[r] = ("R153193", "In Stock", "1.59", "https://robu.in/product/tcc0805x7r225k250ftf-cctc-smt-ceramic-capacitors-0805-x7r-225k2-2%25c2%25b5f%25c2%25b110-rated-voltage25v-thickness1-25mmtape/")
for r in ("C16", "C17"):
    ROBU_CATALOG[r] = ("R109736", "In Stock", "1.70", "https://robu.in/product/cc0603jrnpo9bn222-yageo-smd-multilayer-ceramic-capacitor-2200-pf-50-v-0603-1608-metric-%25c2%25b1-5-c0g-np0-cc-series/")
for r in ("C22", "C24", "C25", "C46"):
    ROBU_CATALOG[r] = ("R154138", "In Stock", "0.28", "https://robu.in/product/tcc0603x7r105k160ct-cctc-smt-ceramic-capacitors-0603-x7r-105k1000nf%25c2%25b110-rated-voltage16v-thickness0-80mm-tape/")
for r in ("R11", "R12", "R13", "R22", "R23", "R34", "R42", "R47", "R53", "R54", "R55", "R56", "R63", "R64"):
    ROBU_CATALOG[r] = ("572312", "In Stock", "0.20", "https://robu.in/product/10k-ohm-1-4w-0603-surface-mount-chip-resistor-pack-of-100/")
for r in ("R14", "R15", "R16"):
    ROBU_CATALOG[r] = ("R134973", "In Stock", "0.08", "https://robu.in/product/0603waf270jt5e-uniohm-royal-ohm-100mw-thick-film-resistors-75v-%25c2%25b11-%25c2%25b1200ppm-%25e2%2584%2583-27%25cf%2589-0603-chip-resistor-surface-mount-rohs/")
for r in ("R17", "R18", "R43"):
    ROBU_CATALOG[r] = ("662888", "In Stock", "0.18", "https://robu.in/product/470-ohm-1-10w-603-resistorreel-of-5000/")
for r in ("R20", "R21"):
    ROBU_CATALOG[r] = ("R138677", "In Stock", "0.06", "https://robu.in/product/rc0603fr-0727kl-yageo-res-thick-film-0603-27k-ohm-1-0-1w1-10w-%25c2%25b1100ppm-c-pad-smd-t-r/")
ROBU_CATALOG["R24"] = ("R137796", "In Stock", "0.18", "https://robu.in/product/1206w4f4990t5e-uniohm-royal-ohm-250mw-thick-film-resistors-200v-%25c2%25b1100ppm-%25e2%2584%2583%25c2%25b11-499%25cf%2589-1206-chip-resistor-surface-mount-rohs/")
ROBU_CATALOG["R30"] = ("R134899", "In Stock", "0.08", "https://robu.in/product/0603waf1693t5e-uniohm-royal-ohm-100mw-thick-film-resistors-75v%25c2%25b1100ppm-%25e2%2584%2583-%25c2%25b11-169k%25cf%2589-0603-chip-resistor-surface-mount-rohs/")
for r in ("R31", "R33", "R50", "R51", "R57", "R58", "R62", "R66", "R67"):
    ROBU_CATALOG[r] = ("572299", "In Stock", "0.29", "https://robu.in/product/100k-ohm-1-4w-0603-surface-mount-chip-resistor-pack-of-100/")
ROBU_CATALOG["R32"] = ("R215966", "In Stock", "0.49", "https://robu.in/product/crcw06031m80fkea-vishay-intertech-0-1w-thick-film-resistors-%25c2%25b1100ppm-%25e2%2584%2583-%25c2%25b11-1-8m%25cf%2589-0603-chip-resistor-surface-mount-rohs/")
for r in ("R39", "R48"):
    ROBU_CATALOG[r] = ("R189167", "In Stock", "0.22", "https://robu.in/product/rc0603fr-070rl-yageo-zero-ohm-resistor-jumper-0603-1608-metric-thick-film-100-mw-1-a-surface-mount-device/")
for r in ("R40", "R41"):
    ROBU_CATALOG[r] = ("R144582", "In Stock", "2.17", "https://robu.in/product/rt0603brd075k1l-yageo-res-thin-film-0603-5-1k-ohm-0-1-0-1w1-10w-%25c2%25b125ppm-c-pad-smd-t-r/")
ROBU_CATALOG["R44"] = ("R134923", "In Stock", "0.12", "https://robu.in/product/0603waf2001t5e-uniohm-royal-ohm-100mw-thick-film-resistors-75v-%25c2%25b1100ppm-%25e2%2584%2583%25c2%25b11-2k%25cf%2589-0603-chip-resistor-surface-mount-rohs/")
for r in ("R45", "R46", "R49"):
    ROBU_CATALOG[r] = ("572261", "In Stock", "0.21", "https://robu.in/product/1k-ohm-1-4w-0603-surface-mount-chip-resistor-pack-of-100/")
ROBU_CATALOG["R52"] = ("R144581", "In Stock", "1.28", "https://robu.in/product/rt0603brd0751kl-yageo-res-thin-film-0603-51k-ohm-0-1-0-1w1-10w-%25c2%25b125ppm-c-pad-smd-t-r/")
ROBU_CATALOG["R59"] = ("R212418", "In Stock", "0.14", "https://robu.in/product/rc0603fr-076k49l-yageo-100mw-thick-film-resistors-75v-%c2%b1100ppm-%e2%84%83-%c2%b11-6-49k%cf%89-0603-chip-resistor-surface-mount-rohs/")
ROBU_CATALOG["R60"] = ("R138686", "In Stock", "0.21", "https://robu.in/product/rc0603fr-07330rl-yageo-res-thick-film-0603-330-ohm-1-0-1w1-10w-%c2%b1100ppm-c-pad-smd-t-r/")
ROBU_CATALOG["R61"] = ("R138700", "In Stock", "0.10", "https://robu.in/product/rc0603fr-071ml-yageo-res-thick-film-0603-1m-ohm-1-0-1w1-10w-%c2%b1100ppm-c-pad-smd-t-r/")
ROBU_CATALOG["R65"] = ("R135191", "In Stock", "0.12", "https://robu.in/product/0603waf5603t5e-uniohm-royal-ohm-100mw-thick-film-resistors-75v-%c2%b1100ppm-%e2%84%83%c2%b11-560k%cf%89-0603-chip-resistor-surface-mount-rohs/")


def define_symbol(name: str, pins: list[tuple[str, str, float, float]]) -> str:
    x = (
        f'(symbol "{name}" (pin_names (offset 0.508)) (exclude_from_sim no) (in_bom yes) (on_board yes)'
        f' (property "Reference" "{name[0]}" (at 0 11 0) (effects (font (size 1 1))))'
        f' (property "Value" "{name}" (at 0 13 0) (effects (font (size 1 1))))'
        f' (symbol "{name}_0_1" (rectangle (start -15.24 10.16) (end 15.24 -10.16) (stroke (width 0.254) (type default)) (fill (type background))))'
        f' (symbol "{name}_1_1"'
    )
    for i, (pn, typ, dx, dy) in enumerate(pins, 1):
        ang = 0 if dx < 0 else 180
        x += (
            f' (pin {typ} line (at {dx:.3f} {dy:.3f} {ang}) (length 2.54)'
            f' (name "{pn}" (effects (font (size 1 1))))'
            f' (number "{i}" (effects (font (size 0.8 0.8)))))'
        )
    return x + "))"


def make_label(x: float, y: float, net: str, side: int) -> str:
    x2 = x + side * 5.08
    ang = 0 if side == 1 else 180
    just = "left" if side == 1 else "right"
    return (
        f'(wire (pts (xy {x:.3f} {y:.3f}) (xy {x2:.3f} {y:.3f})) (stroke (width 0) (type default)) (uuid "{uid(f"w/{x}/{y}/{net}")}"))\n'
        f'(label "{net}" (at {x2:.3f} {y:.3f} {ang}) (effects (font (size 0.93 0.93)) (justify {just} bottom)) (uuid "{uid(f"l/{x}/{y}/{net}")}"))'
    )


def make_two_pin_part(ref: str, val: str, kind: str, fp: str, nets: tuple[str, str], x: float, y: float) -> str:
    h = uid(f"sym/{ref}")
    out = [
        f'(symbol (lib_id "PortableDAC:{kind}") (at {x:.3f} {y:.3f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{h}")'
        f' (property "Reference" "{ref}" (at {x-4.5:.3f} {y-3.81:.3f} 0) (effects (font (size 1.02 1.02)) (justify right)))'
        f' (property "Value" "{val}" (at {x-3.0:.3f} {y-3.81:.3f} 0) (effects (font (size 1.02 1.02)) (justify left)))'
        f' (property "Footprint" "{fp}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.02 1.02)) (hide yes)))'
        f' (property "Datasheet" "" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.02 1.02)) (hide yes)))'
        f' (pin "1" (uuid "{uid(f"{ref}/1")}"))'
        f' (pin "2" (uuid "{uid(f"{ref}/2")}"))'
        f' (instances (project "{STEM}" (path "/71cea872-1b8f-5836-86de-cbb53f0d8363" (reference "{ref}") (unit 1)))))',
        make_label(x - 6.35, y, nets[0], -1),
        make_label(x + 6.35, y, nets[1], 1),
    ]
    return "\n".join(out)


def make_multi_part(ref: str, val: str, kind: str, fp: str, pin_defs: list[tuple[str, str, float, float]], nets: list[str], x: float, y: float) -> str:
    h = uid(f"sym/{ref}")
    pins_str = " ".join(f'(pin "{i}" (uuid "{uid(f"{ref}/{i}")}"))' for i in range(1, len(pin_defs) + 1))
    sym = (
        f'(symbol (lib_id "PortableDAC:{kind}") (at {x:.3f} {y:.3f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{h}")'
        f' (property "Reference" "{ref}" (at {x-4.5:.3f} {y-11.43:.3f} 0) (effects (font (size 1.02 1.02)) (justify right)))'
        f' (property "Value" "{val}" (at {x-3.0:.3f} {y-11.43:.3f} 0) (effects (font (size 1.02 1.02)) (justify left)))'
        f' (property "Footprint" "{fp}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.02 1.02)) (hide yes)))'
        f' (property "Datasheet" "" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.02 1.02)) (hide yes)))'
        f' {pins_str}'
        f' (instances (project "{STEM}" (path "/71cea872-1b8f-5836-86de-cbb53f0d8363" (reference "{ref}") (unit 1)))))'
    )
    lines = [sym]
    for (_, _, dx, dy), net in zip(pin_defs, nets):
        lines.append(make_label(x + dx, y - dy, net, 1 if dx > 0 else -1))
    return "\n".join(lines)


def update_symbols_and_schematic() -> None:
    u3_pins = [
        ("VOUT", "power_out", -17.78, 7.62),
        ("LX2", "passive", -17.78, 2.54),
        ("LX1", "passive", -17.78, -2.54),
        ("VIN", "power_in", -17.78, -7.62),
        ("EN", "input", 17.78, -7.62),
        ("MODE", "input", 17.78, -2.54),
        ("GND", "power_in", 17.78, 2.54),
        ("FB", "input", 17.78, 7.62),
    ]
    qn_pins = [
        ("G", "input", -12.7, 2.54),
        ("S", "passive", -12.7, -2.54),
        ("D", "passive", 12.7, 2.54),
    ]
    qp_pins = [
        ("G", "input", -12.7, 2.54),
        ("S", "passive", -12.7, -2.54),
        ("D", "passive", 12.7, 2.54),
    ]

    sym_u3 = define_symbol("U3_631000", u3_pins)
    sym_qn = define_symbol("Q_N", qn_pins)
    sym_flg3 = (
        '(symbol "#FLG03" (pin_names (offset 0.508)) (exclude_from_sim no) (in_bom no) (on_board no)'
        ' (property "Reference" "#FLG" (at 0.000 0.000 0) (effects (font (size 1.02 1.02))))'
        ' (property "Value" "#FLG03" (at 0.000 0.000 0) (effects (font (size 1.02 1.02))))'
        ' (symbol "#FLG03_0_1" (rectangle (start -3.81 2.54) (end 3.81 -2.54) (stroke (width 0.254) (type default)) (fill (type background))))'
        ' (symbol "#FLG03_1_1" (pin power_out line (at -6.350 0.000 0) (length 2.54) (name "AUDIO_3V3" (effects (font (size 1.02 1.02)))) (number "1" (effects (font (size 0.8 0.8))))))'
        ')'
    )

    lib_path = ROOT / "PortableDAC.kicad_sym"
    shutil.copy2(REV29 / "PortableDAC.kicad_sym", lib_path)
    lib_txt = lib_path.read_text()
    lib_txt = lib_txt.rstrip()
    assert lib_txt.endswith(")")
    lib_txt = lib_txt[:-1].rstrip() + "\n" + sym_u3 + "\n" + sym_qn + "\n" + sym_flg3 + "\n)\n"
    lib_path.write_text(lib_txt)

    sch_path = ROOT / f"{STEM}.kicad_sch"
    shutil.copy2(REV29 / f"{STEM}.kicad_sch", sch_path)
    sch = sch_path.read_text()

    # Embed new library symbols
    for sym_def in (sym_u3, sym_qn, sym_flg3):
        sname = sym_def.split('"')[1]
        if f'(symbol "PortableDAC:{sname}"' not in sch:
            sch = sch.replace("(lib_symbols ", "(lib_symbols " + sym_def.replace('(symbol "', '(symbol "PortableDAC:', 1) + "\n", 1)

    # Update title block & notes
    sch = sch.replace('(rev "029")', '(rev "030")').replace("Rev 029", "Rev 030")
    sch = sch.replace("TPS63001DRCR", "TPS631000DRLR").replace("Texas_DRC0010J", "SOT-583-8")

    # Replace U3 block (lines 46..68 in rev-029: U3 symbol + its 11 pin wires/labels)
    u3_pattern = re.compile(
        r'\(symbol \(lib_id "PortableDAC:U3"\)[^\n]+\n'
        r'(?:\(wire [^\n]+\n\(label [^\n]+\n){11}',
        re.M,
    )
    u3_replacement = make_multi_part(
        "U3",
        "TPS631000DRLR",
        "U3_631000",
        "Package_TO_SOT_SMD:SOT-583-8",
        u3_pins,
        ["V3V3", "SW_L2", "SW_L1", "SYS", "REG_EN", "MODE", "GND", "REG_FB"],
        312.420,
        53.340,
    ) + "\n"
    sch, n = u3_pattern.subn(u3_replacement, sch, count=1)
    assert n == 1, "Failed to replace U3 block"

    # Update L1, C32, C33, U7
    sch = sch.replace("SWPA8040S1R5NT", "SWPA6045S1R0NT").replace("Inductor_SMD:L_Sunlord_SWPA8040S", "Inductor_SMD:L_Sunlord_SWPA6045S")
    sch = sch.replace(ROBU_CATALOG["L1"][3], ROBU_CATALOG["L1"][3])
    sch = re.sub(
        r'(\(property "Reference" "L1"[^\n]*Datasheet" ")[^"]*(")',
        r'\g<1>' + ROBU_CATALOG["L1"][3] + r'\2',
        sch,
    )
    for cname in ("C32", "C33"):
        sch = re.sub(
            rf'(\(property "Reference" "{cname}"[^\n]*?\(property "Value" )"10u X7R"',
            r'\1"22u X7R 10V"',
            sch,
        )
    sch = sch.replace("MCP6541T-I/OT", "LMV331ILT")

    # Remove U10 block (symbol + its 6 wires/labels/no_connect) and replace with discrete Q6, Q7, R62, R63, C47, R64
    u10_pattern = re.compile(
        r'(?:\(wire [^\n]+\n\(label [^\n]+\n|\(no_connect [^\n]+\n){6}'
        r'\(symbol \(lib_id "PortableDAC:U_AUDIO"\)[^\n]+\n',
        re.M,
    )
    q_switch_block = "\n".join([
        make_multi_part("Q6", "AO3401A", "Q_P", "Package_TO_SOT_SMD:SOT-23", qp_pins, ["AUDIO_GATE", "V3V3", "AUDIO_3V3"], 660.400, 48.260),
        f'(symbol (lib_id "PortableDAC:#FLG03") (at 685.800 50.800 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "{uid("flg03")}") (property "Reference" "#FLG03" (at 681.300 46.990 0) (effects (font (size 1.02 1.02)) (justify right))) (property "Value" "PWR_FLAG" (at 682.800 46.990 0) (effects (font (size 1.02 1.02)) (justify left))) (property "Footprint" "" (at 685.800 50.800 0) (effects (font (size 1.02 1.02)) (hide yes))) (property "Datasheet" "" (at 685.800 50.800 0) (effects (font (size 1.02 1.02)) (hide yes))) (pin "1" (uuid "{uid("flg03/1")}")) (instances (project "{STEM}" (path "/71cea872-1b8f-5836-86de-cbb53f0d8363" (reference "#FLG03") (unit 1)))))',
        make_label(679.450, 50.800, "AUDIO_3V3", -1),
        make_multi_part("Q7", "2N7002", "Q_N", "Package_TO_SOT_SMD:SOT-23", qn_pins, ["AUDIO_EN", "GND", "AUDIO_GATE_N"], 706.120, 48.260),
        make_two_pin_part("R62", "100k", "R", "Resistor_SMD:R_0603_1608Metric", ("V3V3", "AUDIO_GATE"), 706.120, 76.200),
        make_two_pin_part("R63", "10k", "R", "Resistor_SMD:R_0603_1608Metric", ("AUDIO_GATE_N", "AUDIO_GATE"), 706.120, 88.900),
        make_two_pin_part("C47", "100n", "C", "Capacitor_SMD:C_0603_1608Metric", ("V3V3", "AUDIO_GATE"), 706.120, 101.600),
        make_two_pin_part("R64", "10k", "R", "Resistor_SMD:R_0603_1608Metric", ("AUDIO_3V3", "GND"), 706.120, 114.300),
    ]) + "\n"
    sch, n = u10_pattern.subn(q_switch_block, sch, count=1)
    assert n == 1, "Failed to replace U10 block"

    # Append R65, R66 (U3 feedback divider) and R67 (U7 LMV331ILT open-drain pull-up)
    extra = "\n".join([
        '(text "TPS631000 FEEDBACK & LMV331 PULL-UP" (at 305 136 0) (effects (font (size 1.5 1.5))) (uuid "' + uid("hdr_fb") + '"))',
        make_two_pin_part("R65", "560k 1%", "R", "Resistor_SMD:R_0603_1608Metric", ("V3V3", "REG_FB"), 312.420, 147.320),
        make_two_pin_part("R66", "100k 1%", "R", "Resistor_SMD:R_0603_1608Metric", ("REG_FB", "GND"), 312.420, 157.480),
        make_two_pin_part("R67", "100k", "R", "Resistor_SMD:R_0603_1608Metric", ("SYS", "UV_OK"), 439.420, 68.580),
    ])
    sch = sch.rstrip()
    assert sch.endswith(")")
    sch = sch[:-1].rstrip() + "\n" + extra + "\n)\n"

    # Inject Robu_URL, Robu_SKU, Robu_Stock, Robu_Unit_INR properties into every symbol instance
    out_lines = []
    for line in sch.splitlines():
        if line.startswith("(symbol (lib_id "):
            m = re.search(r'\(property "Reference" "([^"]+)"', line)
            if m and m.group(1) in ROBU_CATALOG:
                ref = m.group(1)
                sku, stock, inr, url = ROBU_CATALOG[ref]
                # Remove any prior Robu_* properties if re-running
                line = re.sub(r' \(property "Robu_[^"]+" "[^"]*" \([^\)]*\) \(effects [^\)]*\)\)\)', "", line)
                props = (
                    f' (property "Robu_SKU" "{sku}" (at 0 0 0) (effects (font (size 1 1)) (hide yes)))'
                    f' (property "Robu_Stock" "{stock}" (at 0 0 0) (effects (font (size 1 1)) (hide yes)))'
                    f' (property "Robu_Unit_INR" "{inr}" (at 0 0 0) (effects (font (size 1 1)) (hide yes)))'
                    f' (property "Robu_URL" "{url}" (at 0 0 0) (effects (font (size 1 1)) (hide yes)))'
                )
                line = line.replace(' (pin "', props + ' (pin "', 1)
        out_lines.append(line)
    sch_path.write_text("\n".join(out_lines) + "\n")
    print("Updated PortableDAC.kicad_sym and portable-dac-a3.kicad_sch for Rev 030.")


if __name__ == "__main__":
    update_symbols_and_schematic()
