"""Build a prototype handoff from the saved KiCad project. Requires KiCad CLI 10,
KiCad's Python (set KICAD_PYTHON), and a C compiler. Output must not exist.
"""

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
STEM = 'portable-dac-a3'
PCB = ROOT / (STEM + '.kicad_pcb')
SCH = PCB.with_suffix('.kicad_sch')
LAYERS = 'F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


def cli(*args):
    run('kicad-cli', *args)


def build(out):
    if out.exists():
        raise FileExistsError(f'Refusing to overwrite {out}')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / 'handoff'
        plots = stage / 'gerbers'
        plots.mkdir(parents=True)
        # DRC checks saved zones; do not silently change the design being shipped.
        cli('pcb','drc','--all-track-errors','--schematic-parity','--severity-all','--exit-code-violations','--format','json','-o',stage/'drc.json',PCB)
        cli('sch','erc','--exit-code-violations','--format','json','-o',stage/'erc.json',SCH)
        run(os.environ.get('KICAD_PYTHON', sys.executable),ROOT/'verify_signal_copper.py')
        run(sys.executable,ROOT/'check_charger.py')
        run(sys.executable,ROOT/'verify_revision.py')
        for name in ('status_led', 'power_button'):
            test = Path(tmp)/name
            run(os.environ.get('CC','cc'),'-std=c11','-Wall','-Wextra','-Werror',ROOT/f'firmware/test_{name}.c','-o',test)
            run(test)
        cli('pcb','export','gerbers','--check-zones','-l',LAYERS,'-o',plots,PCB)
        cli('pcb','export','drill','--excellon-oval-format','route','--excellon-units','mm','--excellon-separate-th','--generate-report','--report-path',stage/'drill-report.txt','-o',plots,PCB)
        cli('pcb','export','ipcd356','-o',stage/'board-test.ipc',PCB)
        cli('pcb','export','pos','--side','both','--format','csv','--units','mm','--exclude-dnp','-o',stage/'placement-mm.csv',PCB)
        cli('sch','export','bom','--fields','Reference,Value,Footprint,${DNP}','--labels','Ref,Value,Footprint,DNP','-o',stage/'engineering-bom.csv',SCH)
        job_path = plots / (STEM + '-job.gbrjob')
        try:
            job = json.loads(job_path.read_text())
        except (OSError, ValueError) as exc:
            raise ValueError(f'Cannot read Gerber job manifest {job_path}: {exc}') from exc
        expect = {'.gtl','.gbl','.gts','.gbs','.gtp','.gbp','.gto','.gbo','.gm1'}
        paths = [plots / f['Path'] for f in job['FilesAttributes']]
        if len(paths)!=9 or {f.suffix for f in paths} != expect or not all(f.stat().st_size for f in paths):
            raise ValueError('Missing manufacturing layer')
        for kind in ('PTH','NPTH'):
            if not (plots/f'{STEM}-{kind}.drl').stat().st_size:
                raise ValueError(f'Missing {kind} drill')
        with (stage/'engineering-bom.csv').open() as f:
            bom = {x['Ref']: x for x in csv.DictReader(f)}
        with (stage/'placement-mm.csv').open() as f:
            placed = {x['Ref']: x for x in csv.DictReader(f)}
        if (any(row['DNP'] for row in bom.values()) or bom['R48']['Value'] != '0R'
            or placed['R48']['Val'] != '0R' or placed['R48']['Side'] != 'bottom'):
            raise ValueError('Expected fitted R48 in charge-evaluation BOM and placement')
        if len(bom) != 92 or {'U9','C43','C44','C45','Q3'} & (set(bom)|set(placed)):
            raise ValueError('Unexpected latch components or BOM size')
        for ref, value in {'U5':'PCM5102APWR', 'U6':'TPA6138A2PWR', 'U7':'MCP6541T-I/OT',
                           'U8':'STM811TW16F', 'R50':'100k', 'D9':'LM385-HLF-1.2V'}.items():
            if bom[ref]['Value'] != value or placed[ref]['Val'] != value:
                raise ValueError(f'{ref}: expected Rev 028 part {value}')
        for ref in ('SW1', 'SW5'):
            if (bom[ref]['Footprint'] != 'Button_Switch_THT:SW_PUSH_6mm_H5mm'
                or bom[ref]['Value'] != '6x6x5mm tactile NO'
                or placed[ref]['Package'] != 'SW_PUSH_6mm_H5mm'):
                raise ValueError(f'{ref} must use the shared through-hole switch')
        # Keep both R48 apertures in the original KiCad paste export.
        paste = plots/(STEM+'-B_Paste.gbp')
        raw = paste.read_text()
        if len(re.findall(r'(?m)^%TO\.C,R48\*%\n(?:X-?\d+Y-?\d+D03\*\n){2}%TD\*%$', raw)) != 1:
            raise ValueError('Missing or unexpected R48 stencil apertures')
        shutil.copyfile(ROOT/'ASSEMBLY.md',stage/'ASSEMBLY.md')
        with ZipFile(stage/'portable-dac-rev-028-REVIEW-ONLY.zip','w',ZIP_DEFLATED) as z:
            for f in sorted(plots.iterdir()):
                z.write(f, f.name)
        files = sorted(f for f in stage.rglob('*') if f.is_file())
        (stage/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(stage)}\n' for f in files))
        stage.rename(out)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 build_handoff.py NEW_OUTPUT_DIRECTORY')
    build(Path(sys.argv[1]).resolve())
