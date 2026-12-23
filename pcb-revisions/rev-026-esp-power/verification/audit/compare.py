from pathlib import Path
import zipfile,csv,re,collections,hashlib
a=Path(__file__).resolve().parent
h=a.parents[1]/'handoff'
r=a/'rebuild'
for line in (h/'SHA256SUMS').read_text().splitlines():
 sha,name=line.split('  ')
 assert hashlib.sha256((h/name).read_bytes()).hexdigest()==sha,name
print('Manifest OK')
z=zipfile.ZipFile(next(h.glob('*.zip')))
assert z.testzip() is None and sorted(z.namelist())==sorted(p.name for p in (r/'gerbers').iterdir())
def clean(data):
 return re.sub(rb'2026-12-22[T ]\d\d:\d\d:\d\d',b'TIME',data)
for name in z.namelist():
 assert z.read(name)==(h/'gerbers'/name).read_bytes(),name
 assert clean(z.read(name))==clean((r/'gerbers'/name).read_bytes()),name
print('ZIP and all 12 CAM files match after timestamp normalization')
for name in ['engineering-bom.csv','placement-mm.csv','board-test.ipc','ASSEMBLY.md']:
 assert (h/name).read_bytes()==(r/name).read_bytes(),name
print('BOM, placement, IPC and assembly match')
def load(f):return {x['Ref']:x for x in csv.DictReader(f.open())}
b=load(h/'engineering-bom.csv'); p=load(h/'placement-mm.csv')
print('Missing',b.keys()-p.keys(),'Extra',p.keys()-b.keys(),collections.Counter(x['Side'] for x in p.values()))
assert b==load(h.parent/'sourcing/engineering-bom.csv')
assert all(p[k]['Val']==b[k]['Value'] and p[k]['Package']==b[k]['Footprint'].split(':')[1] for k in b)
print('Sourcing BOM and placement values/packages OK')
import xml.etree.ElementTree as ET
w=zipfile.ZipFile(next(h.parent.glob('*.xlsx')))
def rows(i):
 return [[''.join(x.itertext()) for x in r] for r in ET.fromstring(w.read(f'xl/worksheets/sheet{i}.xml')).findall('.//{*}row')[1:]]
assert {x[0]:x[1:3] for x in rows(5)}=={k:[v['Value'],v['Footprint']] for k,v in b.items()}
refs=[]
for row in rows(2):
 keys=row[0].split(', ')
 assert len(keys)==int(row[3]) and all(b[k]['Footprint']==row[2] for k in keys),row[:4]
 refs.extend(keys)
refs.extend(row[0] for row in rows(4))
assert sorted(refs)==sorted(b)
print('Workbook engineering entries, buying quantities, footprints and owned coverage OK')
