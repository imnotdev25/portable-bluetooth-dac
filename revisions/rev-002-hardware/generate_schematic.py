"""Generate the A3 KiCad schematic for the bare WROOM reference circuit."""
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
PROJECT = "portable-dac-a3"
ROOT = str(uuid5(NAMESPACE_URL, PROJECT))
GRID = 2.54


def uid(key):
    return str(uuid5(NAMESPACE_URL, f"{PROJECT}/{key}"))


def quote(value):
    return json.dumps(str(value), ensure_ascii=False)


@dataclass
class Part:
    ref: str
    value: str
    x: float
    y: float
    pins: list
    footprint: str = ""
    device: str = ""

    @property
    def library_name(self):
        return f"PortableDAC:{self.device or self.ref}"

    @property
    def height(self):
        return GRID * max(1, (len(self.pins) + 1) // 2 // 2 + 1)

    @property
    def half_width(self):
        return 15.24 if len(self.pins) > 2 else 3.81

    def coordinates(self):
        split = (len(self.pins) + 1) // 2
        for i, pin in enumerate(self.pins):
            first, side = (0, -1) if i < split else (split, 1)
            y = (self.height - GRID * (i - first + 1)) if len(self.pins) > 2 else 0
            yield pin, side, side * (self.half_width + GRID), y


parts = []
notes = []
def block(ref, value, x, y, entries, footprint=""):
    parts.append(Part(ref, value, x, y,
                      [tuple(pin.split(":", 3)) for pin in entries.split()], footprint))


R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23-6"


def bank(x, y, rows, step=7.62):
    for i, row in enumerate(rows):
        ref, value, start, end, *footprint = row
        kind = ref[0]
        default = R0603 if kind == "R" else C0603 if kind == "C" else ""
        parts.append(Part(ref, value, x, y + i * step,
                          [("1", "~", "passive", start), ("2", "~", "passive", end)],
                          footprint[0] if footprint else default, kind))


# Functional sections, laid out left to right in each row.
notes.extend([
    (82, 23, "PROTECTED POWER FROM INTACT TP4056 MODULE"),
    (286, 23, "3.3 V BUCK-BOOST"),
    (411, 23, "CUTOFF AND RESET"),
    (48, 206, "ESP32 / UART0"),
    (167, 206, "STEREO I2S DAC"),
    (286, 206, "HEADPHONE AMPLIFIER"),
    (411, 206, "OUTPUT / SERVICE"),
    (117, 384, "A3 engineering schematic: verify U3 boost margin and connector land patterns before layout freeze."),
])

block("J5", "Protected module output harness", 73.66, 53.34,
      "1:VPROT:power_out:VPROT_IN 2:RETURN:power_out:GND",
      "Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal")
block("D6", "PMEG2010ER-Q", 73.66, 71.12, "2:A:passive:VPROT_IN 1:K:passive:SYS",
      "Diode_SMD:Nexperia_CFP3_SOD-123W")
block("#FLG01", "PWR_FLAG", 184.15, 53.34, "1:SYS:power_out:SYS")
notes.extend([
    (96, 88, "External BCL-QC0875 daughterboard uses its own USB-C."),
    (96, 98, "500 mAh cell wires to verified donor battery terminals."),
    (96, 108, "Match donor protected output polarity before wiring J5."),
    (96, 118, "Charge with SW1 off. Set current to pack specification."),
])
block("U3", "TPS63031DSKR", 312.42, 53.34,
      "5:VIN:power_in:SYS 8:VINA:power_in:SYS 6:EN:input:REG_EN 7:PS_SYNC:input:MODE "
      "9:GND:power_in:GND 3:PGND:power_in:GND 1:VOUT:power_out:V3V3 "
      "10:FB:input:V3V3 4:L1:passive:SW_L1 2:L2:passive:SW_L2 11:EP:passive:GND",
      "PortableDAC:Texas_DSK0010A")
bank(312.42, 86.36, [
    ("L1","XFL3012-152MEC","SW_L1","SW_L2"),
    ("C30","10u X7R","SYS","GND",C0805), ("C31","100n X7R","SYS","GND"),
    ("C32","10u X7R","V3V3","GND",C0805), ("C33","10u X7R","V3V3","GND",C0805),
    ("R39","0R forced PWM","SYS","MODE"),
])

block("U7", "TLV3012BIDBVR", 439.42, 53.34,
      "6:V+:power_in:SYS 2:V-:power_in:GND 3:IN+:input:UV_SENSE "
      "1:OUT:output:UV_OK 4:IN-:input:UV_REF 5:REF:output:UV_REF", SOT23)
block("U8", "TPS3808G33DBVT", 439.42, 83.82,
      "6:VDD:power_in:V3V3 5:SENSE:input:V3V3 3:MR:input:RESET_BUTTON "
      "1:RESET:open_collector:RUN_EN 2:GND:power_in:GND 4:CT:passive:-", SOT23)
bank(439.42, 106.68, [
    ("R30","169k 1%","SYS","UV_SENSE"), ("R31","100k 1%","UV_SENSE","GND"),
    ("R32","1.80M 1%","UV_OK","UV_SENSE"), ("R33","100k","REG_EN","GND"),
    ("SW1","Latching power","UV_OK","REG_EN"), ("C34","100n","SYS","GND"),
    ("C35","100n","V3V3","GND"), ("R34","10k","V3V3","RUN_EN"),
    ("SW4","RESET NO","RESET_BUTTON","GND"),
])

esp = [
    "2:3V3:power_in:V3V3", "3:EN:input:RUN_EN", "25:GPIO0:bidirectional:BOOT",
    "34:RXD0:input:UART_RX", "35:TXD0:output:UART_TX_RAW", "8:GPIO32:input:PAIR",
    "9:GPIO33:output:DAC_XSMT", "10:GPIO25:output:BCK_RAW",
    "11:GPIO26:output:LRCK_RAW", "12:GPIO27:output:DIN_RAW",
    "1:GND:power_in:GND", "15:GND:passive:GND", "38:GND:passive:GND", "39:EP:passive:GND",
]
esp.extend(f"{pin}:UNUSED:passive:-" for pin in range(1,40)
           if str(pin) not in {item.split(":")[0] for item in esp})
block("U4", "ESP32-WROOM-32E-N4", 73.66, 248.92, " ".join(esp), "RF_Module:ESP32-WROOM-32")
bank(73.66, 290.83, [
    ("R11","10k","V3V3","BOOT"), ("SW3","BOOT NO","BOOT","GND"),
    ("R12","10k","V3V3","PAIR"), ("SW5","PAIR NO","PAIR","GND"),
    ("R13","10k","DAC_XSMT","GND"), ("R14","27R","BCK_RAW","I2S_BCK"),
    ("R15","27R","LRCK_RAW","I2S_LRCK"), ("R16","27R","DIN_RAW","I2S_DIN"),
    ("C5","10u","V3V3","GND",C0805), ("C6","100n","V3V3","GND"),
])

block("U5", "PCM5102APWR", 193.04, 248.92,
      "1:CPVDD:power_in:V3V3 8:AVDD:power_in:V3V3 20:DVDD:power_in:V3V3 3:CPGND:power_in:GND "
      "9:AGND:power_in:GND 19:DGND:power_in:GND 13:BCK:input:I2S_BCK 14:DIN:input:I2S_DIN "
      "15:LRCK:input:I2S_LRCK 17:XSMT:input:DAC_XSMT "
      "6:OUTL:output:DAC_LEFT 7:OUTR:output:DAC_RIGHT 2:CAPP:passive:DAC_CAPP 4:CAPM:passive:DAC_CAPM "
      "5:VNEG:power_out:DAC_VNEG 18:LDOO:power_out:DAC_LDOO 10:DEMP:input:GND "
      "11:FLT:input:GND 12:SCK:input:GND 16:FMT:input:GND",
      "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm")
bank(193.04, 281.94, [
    ("C7","10u","V3V3","GND",C0805), ("C8","100n","V3V3","GND"),
    ("C9","10u","V3V3","GND",C0805), ("C10","100n","V3V3","GND"),
    ("C11","10u","V3V3","GND",C0805), ("C12","100n","V3V3","GND"),
    ("C13","2.2u","DAC_CAPP","DAC_CAPM",C0805), ("C14","2.2u","DAC_VNEG","GND",C0805),
    ("C15","100n","DAC_LDOO","GND"), ("R17","470R","DAC_LEFT","LP_LEFT"),
    ("R18","470R","DAC_RIGHT","LP_RIGHT"), ("C16","2.2n","LP_LEFT","GND"),
    ("C17","2.2n","LP_RIGHT","GND"),
])

block("U6", "TPA6132A2RTET", 312.42, 248.92,
      "1:INL-:input:AMP_LEFT 2:INL+:input:GND 3:INR+:input:GND 4:INR-:input:AMP_RIGHT "
      "6:G0:input:GND 7:G1:input:GND 13:EN:input:RUN_EN 14:VDD:power_in:V3V3 15:SGND:power_in:GND "
      "16:OUTL:output:HP_LEFT 5:OUTR:output:HP_RIGHT 8:HPVSS:power_out:AMP_VSS "
      "9:CPN:passive:AMP_CPN 11:CPP:passive:AMP_CPP 12:HPVDD:power_out:AMP_VDD "
      "10:PGND:power_in:GND 17:EP:passive:GND")
bank(312.42, 281.94, [
    ("C20","2.2u","LP_LEFT","AC_LEFT",C0805), ("C21","2.2u","LP_RIGHT","AC_RIGHT",C0805),
    ("R20","15k 1%","AC_LEFT","AMP_LEFT"), ("R21","15k 1%","AC_RIGHT","AMP_RIGHT"),
    ("R22","10k 1%","AMP_LEFT","GND"), ("R23","10k 1%","AMP_RIGHT","GND"),
    ("C22","1u","V3V3","GND"), ("C23","100n","V3V3","GND"),
    ("C24","1u","AMP_CPP","AMP_CPN"), ("C25","1u","AMP_VSS","GND"),
    ("C26","2.2u","AMP_VDD","GND",C0805),
])

block("J3", "JBL PJ-205 / 2.5 mm TRS", 439.42, 236.22,
      "2:TIP:passive:HP_LEFT 3:RING:passive:HP_RIGHT 1:SLEEVE:passive:GND 4:TIP_SW:passive:- 5:RING_SW:passive:-",
      "PortableDAC:JBL_PJ-205")
block("J4", "UART0 3.3V", 439.42, 264.16,
      "1:GND:passive:GND 2:TX:passive:UART_TX 3:RX:passive:UART_RX", "Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal")
bank(439.42, 289.56, [
    ("R24","499R 1%","UART_TX_RAW","UART_TX","Resistor_SMD:R_1206_3216Metric"),
    ("D5","Bipolar ESD candidate","HP_RIGHT","GND"),
])

def effects(size=1.02, extra=""):
    return f"(effects (font (size {size} {size})) {extra})"


def property_text(name, value, x, y, extra=""):
    return f"(property {quote(name)} {quote(value)} (at {x:.3f} {y:.3f} 0) {effects(extra=extra)})"


def library_symbol(part):
    symbol_name = part.library_name.split(":")[1]
    pins = []
    for (number, name, kind, _), side, x, y in part.coordinates():
        pins.append(
            f"(pin {kind} line (at {x:.3f} {y:.3f} {0 if side < 0 else 180}) "
            f"(length {GRID}) (name {quote(name)} {effects()}) (number {quote(number)} {effects(0.8)}))"
        )
    graphics = (f"(rectangle (start {-part.half_width} {part.height}) "
                f"(end {part.half_width} {-part.height}) (stroke (width 0.254) (type default)) "
                "(fill (type background)))")
    if part.device == "C":
        def line(a, b):
            return (f"(polyline (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) "
                    "(stroke (width 0.254) (type default)) (fill (type none)))")
        graphics = "".join(line(a, b) for a, b in [
            ((-part.half_width, 0), (-0.635, 0)),
            ((0.635, 0), (part.half_width, 0)),
            ((-0.635, -1.778), (-0.635, 1.778)),
            ((0.635, -1.778), (0.635, 1.778)),
        ])
    elif part.device == "R":
        graphics = (f"(rectangle (start {-part.half_width} 1.27) (end {part.half_width} -1.27) "
                    "(stroke (width 0.254) (type default)) (fill (type none)))")
    prefix = "#FLG" if part.ref.startswith("#") else "".join(filter(str.isalpha, part.ref))
    populate = "no" if part.ref.startswith("#") else "yes"
    return (
        f"(symbol {quote(part.library_name)} (pin_names (offset 0.508)) "
        f"(exclude_from_sim no) (in_bom {populate}) (on_board {populate}) "
        f"{property_text('Reference', prefix, 0, 0)} {property_text('Value', symbol_name, 0, 0)} "
        f"(symbol {quote(symbol_name+'_0_1')} {graphics}) "
        f"(symbol {quote(symbol_name+'_1_1')} {' '.join(pins)}))"
    )


def placed(part):
    ref = part.ref
    position = f"{part.x:.3f} {part.y:.3f}"
    display = [
        property_text("Reference", ref, part.x - 4.5, part.y - part.height - 1.27, "(justify right)"),
        property_text("Value", part.value, part.x - 3, part.y - part.height - 1.27, "(justify left)"),
        property_text("Footprint", part.footprint, part.x, part.y, "(hide yes)"),
        property_text("Datasheet", "", part.x, part.y, "(hide yes)"),
    ]
    populate = "no" if ref.startswith("#") else "yes"
    pin_ids = " ".join(f'(pin {quote(p[0])} (uuid "{uid(ref+p[0])}"))' for p in part.pins)
    return (f'(symbol (lib_id {quote(part.library_name)}) (at {position} 0) (unit 1) '
            f'(exclude_from_sim no) (in_bom {populate}) (on_board {populate}) (dnp no) (uuid "{uid(ref)}") '
            f'{" ".join(display)} {pin_ids} '
            f'(instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')


def wire_and_label(part, signal, number, side, pin_x, pin_y):
    x = part.x + pin_x
    y = part.y - pin_y
    point = f"{x:.3f} {y:.3f}"
    key = f"{part.ref}/{number}"
    if signal == "-":
        return [f'(no_connect (at {point}) (uuid "{uid(key+"/nc")}"))']
    end = f"{x + side * 5.08:.3f} {y:.3f}"
    justify = "(justify left bottom)" if side > 0 else "(justify right bottom)"
    return [
        f'(wire (pts (xy {point}) (xy {end})) (stroke (width 0) (type default)) (uuid "{uid(key+"/wire")}"))',
        f'(label {quote(signal)} (at {end} {0 if side > 0 else 180}) '
        f'{effects(0.93, justify)} (uuid "{uid(key+"/label")}"))',
    ]


def main():
    libraries = {part.library_name: library_symbol(part) for part in parts}
    header = [
        '(kicad_sch (version 20250114) (generator "portable_dac")',
        f'(uuid "{ROOT}")', '(paper "A2")',
        '(title_block (title "Portable Bluetooth DAC") (rev "A3") '
        '(comment 1 "Engineering prototype - rail and footprints require qualification"))',
        "(lib_symbols " + "\n".join(libraries.values()) + ")",
    ]
    body = []
    nets = Counter()
    for part in parts:
        body.append(placed(part))
        for pin, side, x, y in part.coordinates():
            number, _, _, signal = pin
            nets[signal] += 1
            body.extend(wire_and_label(part, signal, number, side, x, y))
    for x, y, note in notes:
        body.append(f'(text {quote(note)} (at {x} {y} 0) {effects(1.65)} (uuid "{uid(note)}"))')
    assert len({part.ref for part in parts}) == len(parts)
    assert all(count > 1 for net, count in nets.items() if net != "-")
    standalone = [
        symbol.replace(f'(symbol "{name}"', f'(symbol "{name.split(":")[1]}"', 1)
        for name, symbol in libraries.items()
    ]
    (HERE / "PortableDAC.kicad_sym").write_text(
        "(kicad_symbol_lib (version 20231120) (generator portable_dac)\n"
        + "\n".join(standalone)
        + "\n)\n", encoding="utf-8"
    )
    (HERE / f"{PROJECT}.kicad_sch").write_text("\n".join(header + body + [")", ""]), encoding="utf-8")


if __name__ == "__main__":
    main()
