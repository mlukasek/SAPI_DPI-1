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
- Vrtání: Excellon mm, `DPI-1-PTH.drl` (prokovené), `DPI-1-NPTH.drl` (2× M1,6 konektor, 4× Ø3 montážní)
- Mapy vrtání (`*-drl_map.gbr`), job file

Osazení se dělá ručně (vše THT, jen microSD SMD), BOM viz `docs/DPI-1_BOM.csv`.

Regenerace (KiCad 10):
```
kicad-cli pcb export gerbers DPI-1.kicad_pcb -o production/gerber --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask --no-x2 --check-zones
kicad-cli pcb export drill DPI-1.kicad_pcb -o production/gerber/ --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format gerberx2
```
