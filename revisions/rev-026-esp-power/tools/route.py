import json,re,subprocess,shutil
from pathlib import Path
D=Path('/tmp/dac26');r=Path('revisions/rev-026-esp-power');f=r/'portable-dac-a3.kicad_pcb';q=r/'verification/drc.json';k='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3'
def drc():subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--all-track-errors','--schematic-parity','--severity-all','--format','json','-o',str(q),str(f)],capture_output=True,check=True);return json.loads(q.read_text())
def prune():
 for i in range(90):
  j=drc();ids={o['uuid'] for v in j['violations'] for o in v['items'] if o['description'].startswith(('Via [','Track ['))};
  if not ids:return j
  s=f.read_text();t=re.sub(r'(?ms)^\t\((?:segment|via)\b.*?^\t\)\n',lambda m:'' if re.search(r'\(uuid "([^"]+)"',m[0])[1] in ids else m[0],s);assert s!=t;f.write_text(t)
 raise RuntimeError('pruning did not converge')
j=prune();assert not j['violations'] and not j['schematic_parity'];print('seed opens',len(j['unconnected_items']),flush=True);shutil.copyfile(f,D/'seed.pcb');subprocess.run([k,'-c','import wx,sys;app=wx.App(False);import pcbnew as p;b=p.LoadBoard(sys.argv[1]);assert p.ExportSpecctraDSN(b,sys.argv[2])',str(f),str(D/'board.dsn')],check=True);p=D/'board.dsn';s=p.read_text();i=s.index('    (class kicad_default');e=s.index('\n  )\n  (wiring',i);a=s[i:e].replace('(width 250)','(width 200)');rails='/USB_VBUS_RAW /VBUS /CELL_POS /CELL_NEG /SYS /V3V3';
if '(class POWER' not in a:
 for n in rails.split():a=re.sub(re.escape(n)+r'(?=\s)','',a)
 a+=f'\n    (class POWER {rails} (circuit (use_via "Via[0-1]_600:300_um")) (rule (width 800) (clearance 200)))'
s=s[:i]+a+s[e:];i=s.index('(boundary');e=s.index(')',i);s=s[:i]+s[i:e].replace('108000','107650').replace('43000','43350').replace('-95000','-94650').replace('-50000','-50350')+s[e:];s=s.replace('(type route)','(type protect)');p.write_text(s);jar='/tmp/dac-routing.gucPwo/router.jar';java='/opt/homebrew/opt/openjdk@25/bin/java';
(D/'routes.ses').unlink(missing_ok=True)  # Never accept a previous run's SES.
with (D/'freeroute.log').open('w') as out:subprocess.run([java,'-Djava.awt.headless=true','-Xmx2g','-jar',jar,'-de',str(p),'-do',str(D/'routes.ses'),'--gui.enabled=false','--api_server.enabled=false','--usage_and_diagnostic_data.disable_analytics=true','--router.neck_width_um=200','--router.max_threads=2','--router.autorouter.max_passes=24','--router.optimizer.enabled=false'],check=True,stdout=out,stderr=out,timeout=120)
subprocess.run([k,'-c','import wx,sys;app=wx.App(False);import pcbnew as p;b=p.LoadBoard(sys.argv[1]);assert p.ImportSpecctraSES(b,sys.argv[2]);assert p.SaveBoard(sys.argv[1],b)',str(f),str(D/'routes.ses')],capture_output=True,check=True);j=drc();
if all(v['type'] in ('track_dangling','via_dangling') for v in j['violations']):j=prune()
print('final',[(k,len(j[k])) for k in ('violations','schematic_parity','unconnected_items')]);print([v['items'] for v in j['unconnected_items']][:3]);assert not any(j[k] for k in ('violations','schematic_parity','unconnected_items'))
