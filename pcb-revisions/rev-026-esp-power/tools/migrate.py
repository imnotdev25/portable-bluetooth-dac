from pathlib import Path
import re, uuid,sys, subprocess
from xml.etree.ElementTree import parse
base=Path('revisions/rev-025-cost-down');r=Path('revisions/rev-026-esp-power');f='portable-dac-a3';U=lambda key:str(uuid.uuid5(uuid.NAMESPACE_URL,f+'/'+key));removed={'U9','C43','C44','C45','Q3'}
s=(base/(f+'.kicad_sch')).read_text();lib=(base/'PortableDAC.kicad_sym').read_text();ids={U(ref+'/'+str(n)+'/'+kind) for ref in removed for n in range(1,15) for kind in ['wire','label','nc']};ss=[]
for l in s.splitlines():
 if l.startswith('(symbol (lib_id') and any(f'(property "Reference" "{ref}"' in l for ref in removed):continue
 if any(uid in l for uid in ids):continue
 for ref,num,old,new in [('R50',1,'UV_OK','V3V3'),('R50',2,'PWR_KILL','PWR_PB'),('U6',5,'RUN_EN','DAC_XSMT')]:
  if U(f'{ref}/{num}/label') in l:assert f'"{old}"' in l;l=l.replace(f'"{old}"',f'"{new}"')
 if U('U4/6/nc') in l:
  assert l.startswith('(no_connect (at 55.880 264.160)');l=f'(wire (pts (xy 55.880 264.160) (xy 50.800 264.160)) (stroke (width 0) (type default)) (uuid "{U("U4/6/wire")}"))\n(label "PWR_PB" (at 50.800 264.160 180) (effects (font (size 0.93 0.93)) (justify right bottom)) (uuid "{U("U4/6/label")}"))'
 ss.append(l)
s='\n'.join(ss)+'\n';pattern=r'\(pin passive line \(at -17\.780 -15\.240 0\) \(length 2\.54\) \(name "UNUSED"([^\n]*?)\(number "6"';
def rename(x):
 old='(pin passive line (at -17.780 -15.240 0) (length 2.54) (name "UNUSED"';assert x.count(old)==1;return x.replace(old,old.replace('passive','input').replace('UNUSED','GPIO34'))
s=rename(s).replace('(rev "025")','(rev "026")').replace('Rev 025 - cost-down simulator pilot. No real cell; verify D9 pinout, U9 sourcing and bench behavior.','Rev 026 - POWER to GPIO34: tap to wake, hold for firmware standby. Battery simulator only.');lib=rename(lib);(r/(f+'.kicad_sch')).write_text(s);(r/'PortableDAC.kicad_sym').write_text(lib)
subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o','/tmp/dac26/net.xml',str(r/(f+'.kicad_sch'))],check=True); x=parse('/tmp/dac26/net.xml');nn={(i.get('ref'),i.get('pin')):n.get('name') for n in x.findall('.//nets/net') for i in n.findall('node')};assert nn['U4','6']=='/PWR_PB' and nn['U6','5']=='/DAC_XSMT';s=(base/(f+'.kicad_pcb')).read_text();
def fp(m):
 b=m[0];ref=re.search(r'\(property "Reference" "([^"\n]+)',b)[1];
 if ref in removed:return ''
 def pad(z):
  t=z[0];num=re.search(r'\(pad "([^"]*)"',t)[1];net=nn.get((ref,num));return re.sub(r'\(net "[^"]*"\)',f'(net "{net}")',t) if net else t
 return re.sub(r'(?ms)^\t\t\(pad .*?^\t\t\)',pad,b)
s=re.sub(r'(?ms)^\t\(footprint .*?^\t\)',fp,s);s=re.sub(r'(?ms)^\t\((?:segment|via)\b.*?^\t\)\n',lambda m:'' if re.search(r'\(net "/(?:PWR_PB|ON_TIME|OFF_TIME|PWR_KILL)"',m[0]) else m[0],s);s=s.replace('(rev "025")','(rev "026")').replace('cost-down simulator pilot','ESP standby simulator pilot');(r/(f+'.kicad_pcb')).write_text(s)
