# SAPI_DPI-1
Deska připojení Raspberry Pi Pico pro počítačový systém SAPI-1.

**DPI-1** je karta na vnitřní sběrnici SAPI-1 (ARB-1C, CPU deska JPR-1V se Z80) s modulem
**Raspberry Pi Pico 2 W** (RP2350 + WiFi). Pico má přístup ke všem adresám A0–A15, datům D0–D7 a strobům
/MR, /MW, /IOR, /IOW. Umí vkládat WAIT, generovat přerušení /INT0 a /INT1 (NMI), resetovat SAPI (/RTL),
ovládat MAP1 a MAP2 a převzít sběrnici jako bus master (/HOLD, /HLDA). Na desce je i slot microSD.
Logika je v DIL pouzdrech (74LVC245, 74HCT574/273, 74LS05).

**Hardware:** rev 1.0 je vyrobená a ověřená v SAPI-1. **Rev 1.2** (2026-11-04, výrobní data hotová, zatím nevyrobená):
čtyřvrstvá deska (vnitřní vrstvy zem a napájení), slot microSD push-push, 330 Ω v sérii s /RTL, pull-down na /RES
a místo pro kondenzátor na /INT1. Signálové cesty a firmware stejné jako u rev 1.0
([docs/navrh.md](docs/navrh.md), oddíl Rev 1.2). Výrobní data a BOM pro Mouser: [production/](production/README.md).

![DPI-1](docs/DPI-1_3d.png)

<img src="docs/DPI-1_karta.png" alt="DPI-1 shora, konektor dole" width="300"> <img src="docs/DPI-1_ikona.svg" alt="Ikona DPI-1 pro web" width="120">

Render shora s konektorem FRB dole (`docs/DPI-1_karta.png`) a ikona karty pro web firmwaru (`docs/DPI-1_ikona.svg`).

- Hardware: KiCad 10, projekt `DPI-1.kicad_pro`. Projektová knihovna v `lib/`.
- **Souhrn a jak navázat: [docs/SOUHRN.md](docs/SOUHRN.md)**
- Návrh, mapa GPIO a pravidla pro firmware: [docs/navrh.md](docs/navrh.md)
- Podklady (pinout sběrnice, formát karty, mapa I/O, DTR-1, MZPico): [docs/podklady.md](docs/podklady.md)
- Schéma PDF: [docs/DPI-1_schema.pdf](docs/DPI-1_schema.pdf), BOM: [docs/DPI-1_BOM.csv](docs/DPI-1_BOM.csv)
- **Firmware:** [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), společný s DPI-1L (překlad
  `-DDPI_BOARD=DPI1`), verze 0.4.0 (2026-10-20). Deska je od 2026-10-17 oživená a běží v SAPI: emulace karet a Repository API
  (soubory na microSD), Wi-Fi, bus master do celé paměti (nahrání a spuštění programu z PC přes NMI), přerušení /INT0
  (i IM 2 s vektorem), okno paměti, emulace karty RAM-1V a kontrola, že fyzické karty z `[bench]` v rámu opravdu jsou (`bench check`).
  Od 2026-10-19 (verze 0.4.0): RAM podle zapnutých karet, přidávání a odebírání karet (i na webu), dva kusy DPP-1, IDE-1,
  DSM-1 a RAM disků, řadiče disket s DMA **FDC-1 a MFC-1A** (DMA bus masterem), studený start (Z80 čeká ve WAIT,
  dokud DPI nenaběhne) a menu ECMONu po každém zapnutí SAPI. Od 2026-10-20: MCP server pro Claude Code a **`bench test`**,
  skutečný test fyzických karet v rámu bus masterem (paměti s obrazcem a monoskopem, ZRMD-1 se zálohou, zvuk, sériové
  linky, klávesnice), ověřený na všech kartách, paměti i March C- a na Z80 v plné rychlosti. RAM disk zapisuje na SD z kopie
  a nejpozději 4 s po změně. Na webu je i paměť SAPI (výpis, zápis, nahrání a spuštění programu) a obraz AND-1V a CGA-1V
  z videopaměti jako PNG, a **lehký debugger**: program SAPI zastavený přes NMI, registry a jejich změna, body
  přerušení a krokování, disassembler Zilog / Intel 8080 (bez změny PIO). Emulovaný RAM disk RMD-1 chodí i se systémy
  ZPS-4 (CP/M R. Peřiny z RPD-1 a FDC-1, ELIS). Repository API a síťová část vycházejí z
  [MZPico-firmware](https://github.com/MZPico/MZPico-firmware) a Unicardu.

Inspirace: [SAPI_DTR-1](https://github.com/mlukasek/SAPI_DTR-1),
[MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board),
[MZPico-800-Deluxe-Board](https://github.com/MZPico/MZPico-800-Deluxe-Board).
