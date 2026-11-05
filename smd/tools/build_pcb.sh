#!/bin/sh
# Rebuild smd/DPI-1S.kicad_pcb from the schematic: placement, planes, fanout to the planes, Freerouting
# (signals), ground pours, stitching vias, silk, DRC.
# WARNING: overwrites the PCB (all manual changes are lost).
# Needs JAVA (Java 25) and FREEROUTING (freerouting-2.4.1.jar), e.g.
#   JAVA=E:/SAPI_GIT/Tools/jdk-25.0.5+8-jre/bin/java.exe
#   FREEROUTING=E:/SAPI_GIT/Tools/freerouting-2.4.1/freerouting-2.4.1.jar
set -e
cd "$(dirname "$0")/.."
KI="/c/Program Files/KiCad/10.0/bin"
TMP="${TMP:-/tmp}"
PASSES="${PASSES:-100}"
"$KI/python.exe" tools/gen_pcb.py
"$KI/python.exe" tools/stitch.py fanout          # vias of the GND / +3V3 pads to the planes (locked)
"$KI/python.exe" tools/route.py export "$TMP/dpi1s.dsn"
python tools/dsn_planes.py "$TMP/dpi1s.dsn"         # Freerouting routes the signals only
# Freerouting is deterministic: one run (if something stays unrouted, move a part a little in gen_pcb.py)
"$JAVA" -jar "$FREEROUTING" -de "$TMP/dpi1s.dsn" -do "$TMP/dpi1s.ses" -mp "$PASSES" --gui.enabled=false > "$TMP/freerouting_dpi1s.log" 2>&1
grep -E "Auto-routing stage completed" "$TMP/freerouting_dpi1s.log" | sed 's/.*final score/final score/'
"$KI/python.exe" tools/route.py import "$TMP/dpi1s.ses"
"$KI/python.exe" tools/stitch.py stitch          # remaining plane pads, GND stitching vias
"$KI/python.exe" tools/patch_vbus.py           # second VBUS pad of the USB-C, if left open
"$KI/python.exe" tools/silk.py
"$KI/kicad-cli.exe" pcb drc DPI-1S.kicad_pcb --schematic-parity --refill-zones --save-board -o "$TMP/drc_dpi1s.rpt" > /dev/null
grep -E "Found" "$TMP/drc_dpi1s.rpt"
# pcbnew saves CRLF, the repository keeps LF
python -c "import sys; p = sys.argv[1]; d = open(p, 'rb').read(); open(p, 'wb').write(d.replace(b'\r\n', b'\n'))" DPI-1S.kicad_pcb
