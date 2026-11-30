# DPI-1S – SMD varianta DPI-1 pro osazení v JLCPCB

**DPI-1S** je karta [DPI-1](../README.md) pro SAPI-1 celá v SMD, aby ji mohl osadit výrobce (JLCPCB) a uživatel
dopájel jen konektor sběrnice FRB TY 517 62 11. Zapojení je stejné jako u DPI-1 rev 1.2 a firmware také
([SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), `.uf2` pro DPI-1, karta se hlásí jako DPI-1).

![DPI-1S](docs/DPI-1S_3d.png)

## Stav

| | |
|---|---|
| Návrh | **rev 1.2** (2026-11-05, číslo revize jako DPI-1 rev 1.2, podle které je): schéma, výběr dílů, deska naroutovaná (DRC 0 chyb, 0 nespojených). |
| Výroba a oživení | 5 kusů z JLCPCB 2026-11-18. **Deska č. 1 s konektorem FRB v SAPI-1: hardwarový test vše PASS** (2026-11-20), Wi-Fi a web v pořádku; neověřené zůstaly jen výstupy MAP1/MAP2. Kusy 2–5 čekají na kontrolu a opravu pájení: 1 z nich se ohlásí na USB, 3 ne. Postup a výsledky: [docs/oziveni.md](docs/oziveni.md) |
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

## Součástky

Všechno kromě konektoru FRB osadí JLCPCB podle
[production/DPI-1S_rev1.2_BOM_JLCPCB.csv](production/DPI-1S_rev1.2_BOM_JLCPCB.csv) (čísla dílů JLCPCB / LCSC):

| Ks | Pozice | Díl | Pouzdro | JLCPCB |
|---:|---|---|---|---|
| 1 | A1 | SC1633 (Pico 2 W) | RaspberryPi_Pico_2_W_SMD | C42394205 |
| 1 | C1 | 22u/25V | C_1206_3216Metric | C12891 |
| 1 | C2 | 10u/25V | C_0805_2012Metric | C15850 |
| 12 | C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C15 | 100n | C_0603_1608Metric | C14663 |
| 1 | D1 | SS14 | D_SMA | C2480 |
| 1 | D3 | LTST-S270KGKT | LED_LiteOn_LTST-S270 | C125113 |
| 1 | D4 | LTST-S270KSKT | LED_LiteOn_LTST-S270 | C133119 |
| 1 | J2 | DM3AT-SF-PEJM5 | microSD_HC_Hirose_DM3AT-SF-PEJM5 | C114218 |
| 1 | J3 | TYPE-C-31-M-12 | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | C165948 |
| 2 | R1, R4 | 1k | R_0603_1608Metric | C21190 |
| 1 | R2 | 4k7 | R_0603_1608Metric | C23162 |
| 1 | R5 | 680 | R_0603_1608Metric | C23228 |
| 1 | R6 | 330R | R_0603_1608Metric | C23138 |
| 1 | R7 | 10k | R_0603_1608Metric | C25804 |
| 2 | R8, R9 | 5k1 | R_0603_1608Metric | C23186 |
| 3 | RN1, RN3, RN4 | 10k | R_Array_Convex_4x0603 | C29718 |
| 1 | RN2 | 4k7 | R_Array_Convex_4x0603 | C1980 |
| 3 | SW1, SW2, SW3 | TS-1091C-A9B3-D2 | SW_Yuandi_TS-1091C_Horizontal_H7.5 | C2874589 |
| 6 | U1, U2, U3, U4, U5, U6 | SN74LVC245APWR | TSSOP-20_4.4x6.5mm_P0.65mm | C7848 |
| 2 | U7, U8 | SN74HCT574PWR | TSSOP-20_4.4x6.5mm_P0.65mm | C2652839 |
| 1 | U9 | SN74HCT273PWR | TSSOP-20_4.4x6.5mm_P0.65mm | C484754 |
| 2 | U10, U11 | SN74LS05DR | SOIC-14_3.9x8.7mm_P1.27mm | C6798 |
| 1 | U12 | MCP100T-450I/TT | SOT-23-3 | C134467 |
| 1 | U13 | USBLC6-2SC6 | SOT-23-6 | C7519 |

- **Dopájí uživatel:** J1, konektor FRB TY 517 62 11 (THT). Mouser ho nemá, mají ho místní prodejci.
- **Neosazuje se:** C16 (220 pF na /INT1, DNP).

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
