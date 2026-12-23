from pathlib import Path
from collections import Counter
import csv,hashlib,zipfile,json,re
root=Path(__file__).resolve().parents[1]
h=root/'review-cam'
for line in (h/'SHA256SUMS').read_text().splitlines():
 digest,name=line.split('  ')
 assert hashlib.sha256((h/name).read_bytes()).hexdigest()==digest,name
with zipfile.ZipFile(next(h.glob('*.zip'))) as z:
 assert z.testzip() is None and len(z.namelist())==12
 for name in z.namelist(): assert z.read(name)==(h/'gerbers'/name).read_bytes()
 assert json.loads(z.read(next(n for n in z.namelist() if n.endswith('.gbrjob'))))['GeneralSpecs']['ProjectId']['Revision']=='027'
 edge=z.read(next(n for n in z.namelist() if n.endswith('.gm1'))).decode()
 assert '%FSLAX46Y46*%' in edge and '%MOMM*%' in edge
 points=[(int(x)/1e6,int(y)/1e6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*',edge)]
 assert points==[(43,-50),(108,-50),(108,-85),(43,-85),(43,-50)]
 print('CAM manifest and 12 ZIP members verified. Closed 65 x 35 mm profile.')
def rows(path):
 with path.open() as f:return {x['Ref']:x for x in csv.DictReader(f)}
b=rows(h/'engineering-bom.csv')
p=rows(h/'placement-mm.csv')
assert b==rows(root/'sourcing/engineering-bom.csv')==rows(root.parent/'rev-026-esp-power/handoff/engineering-bom.csv')
assert len(b)==92 and b.keys()==p.keys()
assert all(p[k]['Val']==b[k]['Value'] and p[k]['Package']==b[k]['Footprint'].split(':')[1] for k in b)
print('92 entries match the Rev 026 BOM and Rev 027 placement',Counter(x['Side'] for x in p.values()))
for name in [h/'drc.json',root/'verification/refill.json']:
 d=json.loads(name.read_text())
 assert not any(d[k] for k in ('violations','unconnected_items','schematic_parity'))
assert not any(s['violations'] for s in json.loads((h/'erc.json').read_text())['sheets'])
print('Saved and refilled DRC, schematic parity, ERC clean.')
