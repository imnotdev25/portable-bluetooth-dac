"""Run with Python 3 from this directory after tools/test.sh for each option."""
from pathlib import Path
import csv, re, json, hashlib, zipfile
from decimal import Decimal
from collections import defaultdict
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parent
for d in sorted(root.glob('[AB]-TPS*')):
 a=d.name[0]=='A'
 rev='032'+d.name[0]
 src=list(csv.DictReader((d/'bom.csv').open()))
 lines=[]
 held={'U4':'Owned breakout requires verified bare N4 module recovery','U1':'Donor 4056H unknown suffix, pinout and exposed pad','U2':'Donor DW01S identity and thresholds uncertain','Q1':'Donor 8205A, confirm TSSOP-8 and common drain pinout','J6':'Owned six-contact USB-C, check USB4125 land pattern, anchors and both CC pins'}
 check={'D4':'Alternate manufacturer and package to confirm','J4':'Check actual header pitch and keyed orientation','J3':'Check PJ-205 drawing and TRS contact continuity','D9':'Confirm exact reference pinout and voltage grade'}
 for row in src:
  r=row['Ref']
  price=row['Robu_Unit_INR']
  stock=row['Robu_Stock']
  sku=row['Robu_SKU']
  cost=''
  if r in held:status='Reuse pending';note=held[r]
  elif row['DNP']:status='DNP';note='Omit marked parts'
  elif not price:status='Missing quote';note='Search link only'
  elif stock.startswith('OOS'):status='Out of stock';note='No alternate approved'
  elif r in check:status='Check fit';note=check[r]
  elif sku in ('572312','572299','572261','662888'):
   status='Pack / reel';note='Confirm minimum order, tolerance and pack price'
  elif sku=='618182':
   status='Budget';note='One pack of 10 covers both switches'
   if r=='SW1':cost=price
   else:cost='0.00'
  else:
   status='Budget';cost=price;note='Candidate from recorded Robu listing, reconfirm'
  lines.append([r,row['Value'],row['Footprint'],1,sku,price,stock,'Included per record' if price else 'Unknown',status,cost,note,row['Robu_URL']])
 with (d/'costs.csv').open('w',newline='') as f:
  w=csv.writer(f)
  w.writerow(['Ref','Value','Footprint','Qty','SKU or lookup','Quoted INR per unit or pack','Recorded stock','GST','Status','Included INR','Compatibility and exclusions','Robu URL'])
  w.writerows(sorted(lines,key=lambda l:(l[8],l[0])))
 budget=sum(Decimal(l[9]) for l in lines if l[9])
 print(rev, budget, len(lines))
 bystat=defaultdict(list)
 for l in lines:bystat[l[8]].append(l[0])
 (d/'costs.md').write_text(f"""# Rev {rev} · one-board Robu estimate

**₹{budget:.2f} incomplete** including recorded GST. Shipping, battery, PCB, assembly and all lines below without an included amount are extra. This is a planning subtotal using the saved Robu prices, not a checkout quote. [Line items with SKUs and links](costs.csv) cover every row of the [KiCad BOM](bom.csv). Each reference needs one unit unless marked DNP. A single ₹19 pack for SW1 and SW5 is counted once. Prices and stock may have changed.

| Excluded group | References |
|---|---|
"""+''.join(f"| {s} | {', '.join(rs)} |\n" for s,rs in bystat.items() if s!='Budget')+"""
Recheck all catalog matches and package sizes before ordering. U4 uses the bare ESP32-WROOM-32E-N4 footprint. The owned breakout cannot be mounted intact. Do not substitute N8 price or a 6-pin MOSFET for the specified devices. The external 500 mAh cell and wired connection have no quote. The 1% divider and protection resistor requirements still apply when a low-cost pack lacks a stated tolerance. No donor or alternate is qualified by this estimate.
""")
 def nets(p):
  return {t.get('ref')+'.'+t.get('pin'):e.get('name') for e in ET.parse(p/'verification/net.xml').findall('.//nets/net') for t in e.findall('node') if not t.get('ref').startswith('#')}
 old=nets(root.parent/'rev-031-adjustable'/d.name);new=nets(d)
 changes={k:(old.get(k,'-'),new.get(k,'-')) for k in sorted(old.keys()|new.keys()) if old.get(k)!=new.get(k)}
 assert not changes, changes
 assert not any(row['DNP'] for row in src)
 assert {x['Ref']:x['Value'] for x in src if x['Ref'] in ['R42','R48']}=={'R42':'5.00k 1%','R48':'0R'}
 assert new['R48.1']=='/VBUS' and new['R48.2']==new['U1.8']=='/CHG_EN'
 assert new['R42.1']==new['U1.2']=='/PROG' and new['R42.2']=='/GND'
 with (d/'verification/net-changes.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['Pin','Rev 031'+d.name[0],'Rev '+rev])
  for pin,pair in changes.items():w.writerow([pin,*pair])
 for name in ['drc','refill']:
  j=json.loads((d/f'verification/{name}.json').read_text())
  assert not any(j[k] for k in ('violations','unconnected_items','schematic_parity'))
 assert 'Errors 0  Warnings 0' in (d/'verification/erc.rpt').read_text()
 assert new['U1.1']=='/GND' and new['U7.4']=='/UV_OK' and new['U3.'+('8' if a else '10')]=='/REG_FB'
 assert not ({'/TEMP','/NTC_LEAD'} & set(new.values()))
 assert len(src)==(107 if a else 108)
