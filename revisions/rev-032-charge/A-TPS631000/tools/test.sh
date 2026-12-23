#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
: "${KICAD_PYTHON:=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}"
f=portable-dac-a3
kicad-cli sch erc --exit-code-violations --severity-all -o verification/erc.rpt "$f.kicad_sch"
kicad-cli sch export netlist --format kicadxml -o verification/net.xml "$f.kicad_sch"
kicad-cli sch export bom --fields 'Reference,Value,Footprint,${DNP},Robu_SKU,Robu_Stock,Robu_Unit_INR,Robu_URL' --labels 'Ref,Value,Footprint,DNP,Robu_SKU,Robu_Stock,Robu_Unit_INR,Robu_URL' -o bom.csv "$f.kicad_sch"
for run in drc refill; do
  opts=()
  if [[ $run == refill ]]; then opts+=(--refill-zones); fi
  kicad-cli pcb drc --exit-code-violations --all-track-errors --schematic-parity --severity-all --format json "${opts[@]}" -o verification/$run.json "$f.kicad_pcb"
done
kicad-cli pcb export pos --side both --format csv --units mm --exclude-dnp -o verification/placement.csv "$f.kicad_pcb"
"$KICAD_PYTHON" tools/inspect_board.py >verification/copper.txt
"$KICAD_PYTHON" verify_signal_copper.py
python3 tools/power_check.py
d=$(mktemp -d)
for t in power_button status_led; do
 cc -std=c11 -Wall -Wextra -Werror firmware/test_$t.c -o "$d/$t"
 "$d/$t"
done
