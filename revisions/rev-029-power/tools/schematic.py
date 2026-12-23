from pathlib import Path
import re,uuid,subprocess,json
r=Path(__file__).resolve().parents[1]
b=r.parent/'rev-028-65x35'
stem='portable-dac-a3'
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,stem+'/'+x))
s=(b/(stem+'.kicad_sch')).read_text()
lib=(b/'PortableDAC.kicad_sym').read_text()
nets={'U1':{1:'TEMP'},'R39':{1:'GND'},'BT1':{1:'RAW_POS'},'U5':{1:'AUDIO_3V3',8:'AUDIO_3V3',20:'AUDIO_3V3'},'U6':{9:'AUDIO_3V3'}}
for i in [9,10,11,12,22,23,26]:nets['C'+str(i)]={1:'AUDIO_3V3'}
for ref,pins in nets.items():
 for pin,n in pins.items():
  h=uid(f'{ref}/{pin}/label')
  if ref=='BT1':h='e83cd940-bd55-50cc-a3be-ca3dac704e41'
  s,count=re.subn(r'\(label "[^"]+"(?= [^\n]*'+h+')',f'(label "{n}"',s)
  assert count==1,(ref,pin)
s=s.replace('(rev "028")','(rev "029")').replace('(paper "A2")','(paper "User" 750 420)').replace('Rev 026','Rev 029').replace('R48 fitted: charger enabled for battery simulator only. Cell not qualified.','R48 DNP. Charge inhibited pending cell and donor qualification.').replace('TEMP grounded: no cell-temperature sensing. USB inhibits playback in hardware.','RT1 on cell. USB inhibits playback in hardware.').replace('TPS63031DSKR','TPS63001DRCR').replace('Texas_DSK0010A','Texas_DRC0010J').replace('0R forced PWM','0R power save')
s='\n'.join(l.replace('(dnp no)','(dnp yes)') if '"Reference" "R48"' in l else l.replace('"100k"','"10k"') if '"Reference" "R47"' in l else l for l in s.splitlines())
gpio='(pin passive line (at 17.780 -20.320 180) (length 2.54) (name "UNUSED"'
assert s.count(gpio)==1
lib,s=[v.replace(gpio,gpio.replace('passive','output').replace('UNUSED','GPIO23')) for v in [lib,s]]
def label(x,y,n,side):
 if n=='-':return f'(no_connect (at {x:.3f} {y:.3f}) (uuid "{uid(str(x)+str(y))}"))'
 x2=x+side*5.08
 return f'(wire (pts (xy {x:.3f} {y:.3f}) (xy {x2:.3f} {y:.3f})) (stroke (width 0) (type default)) (uuid "{uid(str(x)+str(y)+n)}"))\n(label "{n}" (at {x2:.3f} {y:.3f} {0 if side==1 else 180}) (effects (font (size 0.93 0.93)) (justify {"left" if side==1 else "right"} bottom)) (uuid "{uid(str(x2)+str(y)+n)}"))'
s=re.sub(r'\(no_connect \(at 91.440 269.240\).*',label(91.44,269.24,'AUDIO_EN',1),s)
defs=[];add=[];placements={}
for y,title in [(23,'AUDIO POWER  /  GPIO23'),(145,'REVERSE BATTERY BLOCK'),(270,'CELL TEMPERATURE  /  CHARGE HOLD')]:
 add.append(f'(text "{title}" (at 660 {y} 0) (effects (font (size 1.65 1.65))) (uuid "{uid(title)}"))')
def define(name,pins):
 x=f'(symbol "{name}" (pin_names (offset 0.508)) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "{name[0]}" (at 0 8 0) (effects (font (size 1 1)))) (property "Value" "{name}" (at 0 10 0) (effects (font (size 1 1)))) (symbol "{name}_0_1" (rectangle (start -10.16 5.08) (end 10.16 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "{name}_1_1"'
 for i,(pn,typ,dx,dy) in enumerate(pins):
  x+=f' (pin {typ} line (at {dx} {dy} {0 if dx<0 else 180}) (length 2.54) (name "{pn}" (effects (font (size 1 1)))) (number "{i+1}" (effects (font (size 0.8 0.8)))))'
 defs.append(x+'))')
switch=[('IN','power_in',-12.7,2.54),('GND','power_in',-12.7,0),('ON','input',-12.7,-2.54),('NC','no_connect',12.7,-2.54),('QOD','passive',12.7,0),('OUT','power_out',12.7,2.54)]
fet=[('G','input',-12.7,2.54),('S','passive',-12.7,-2.54),('D','passive',12.7,2.54)]
define('U_AUDIO',switch);define('Q_P',fet)
two=[('',None,-6.35,0),('',None,6.35,0)]
def part(ref,val,kind,fp,signals,x,y,place,pins=two,dnp=False):
 h=uid(ref+'/029'); placements[ref]=[fp,val,h,place]
 t=f'(symbol (lib_id "PortableDAC:{kind}") (at {x:.3f} {y:.3f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{h}")'
 for i,(k,v) in enumerate([('Reference',ref),('Value',val),('Footprint',fp),('Datasheet','')]):
  t+=f' (property "{k}" "{v}" (at {x:.3f} {y-11.43+i*2.54:.3f} 0) (effects (font (size 1 1)) {"(hide yes)" if i>=2 else ""}))'
 for i,((_,_,dx,dy),n) in enumerate(zip(pins,signals.split()),1):
  t+=f' (pin "{i}" (uuid "{uid(ref+"/029/"+str(i))}"))'
  add.append(label(x+dx,y-dy,n,1 if dx>0 else -1))
 add.append(t+f' (instances (project "{stem}" (path "/71cea872-1b8f-5836-86de-cbb53f0d8363" (reference "{ref}") (unit 1)))))')
res='Resistor_SMD:R_0603_1608Metric';so='Package_TO_SOT_SMD:SOT-23'
part('U10','TPS22919DCKR','U_AUDIO','Package_TO_SOT_SMD:SOT-363_SC-70-6','V3V3 GND AUDIO_EN - AUDIO_3V3 AUDIO_3V3',660.4,50.8,(77.8,75.2,0,1),switch)
part('R57','100k','R',res,'AUDIO_EN GND',660.4,81.28,(73.4,76.8,0,1))
part('C46','1u X7R 10V','C','Capacitor_SMD:C_0603_1608Metric','V3V3 GND',660.4,111.76,(76.3,71.9,90,1))
part('Q4','AO3401A pass','Q_P',so,'REV_GATE CELL_POS RAW_POS',660.4,172.72,(97.3,62.4,90,1),fet)
part('Q5','AO3401A sense','Q_P',so,'RAW_POS CELL_POS REV_GATE',660.4,203.2,(103,58.95,0,1),fet)
part('R58','100k','R',res,'REV_GATE CELL_NEG',660.4,233.68,(99.95,57.8,90,1))
part('R61','1M','R',res,'RAW_POS CELL_POS',660.4,254,(99.6,54.75,-90,0))
part('R59','6.49k 1%','R',res,'VBUS TEMP',660.4,299.72,(65,54.9,90,1))
part('R60','330R 1%','R',res,'TEMP NTC_LEAD',660.4,330.2,(62.7,54.9,90,1))
part('RT1','10k 1% B3950 isolated cell NTC','R','PortableDAC:NTC_Leads_P2mm','NTC_LEAD GND',660.4,360.68,(62.6,51.75,0,0))
(r/'tools/parts.json').write_text(json.dumps(placements,indent=2))
(r/'PortableDAC.kicad_sym').write_text(lib.rstrip()[:-1]+'\n'+'\n'.join(defs)+'\n)')
s=s.replace('(lib_symbols ','(lib_symbols '+'\n'.join(x.replace('(symbol "','(symbol "PortableDAC:',1) for x in defs)+'\n')
(r/(stem+'.kicad_sch')).write_text(s.rstrip()[:-1]+'\n'+'\n'.join(add)+'\n)\n')
