#!/bin/sh
# Rebuild DPI-1.kicad_pcb from the schematic: placement, Freerouting, GND pours, silk, DRC.
# WARNING: overwrites the PCB (all manual changes are lost).
# Needs: JAVA (Java 25+) and FREEROUTING (freerouting-2.4.x.jar) environment variables.
set -e
cd "$(dirname "$0")/.."
KI="/c/Program Files/KiCad/10.0/bin"
TMP="${TMP:-/tmp}"
"$KI/python.exe" tools/gen_pcb.py
"$KI/python.exe" tools/route.py export "$TMP/dpi1.dsn"
# Freerouting is not deterministic: retry until everything is routed (max 4 attempts)
for attempt in 1 2 3 4; do
  "$JAVA" -jar "$FREEROUTING" -de "$TMP/dpi1.dsn" -do "$TMP/dpi1.ses" -mp 100 --gui.enabled=false > "$TMP/freerouting.log" 2>&1
  res=$(grep -E "Auto-routing stage completed" "$TMP/freerouting.log" | sed 's/.*final score/final score/')
  echo "attempt $attempt: $res"
  echo "$res" | grep -q "(0 unrouted" && break
done
"$KI/python.exe" tools/route.py import "$TMP/dpi1.ses"
"$KI/python.exe" tools/silk.py
"$KI/kicad-cli.exe" pcb drc DPI-1.kicad_pcb --schematic-parity --refill-zones --save-board -o "$TMP/drc.rpt" > /dev/null
grep -E "Found" "$TMP/drc.rpt"
