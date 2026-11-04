# Výrobní data DPI-1 (JLCPCB)

**Rev 1.2 (2026-11-04) je navržená, její výrobní data se vygenerují před vydáním.** Gerbery a zip v této složce
jsou zatím rev 1.0. BOM pro Mouser (`DPI-1_BOM_Mouser.csv`) je už pro rev 1.2, `.xlsx` je objednávka rev 1.0.

`DPI-1_rev1.0_JLCPCB_gerber.zip` nahrát na https://cart.jlcpcb.com/quote (obsah zipu je i ve složce `gerber/`).

## Parametry objednávky

| Parametr | Hodnota |
|---|---|
| Base material | FR-4 |
| Layers | 4 (rev 1.2; rev 1.0 2), skladba podle JLCPCB (standardní JLC04161H-7628) |
| Dimensions | 150 × 140 mm (načte se ze zipu) |
| PCB Thickness | 1.6 mm |
| Min via hole / diameter | 0.3 mm / 0.6 mm (použito 0.35 / 0.7) |
| Min track / spacing | 6/6 mil (použito 0.15 mm nejmenší, typicky 0.25 / 0.2) |
| Inner copper | 0.5 oz (plochy GND a +5V / +3V3, bez cest) |
| Surface finish | HASL lead-free (nebo ENIG kvůli SMD microSD) |
| Castellated / Gold fingers | ne |
| Mark on PCB | „Remove Mark“, nebo nechat náhodně |

## Obsah

- Gerber: F/B Cu, F/B Mask, F/B Silkscreen (s odečtenou maskou), F/B Paste, Edge.Cuts (Protel přípony, bez X2)
- Vrtání: Excellon mm, `DPI-1-PTH.drl` (prokovené), `DPI-1-NPTH.drl` (2× M1,6 pro konektor FRB)
- Mapy vrtání (`*-drl_map.gbr`), job file

Osazení se dělá ručně (vše THT, jen microSD SMD). Slot microSD (Hirose DM3AT-SF-PEJM5) má JLCPCB jako díl
C114218, takže jde nechat osadit i u JLCPCB (jediný SMD díl).

## BOM pro Mouser

`DPI-1_BOM_Mouser.csv` se nahrává do Mouser BOM Tool (https://www.mouser.com/bom/), `DPI-1_BOM_Mouser.xlsx` je
Martinova verze z objednávky (2026-10-17). Obsahuje i díly, které
nejsou ve schématu: patice DIP, dutinkové lišty pod Pico a propojky. Generuje se skriptem
`python tools/gen_bom.py` z polí Manufacturer, MPN a Mouser ve schématu.

- Objednací čísla byla ověřena vyhledáváním 2026-10. Některá (CD74HCT273E, SC1634, odporové sítě Bourns, Yageo
  4k7/680R) jen podle shodné řady, potvrdí je košík Mouseru.
- Konektor FRB TY 517 62 11 Mouser nemá, je třeba ho sehnat jinde.
- Elektrolyty 5 mm mají rozteč 2,0 mm, footprint je na to upravený.
- Nová čísla rev 1.2 ověřená na cz.mouser.com 2026-11-04: 798-DM3AT-SF-PEJM5 (16 001 ks, 90,50 Kč),
  603-MFR-25FBF52-10K (110 301 ks), 80-C322C221J1G (C16, 844 ks). 330R a 4k7 jsou z objednávky rev 1.0.
- Rev 1.2: R6 (330R v /RTL) se montuje nastojato (rozteč 2,54 mm). R7 (pull-down /RES) je volitelný.
  C16 (220 pF na /INT1) se neosazuje a v BOM není; kdo ho chce: KEMET C322C221J1G5TA (Mouser 80-C322C221J1G).

Regenerace (KiCad 10):
```
kicad-cli pcb export gerbers DPI-1.kicad_pcb -o production/gerber --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask --no-x2 --check-zones
kicad-cli pcb export drill DPI-1.kicad_pcb -o production/gerber/ --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format gerberx2
```
