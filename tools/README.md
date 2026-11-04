# Pomocné skripty

Schéma a DPS rev 1.0 byly vygenerovány skripty. Schéma `gen_sch.py` drží aktuální (rev 1.2), jeho spuštění dá
stejný soubor. **Deska se upravuje přímo v KiCadu:** `gen_pcb.py` a `build_pcb.sh` dělají dvouvrstvou desku rev 1.0
a přepíšou ruční změny. Rev 1.2 vznikla z rev 1.0 skriptem `rev12_pcb.py`.

| Skript | Spouštět | Účel |
|---|---|---|
| `gen_lib.py` | `python tools/gen_lib.py` | Projektová knihovna `lib/SAPI.kicad_sym` (symbol sběrnice SAPI_Bus_62) a `lib/SAPI.pretty` (footprint FRB TY 517 6211) |
| `gen_sch.py` | `python tools/gen_sch.py` | Schéma `DPI-1.kicad_sch` z popisu zapojení (netlist v kódu) |
| `gen_pcb.py` | `"C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py` | DPS: obrys s výřezem pro anténu, rozmístění, sítě |
| `route.py` | KiCad python: `route.py export x.dsn` / `route.py import x.ses` | Export pro Freerouting, import výsledku, GND polygony |
| `sexpr.py` | – | Parser S-výrazů KiCad |
| `render_card.py` | `python tools/render_card.py` (Pillow) | Obrázek celé karty `docs/DPI-1_karta.png`, konektorem FRB dolů (doplní modely konektoru FRB, tlačítek a karty microSD do kopie desky; stejný skript jako v SAPI_DPI-1L) |
| `gen_bom.py` | `python tools/gen_bom.py` | BOM pro Mouser `production/DPI-1_BOM_Mouser.csv` (neosazené díly DNP vynechá) |
| `rev12_pcb.py` | KiCad python, `--dry` jen vypíše vývody slotu | Rev 1.0 → 1.2 na hotové desce (4 vrstvy, slot push-push, R6, R7, C16, bez přeroutování; popis v `docs/navrh.md`). Na desce rev 1.2 už nic neudělá. V pcbnew 10.0.8 mazat `BOARD.Delete`, ne `Remove`. |

Autorouting: Freerouting 2.4.1 (`java -jar freerouting.jar -de x.dsn -do x.ses -mp 60`), vyžaduje Javu 21+
(např. přenosná Temurin JRE).
