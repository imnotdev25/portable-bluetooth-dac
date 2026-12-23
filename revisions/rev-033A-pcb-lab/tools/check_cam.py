"""Run at project root after KiCad plots, with Gerbonara 1.5.0."""
from pathlib import Path
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
import math,re,itertools,collections,zipfile,json,hashlib
p=Path("plots")
v=Path("verification")
files=sorted(x for x in p.glob('*') if x.suffix!='.gbrjob')
assert sorted(x.suffix for x in files)==sorted('.gtl .gbl .gts .gbs .gto .gbo .gm1 .drl .drl'.split())
spec=json.loads(next(p.glob('*.gbrjob')).read_text())['GeneralSpecs']
assert spec['LayerNumber']==2 and spec['ProjectId']['Revision']=='033A' and spec['BoardThickness']==1.6
for name in ('drc','refill'):
 drc=json.loads((v/(name+'.json')).read_text())
 assert not any(drc[k] for k in ('unconnected_items','schematic_parity','violations'))
def mask(s):
 ap={};pads=[];name=''
 for l in s.splitlines():
  if l.startswith('%TO.C,'):name=l.split(',')[1].split('*')[0]
  if l.startswith('%TD'):name=''
  m=re.fullmatch(r'%ADD(\d+)(\w+),(.+)\*%',l)
  if m:
   d,k,params=m.groups();params=list(map(float,params.split('X')))
   if k=='RoundRect':
    r=params[0];w=max(map(abs,params[1:9:2]));h=max(map(abs,params[2:9:2]))
    assert all(abs(abs(x)-w)<1e-7 for x in params[1:9:2]) and all(abs(abs(x)-h)<1e-7 for x in params[2:9:2])
   else:
    assert k in ('C','R','O')
    r=0 if k=='R' else min(params)/2
    w=params[0]/2-r;h=params[-1]/2-r
   ap[d]=(w,h,r)
  if re.fullmatch(r'D\d+\*',l):cur=l[1:-1]
  m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',l)
  if m:pads.append((int(m[1])/1e6,-int(m[2])/1e6,*ap[cur],name))
 assert len(pads)==s.count('D03*') and 'G36*' not in s and 'D01*' not in s
 gaps=[];merged=0
 for a,b in itertools.combinations(pads,2):
  x,y,w,h,r,n=a;u,z,i,j,t,m=b
  g=round(math.hypot(max(0,abs(x-u)-w-i),max(0,abs(y-z)-h-j))-r-t,6)
  if g<=0:
   assert n==m=='U4' and all(59<x<66 and 71<y<78 for x,y in (a[:2],b[:2])),(a,b)
   merged+=1
  else:gaps.append(g)
 assert min(gaps)>=.15
 print('Minimum separate mask gap',min(gaps),'mm. Overlapping opening pairs at U4 ground pad',merged)
cu=[];holes=[]
for f in files:
 s=f.read_text()
 data=(ExcellonFile if f.suffix=='.drl' else GerberFile).open(f)
 print(f.name,len(data.objects),'objects',data.bounding_box(MM))
 if f.suffix=='.gm1':
  assert len(data.objects)==4 and {(o.x1,o.y1) for o in data.objects}=={(43,-50),(108,-50),(43,-85),(108,-85)}
  assert all((o.x1,o.y1)==(data.objects[i-1].x2,data.objects[i-1].y2) for i,o in enumerate(data.objects))
  print('Closed rectangular outline, 65 x 35 mm at stroke centre')
 if f.suffix in ('.gts','.gbs'):mask(s)
 if f.suffix in ('.gto','.gbo'):
  assert re.findall(r'%ADD\d+C,([\d.]+)',s)==['0.150000']
  print('Silk stroke 0.15 mm')
 if f.suffix in ('.gtl','.gbl'):
  side='front' if f.suffix=='.gtl' else 'back'
  (v/(side+'-copper.svg')).write_text(str(data.to_svg()))
  (x,y),(a,b)=data.bounding_box(MM)
  assert min(x-43,y+85,108-a,-50-b)>=.3
  cu.append([o for o in data.objects if hasattr(o,'x') and hasattr(o,'y')])
 if f.suffix=='.drl':
  plated='NPTH' not in f.name
  assert len(data.objects)==(128 if plated else 5)
  for o in data.objects:
   d=o.aperture.diameter
   if hasattr(o,'x1'):
    assert plated and o.x1==o.x2
    x=o.x1;y=(o.y1+o.y2)/2;extra=abs(o.y1-o.y2)
    assert d==.8 and abs(extra-.6)<1e-6
   else:x,y,extra=o.x,o.y,0
   assert .35<=d<=6.3
   holes.append((x,y,d,extra,plated))
assert sum(z[2]==.35 for z in holes)==108
assert {(x,round(y,4)) for x,y,d,e,_ in holes if e}==set(itertools.product((77.68,86.32),(-52.6,-56.4)))
print('4 J6 plated slots 0.80 x 1.40 mm. All centres match 032A.')
min_hole=min(math.hypot(x-u,max(0,abs(y-z)-(e+j)/2))-(d+t)/2 for (x,y,d,e,_),(u,z,t,j,_) in itertools.combinations(holes,2))
print('Smallest finished hole edge gap %.6f mm'%min_hole)
assert min_hole>=.3-1e-6
for layer in cu:
 rings=[]
 for x,y,d,e,plated in holes:
  if not plated:continue
  pads=[]
  for o in layer:
   if math.hypot(o.x-x,o.y-y)>1e-6:continue
   (l,b),(r,t)=o.bounding_box(MM)
   pads.append(min(x-l,r-x,y-b-e/2,t-y-e/2)-d/2)
  assert pads,(x,y)
  if e:assert abs(max(pads)-.18)<1e-6
  rings.append(max(pads))
 assert min(rings)>=.15-1e-6,min(rings)
 print('128 plated drill and slot centres aligned to copper, min nominal ring %.3f mm'%min(rings))
z=Path('Rev-033A-PCB-LAB-Gerbers-REVIEW.zip')
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED) as a:
 for f in files:a.write(f,f.name)
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and len(a.namelist())==9
 for f in files:assert a.read(f.name)==f.read_bytes()
print('PASS',z,'9 matched files, SHA256',hashlib.sha256(z.read_bytes()).hexdigest())
