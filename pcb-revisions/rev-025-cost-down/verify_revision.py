"""Check the saved schematic's pin map and circuit invariants using native KiCad export."""
import subprocess
import tempfile
from pathlib import Path

from defusedxml import ElementTree as ET

ROOT = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    out = Path(temp) / 'net.xml'
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(out), str(ROOT/'portable-dac-a3.kicad_sch')], check=True)
    xml = ET.parse(out)
parts = {c.get('ref'): c.findtext('value') for c in xml.findall('.//components/comp')}
nodes = {(p.get('ref'),p.get('pin')): n.attrib['name'] for n in xml.findall('.//nets/net') for p in n.findall('node')}
expected = {
    'U6':'GND SUM_R HP_RIGHT GND RUN_EN AMP_VSS AMP_CPN AMP_CPP V3V3 GND - HP_LEFT SUM_L GND',
    'U7':'UV_OK GND UV_SENSE UV_REF SYS', 'D9':'GND UV_REF -', 'R52':'SYS UV_REF',
    'U8':'GND RUN_EN RESET_BUTTON V3V3','U9':'SYS PWR_PB ON_TIME GND PWR_KILL REG_EN OFF_TIME PWR_KILL',
    'R30':'SYS UV_SENSE','R31':'UV_SENSE GND','R32':'UV_OK UV_SENSE','R33':'REG_EN UV_OK',
    'Q2':'USB_VBUS_RAW GND REG_EN','Q3':'USB_VBUS_RAW GND PWR_KILL',
    'C24':'AMP_CPP AMP_CPN','C25':'AMP_VSS GND','C26':'V3V3 GND',
    'SW1':'PWR_PB GND','SW5':'PAIR GND','R48':'VBUS CHG_EN',
    'R20':'AC_LEFT AMP_LEFT','R21':'AC_RIGHT AMP_RIGHT','R22':'AMP_LEFT GND','R23':'AMP_RIGHT GND',
    'R53':'AMP_LEFT SUM_L','R54':'AMP_RIGHT SUM_R','R55':'SUM_L HP_LEFT','R56':'SUM_R HP_RIGHT',
}
for ref, signals in expected.items():
    for pin, signal in enumerate(signals.split(), 1):
        net = nodes[ref,str(pin)]
        if not (net.startswith('unconnected-') if signal=='-' else net=='/'+signal):
            raise ValueError(f'{ref}.{pin}: {net} != {signal}')
for ref, value in {'U5':'PCM5102APWR','U6':'TPA6138A2PWR','U7':'MCP6541T-I/OT','U8':'STM811TW16F','U9':'LTC2950CTS8-1','D9':'LM385-HLF-1.2V','R42':'10k 1%','R48':'0R'}.items():
    if parts[ref] != value:
        raise ValueError(f'{ref}: wrong part')
print('PASS: revised power, amplifier, switch, reference, supervisor and feedback pin mapping; PCM5102A retained.')
