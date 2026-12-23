from collections import Counter,defaultdict
from pathlib import Path
import pcbnew as p
b=p.LoadBoard(str(Path(__file__).resolve().parents[1]/'portable-dac-a3.kicad_pcb'))
c=b.GetConnectivity()
outline=next(i for i in b.GetDrawings() if i.GetLayer()==p.Edge_Cuts)
print('Edge centerline mm',abs(outline.GetEnd().x-outline.GetStart().x)/1e6,abs(outline.GetEnd().y-outline.GetStart().y)/1e6)
tracks=list(b.GetTracks())
vias=[t for t in tracks if isinstance(t,p.PCB_VIA)]
print('Via diameter/drill mm',Counter((v.GetWidth(p.F_Cu)/1e6,v.GetDrillValue()/1e6) for v in vias))
print('On-pad via drill review')
for pad in b.GetPads():
 if pad.GetAttribute()!=p.PAD_ATTRIB_SMD:continue
 for v in vias:
  if pad.GetBoundingBox().Inflate(v.GetDrillValue()//2).Contains(v.GetPosition()):
   if pad.GetEffectiveShape(pad.GetLayer()).Collide(p.SHAPE_CIRCLE(v.GetPosition(),v.GetDrillValue()//2)):
    print(pad.GetParentFootprint().GetReference(),pad.GetNumber(),v.GetPosition())
for n in ('/RAW_POS','/AUDIO_3V3','/AUDIO_GATE','/AUDIO_GATE_N','/SYS','/V3V3','/REG_FB','/UV_OK','/GND','/CELL_POS','/CELL_NEG','/VBUS','/USB_VBUS_RAW','/SW_L1','/SW_L2','/I2S_DIN','/I2S_LRCK','/I2S_BCK'):
 pins=[i for i in b.GetPads() if i.GetNetname()==n]
 seen=set()
 groups=[]
 for t in pins:
  if t.m_Uuid.AsString() in seen:continue
  items=list(c.GetConnectedItems(t)); seen.update(i.m_Uuid.AsString() for i in items)
  groups.append([i.GetParentFootprint().GetReference()+'.'+i.GetNumber() for i in items if isinstance(i,p.PAD)])
 lengths=defaultdict(float)
 for t in tracks:
  if t.GetNetname()==n and not isinstance(t,p.PCB_VIA):lengths[t.GetWidth()/1e6]+=t.GetLength()/1e6
 print(n,len(pins),'pads',len(groups),'groups',groups if len(groups)>1 else '', 'width:length in mm',{k:round(v,2) for k,v in lengths.items()})
