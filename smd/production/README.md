# Výrobní data DPI-1S (JLCPCB, deska i osazení)

**Rev 1.2 (2026-11-05).** Deska a osazení u JLCPCB (https://cart.jlcpcb.com/quote):

| Soubor | Kam |
|---|---|
| `DPI-1S_rev1.2_JLCPCB_gerber.zip` | gerbery a vrtání (obsah je i ve složce `gerber/`) |
| `DPI-1S_rev1.2_BOM_JLCPCB.csv` | BOM pro osazení (Comment, Designator, Footprint, JLCPCB Part #) |
| `DPI-1S_rev1.2_CPL_JLCPCB.csv` | souřadnice dílů (Designator, Mid X, Mid Y, Layer, Rotation) |

JLCPCB osadí všechno kromě **J1, konektoru FRB TY 517 62 11** (THT, v BOM není, dopájí uživatel; Mouser ho nemá,
sehnat jinde) a **C16** (220 pF na /INT1, neosazuje se, DNP).

## Deska

| Parametr | Hodnota |
|---|---|
| Base material | FR-4 |
| Layers | 4, skladba podle JLCPCB (standardní JLC04161H-7628) |
| Dimensions | 150 × 140 mm (načte se ze zipu) |
| PCB Thickness | 1.6 mm |
| Min via hole / diameter | 0.3 mm / 0.6 mm |
| Min track / spacing | 0.15 / 0.15 mm (cesty většinou 0.2 mm) |
| Inner copper | 0.5 oz (plochy GND a +3V3, bez cest) |
| Surface finish | ENIG (rovné plošky pro TSSOP 0,65 mm a modul Pico), případně HASL lead-free |
| Via covering | Tented (prokovy zakryté maskou, 29 jich je pod modulem Pico) |
| Castellated / Gold fingers | ne |
| Mark on PCB | „Remove Mark“, nebo nechat náhodně |

## Osazení (PCBA)

| Parametr | Hodnota |
|---|---|
| Assembly side | Top (všechny SMD díly jsou nahoře) |
| PCBA Qty | podle počtu desek (nejméně 2) |
| PCBA Type | podle nabídky JLCPCB: Pico 2W je u JLCPCB díl s rentgenovou kontrolou spojů |
| Tooling holes | Added by JLCPCB |
| Confirm Parts Placement | **Yes**: JLCPCB pošle náhled osazení k odsouhlasení |

**Natočení dílů:** CPL má natočení z KiCadu. V náhledu osazení u JLCPCB zkontrolovat hlavně:
- polaritu: pin 1 obvodů U1–U13, katodu D1 (SS14) a LED D3 a D4 (pad 1 = katoda, světlo k přední hraně);
- modul Pico 2 W A1: USB k vnitřku desky, anténa nad výřezem u přední hrany;
- USB-C J3 a boční tlačítka SW1–SW3 otvorem / hmatníkem k přední hraně, slot microSD J2 otvorem k přední hraně.

Kde náhled ukazuje díl otočený, opravit natočení v CPL (nebo v náhledu JLCPCB), ne na desce.

## Díly

Sklad JLCPCB ověřený 2026-11-05 (podrobně a s náhradami v [../docs/dily.md](../docs/dily.md)). Basic díly bez
příplatku, za každý jiný Extended díl (12 druhů) se platí poplatek za zavedení do osazovacího automatu.

| Díl | LCSC | Knihovna | Sklad |
|---|---|---|---|
| Raspberry Pi Pico 2W (A1) | C42394205 | Extended | **13** |
| SN74LVC245APWR (U1–U6) | C7848 | Extended | 29 802 |
| SN74HCT574PWR (U7, U8) | C2652839 | Extended | 3 715 |
| SN74HCT273PWR (U9) | C484754 | Extended | 2 045 |
| SN74LS05DR (U10, U11) | C6798 | Extended | **60** |
| MCP100T-450I/TT (U12) | C134467 | Extended | 345 |
| USBLC6-2SC6 (U13) | C7519 | Extended | 46 772 |
| Hirose DM3AT-SF-PEJM5 (J2) | C114218 | Extended | 17 469 |
| HRO TYPE-C-31-M-12 (J3) | C165948 | Extended | 153 437 |
| Lite-On LTST-S270KGKT / KSKT (D3 / D4) | C125113 / C133119 | Extended | 47 303 / 9 824 |
| Alps SKRTLAE010 (SW1–SW3) | C110293 | Extended | 35 670 |
| SS14, odpory 0603, pole 4 × 0603, kondenzátory | viz BOM | Basic | statisíce až miliony |

**Pico 2W má JLCPCB jen 13 kusů.** Na víc desek moduly předem koupit do vlastní knihovny dílů JLCPCB
(předobjednávka), přes Global Sourcing, nebo poslat vlastní (consignment). SN74LS05DR (2 na desku) stačí na 30 desek.

## Obsah gerberů

- Gerber: F/B Cu, In1/In2 Cu (`.g1`, `.g2`), F/B Mask, F/B Silkscreen (s odečtenou maskou), F/B Paste, Edge.Cuts
  (Protel přípony, bez X2)
- Vrtání: Excellon mm, `DPI-1S-PTH.drl` (prokovené, i úchyty USB-C), `DPI-1S-NPTH.drl` (2× M1,6 pro konektor FRB,
  kolíky tlačítek a USB-C)
- Mapy vrtání (`*-drl_map.gbr`), job file

## Regenerace

```
python smd/tools/gen_jlc.py
```

Skript vyexportuje gerbery a vrtání (`kicad-cli`, stejné volby jako u DPI-1, plochy přelité), zip, BOM ze schématu
(pole LCSC; bez J1 a bez DNP) a CPL z desky (`kicad-cli pcb export pos`, jen horní strana, bez DNP).
