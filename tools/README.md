# Pomocné skripty (generování rev 1.0)

Schéma a DPS rev 1.0 byly vygenerovány skripty. **Další úpravy už se dělají přímo v KiCadu.**
Opětovné spuštění skriptů přepíše ruční změny.

| Skript | Spouštět | Účel |
|---|---|---|
| `gen_lib.py` | `python tools/gen_lib.py` | Projektová knihovna `lib/SAPI.kicad_sym` (symbol sběrnice SAPI_Bus_62) a `lib/SAPI.pretty` (footprint FRB TY 517 6211) |
| `gen_sch.py` | `python tools/gen_sch.py` | Schéma `DPI-1.kicad_sch` z popisu zapojení (netlist v kódu) |
| `gen_pcb.py` | `"C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py` | DPS: obrys s výřezem pro anténu, rozmístění, sítě |
| `route.py` | KiCad python: `route.py export x.dsn` / `route.py import x.ses` | Export pro Freerouting, import výsledku, GND polygony |
| `sexpr.py` | – | Parser S-výrazů KiCad |

Autorouting: Freerouting 2.4.1 (`java -jar freerouting.jar -de x.dsn -do x.ses -mp 60`), vyžaduje Javu 21+
(např. přenosná Temurin JRE).
