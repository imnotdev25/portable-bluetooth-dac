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
    'U6':'GND SUM_R HP_RIGHT GND DAC_XSMT AMP_VSS AMP_CPN AMP_CPP V3V3 GND - HP_LEFT SUM_L GND',
    'U7':'UV_OK GND UV_SENSE UV_REF SYS', 'D9':'GND UV_REF -', 'R52':'SYS UV_REF',
    'U8':'GND RUN_EN RESET_BUTTON V3V3','R50':'V3V3 PWR_PB',
    'R30':'SYS UV_SENSE','R31':'UV_SENSE GND','R32':'UV_OK UV_SENSE','R33':'REG_EN UV_OK',
    'Q2':'USB_VBUS_RAW GND REG_EN','R13':'DAC_XSMT GND',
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
for pin, signal in {('U4','6'):'/PWR_PB', ('U4','9'):'/DAC_XSMT', ('U5','17'):'/DAC_XSMT', ('U3','6'):'/REG_EN'}.items():
    if nodes.get(pin) != signal:
        raise ValueError(f'{pin}: expected {signal}')
if set(parts) & {'U9','C43','C44','C45','Q3'} or len(set(parts) - {'BT1'}) != 92 or 'BT1' not in parts:
    raise ValueError('Unexpected hardware latch parts or fitted count')
for ref, value in {'U5':'PCM5102APWR','U6':'TPA6138A2PWR','U7':'MCP6541T-I/OT','U8':'STM811TW16F','R50':'100k','D9':'LM385-HLF-1.2V','R42':'10k 1%','R48':'0R'}.items():
    if parts[ref] != value:
        raise ValueError(f'{ref}: wrong part')
print('PASS: GPIO34 wake, default-low shared mute, hardware UV/USB inhibit, feedback and 92 fitted components plus bare cell pads.')
