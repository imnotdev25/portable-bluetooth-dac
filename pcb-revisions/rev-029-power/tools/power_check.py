"""Run from Rev 029 against fresh KiCad exports. Calculations are nominal estimates."""
import csv,math,xml.etree.ElementTree as ET,itertools
from pathlib import Path
n=ET.parse('verification/net.xml')
nodes={net.get('name'):set(p.get('ref')+'.'+p.get('pin') for p in net.findall('node')) for net in n.findall('.//nets/net')}
for net,pins in {
'RAW_POS':'BT1.1 Q4.3 Q5.1 R61.1','REV_GATE':'Q4.1 Q5.3 R58.1',
'CELL_NEG':'BT1.2 U2.6 Q1.2 Q1.3 C42.2 R58.2',
'CELL_POS':'U1.5 D6.2 R43.1 C41.1 Q4.2 Q5.2 R61.2',
'TEMP':'R59.2 R60.1 U1.1','NTC_LEAD':'RT1.1 R60.2',
'CHG_EN':'U1.8 R47.1 R48.2','PROG':'U1.2 R42.1','AUDIO_EN':'U10.3 R57.1 U4.37',
'AUDIO_3V3':'U10.5 U10.6 C9.1 C10.1 C11.1 C12.1 C22.1 C23.1 C26.1 U5.1 U5.8 U5.20 U6.9',
'MODE':'U3.7 R39.2','REG_EN':'U3.6 R33.1 Q2.3','CC1':'J6.A5 R40.1','CC2':'J6.B5 R41.1',
'SW_L1':'L1.1 U3.4','SW_L2':'L1.2 U3.2','DAC_XSMT':'R13.1 U4.9 U5.17 U6.5',
'CHG_GATE':'Q1.5 U2.3','DIS_GATE':'Q1.4 U2.1','PWR_PB':'R50.2 U4.6 SW1.1'}.items():
 assert nodes['/'+net]==set(pins.split()),net
for net,pins in {'GND':'R39.1 R47.2 RT1.2 R42.2 R57.2 U10.2 U3.3 U3.9 U3.11 Q2.2 R13.2','V3V3':'U3.1 U3.10 U10.1 U4.2 C46.1','SYS':'U3.5 U3.8 D6.1','VBUS':'U1.4 R59.1 R48.1','USB_VBUS_RAW':'Q2.1 J6.A9 J6.B9'}.items():
 assert set(pins.split())<=nodes['/'+net],net
bom={i['Ref']:i for i in csv.DictReader(open('bom.csv'))}
pos={i['Ref']:i for i in csv.DictReader(open('verification/placement.csv'))}
assert len(bom)==102 and {r for r in bom if bom[r]['DNP']}=={'R48'}
assert set(pos)==set(bom)-{'R48','RT1'}
for r in pos:assert pos[r]['Val']==bom[r]['Value'] and pos[r]['Package']==bom[r]['Footprint'].split(':')[1],r
for r,v in {'U3':'TPS63001DRCR','U10':'TPS22919DCKR','R47':'10k','R42':'10k 1%','R58':'100k','R59':'6.49k 1%','R60':'330R 1%','R39':'0R power save'}.items():assert bom[r]['Value']==v,r
report=Path('verification/copper.txt').read_text()
assert 'On-pad via drill review\n/RAW_POS' in report
assert all('1 groups ' in x for x in report.splitlines() if x.startswith('/'))
print('PASS power, charger, audio and polarity nets. 100 placed, remote RT1, R48 omitted.')
for limit in [.8,.45]:
 def trip(a,b,c,d):
  ntc=6490*a*limit/(1-limit)-330*b
  return 1/(1/298.15+math.log(ntc/(10000*c))/(3950*d))-273.15
 values=[trip(*p) for p in itertools.product([.99,1.01],repeat=4)]
 print('TEMP %.0f%% nominal %.2f C, passive-only corners %.2f to %.2f C'%(100*limit,trip(1,1,1,1),min(values),max(values)))
print('TEMP pin ratios, unplugged 100%%, sensor short %.2f%%, 25 C %.2f%%'%(100*330/6820,100*10330/16820))
for v in (4.0,3.6,3.15,3.0,2.5):
 print('SYS %.2f V input at 85%% efficiency, 500/650 mA out -> %.0f/%.0f mA'%(v,1650/(v*.85),2145/(v*.85)))
