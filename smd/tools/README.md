# Skripty DPI-1S

Spouštět z kořene repa SAPI_DPI-1. Skripty používají pomocné moduly z `../tools/` (`sexpr.py`, `gen_sch.py`).

| Skript | Spouštět | Účel |
|---|---|---|
| `gen_lib.py` | `python smd/tools/gen_lib.py` | Knihovna `smd/lib/DPI-1S.kicad_sym` (Pico 2 W s ploškami TP1–TP6, D1–D3) a `smd/lib/DPI-1S.pretty` (boční LED Lite-On LTST-S270, Pico 2 W SMD bez RF keep-outu za koncem modulu) |
| `gen_sch.py` | `python smd/tools/gen_sch.py` | Schéma `smd/DPI-1S.kicad_sch`: zapojení DPI-1 rev 1.2 s SMD díly a poli Manufacturer, MPN, LCSC |
| `net_compare.py` | `python smd/tools/net_compare.py` | Porovnání netlistu DPI-1S s DPI-1 rev 1.2 (díly, hodnoty, sítě vývodů, odpory jednotlivě) |
| `gen_pcb.py` | KiCad python: `"C:/Program Files/KiCad/10.0/bin/python.exe" smd/tools/gen_pcb.py` | DPS: obrys, rozmístění, sítě, vnitřní plochy GND (In1) a +3V3 (In2) |
| `rules.py` | – | Pravidla a třídy sítí (jemnější než DPI-1 kvůli TSSOP) |
| `route.py` | KiCad python: `route.py export x.dsn` / `route.py import x.ses` / `route.py zones` | Export pro Freerouting, import výsledku (zamčené prokovy do rovin zůstanou), plochy GND na F.Cu a B.Cu |
| `silk.py` | KiCad python | Označení dílů na potisku |
| `gen_jlc.py` | `python smd/tools/gen_jlc.py` | Výrobní data do `smd/production/`: gerbery, vrtání, zip, BOM a CPL ve formátu JLCPCB (bez J1 a DNP) |
| `dsn_planes.py` | `python smd/tools/dsn_planes.py x.dsn` | V DSN pro Freerouting vyřadí sítě GND a +3V3, prokovy do rovin převede na keep-outy |
| `stitch.py` | KiCad python: `stitch.py fanout` / `stitch.py stitch` | Prokovy plošek GND a +3V3 do rovin před routováním, po něm doplnění a prošívání GND |
| `patch_vbus.py` | KiCad python | Po routování spojí druhou plošku VBUS konektoru USB-C (B4/A9), pokud zůstala nespojená |
| `build_pcb.sh` | `JAVA=... FREEROUTING=... TMP=... ./smd/tools/build_pcb.sh` | Celá DPS znovu: `gen_pcb.py`, `stitch.py fanout`, export, `dsn_planes.py`, Freerouting, import, `stitch.py stitch`, `patch_vbus.py`, potisk, DRC. **Přepíše desku.** |

Freerouting 2.4.1 a Java 25 (přenosná Temurin JRE) jsou na PC autora v `E:\SAPI_GIT\Tools\`:

```sh
JAVA=E:/SAPI_GIT/Tools/jdk-25.0.5+8-jre/bin/java.exe \
FREEROUTING=E:/SAPI_GIT/Tools/freerouting-2.4.1/freerouting-2.4.1.jar \
TMP=$TEMP ./smd/tools/build_pcb.sh
```
