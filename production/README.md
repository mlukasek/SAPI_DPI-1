# Výrobní data DPI-1 rev 1.0 (JLCPCB)

`DPI-1_rev1.0_JLCPCB_gerber.zip` nahrát na https://cart.jlcpcb.com/quote (obsah zipu je i ve složce `gerber/`).

## Parametry objednávky

| Parametr | Hodnota |
|---|---|
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | 150 × 140 mm (načte se ze zipu) |
| PCB Thickness | 1.6 mm |
| Min via hole / diameter | 0.3 mm / 0.6 mm (použito 0.35 / 0.7) |
| Min track / spacing | 6/6 mil (použito 0.15 mm nejmenší, typicky 0.25 / 0.2) |
| Surface finish | HASL lead-free (nebo ENIG kvůli SMD microSD) |
| Castellated / Gold fingers | ne |
| Mark on PCB | „Remove Mark“, nebo nechat náhodně |

## Obsah

- Gerber: F/B Cu, F/B Mask, F/B Silkscreen (s odečtenou maskou), F/B Paste, Edge.Cuts (Protel přípony, bez X2)
- Vrtání: Excellon mm, `DPI-1-PTH.drl` (prokovené), `DPI-1-NPTH.drl` (2× M1,6 pro konektor FRB)
- Mapy vrtání (`*-drl_map.gbr`), job file

Osazení se dělá ručně (vše THT, jen microSD SMD).

## BOM pro Mouser

`DPI-1_BOM_Mouser.csv` se nahrává do Mouser BOM Tool (https://www.mouser.com/bom/), `DPI-1_BOM_Mouser.xlsx` je
Martinova verze z objednávky (2026-10-17). Obsahuje i díly, které
nejsou ve schématu: patice DIP, dutinkové lišty pod Pico a propojky. Generuje se skriptem
`python tools/gen_bom.py` z polí Manufacturer, MPN a Mouser ve schématu.

- Objednací čísla byla ověřena vyhledáváním 2026-10. Některá (CD74HCT273E, SC1634, odporové sítě Bourns, Yageo
  4k7/680R) jen podle shodné řady, potvrdí je košík Mouseru.
- Konektor FRB TY 517 62 11 Mouser nemá, je třeba ho sehnat jinde.
- Elektrolyty 5 mm mají rozteč 2,0 mm, footprint je na to upravený.

Regenerace (KiCad 10):
```
kicad-cli pcb export gerbers DPI-1.kicad_pcb -o production/gerber --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask --no-x2 --check-zones
kicad-cli pcb export drill DPI-1.kicad_pcb -o production/gerber/ --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format gerberx2
```
