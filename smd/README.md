# DPI-1S – SMD varianta DPI-1 pro osazení v JLCPCB

**DPI-1S** je karta [DPI-1](../README.md) pro SAPI-1 celá v SMD, aby ji mohl osadit výrobce (JLCPCB) a uživatel
dopájel jen konektor sběrnice FRB TY 517 62 11. Zapojení je stejné jako u DPI-1 rev 1.2 a firmware také
([SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), `.uf2` pro DPI-1, karta se hlásí jako DPI-1).

![DPI-1S](docs/DPI-1S_3d.png)

## Stav

| | |
|---|---|
| Návrh | **rev 1.2** (2026-11-05, číslo revize jako DPI-1 rev 1.2, podle které je): schéma, výběr dílů, deska naroutovaná (DRC 0 chyb, 0 nespojených). |
| Výroba a oživení | 5 kusů z JLCPCB 2026-11-18. Deska č. 1 na stole (bez SAPI, před zapájením FRB) v pořádku, 2 z 5 se ohlásí na USB, 3 ne (podezření na pájení). Postup a výsledky: [docs/oziveni.md](docs/oziveni.md) |
| Výrobní data | [production/](production/README.md): gerbery, BOM a CPL pro JLCPCB (deska i osazení) |
| Firmware | stejný jako DPI-1 (verze 0.5.3 a novější) |

## Proti DPI-1

- **Pico 2 W připájený jako SMD modul** (castellated), USB-C na přední hraně (na ploškách TP2/TP3 modulu, s ochranou
  ESD) a tlačítko BOOTSEL vedle RESET.
- **Logika stejných typů v SMD pouzdrech:** SN74LVC245APWR, SN74HCT574PWR, SN74HCT273PWR (DPI-1: CD74HCT273E),
  SN74LS05DR, MCP100T-450I/TT.
- Boční SMD tlačítka s dlouhým hmatníkem (3,7 mm přes hranu, pro čelní panel 3 mm), boční LED, slot microSD jako
  DPI-1 rev 1.2.
- Bez měřicích lišt, měřicích oček a propojek CFG (CFG1 a CFG2 trvale H).
- Čtyři vrstvy: In1 GND, In2 +3V3, všechny součástky nahoře.

Podrobně v [docs/navrh.md](docs/navrh.md), díly se skladem v JLCPCB v [docs/dily.md](docs/dily.md),
schéma [docs/DPI-1S_schema.pdf](docs/DPI-1S_schema.pdf).

## Soubory

| Soubor / složka | Obsah |
|---|---|
| `DPI-1S.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru` | projekt v KiCadu 10 |
| `lib/` | knihovna DPI-1S: Pico 2 W SMD s ploškami TP a D, boční LED Lite-On LTST-S270, boční tlačítko Yuandi TS-1091C (konektor SAPI a FRB z `../lib`) |
| `production/` | výrobní data pro JLCPCB: zip gerberů, BOM a CPL, parametry objednávky |
| `docs/` | návrh, výběr dílů, schéma v PDF, obrázky |
| `tools/` | skripty: knihovna, schéma, porovnání s DPI-1, deska a routování ([tools/README.md](tools/README.md)) |

## Licence

Hardware je pod licencí **GNU GPL v3** ([../LICENSE](../LICENSE)). Autor: Martin Lukášek ([8bity.cz](https://8bity.cz)).
