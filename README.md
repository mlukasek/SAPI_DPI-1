# SAPI_DPI-1
Deska připojení Raspberry Pi Pico pro počítačový systém SAPI-1.

**DPI-1** je karta na vnitřní sběrnici SAPI-1 (ARB-1C, CPU deska JPR-1V se Z80) s modulem
**Raspberry Pi Pico 2 W** (RP2350 + WiFi). Pico má přístup ke všem adresám A0–A15, datům D0–D7 a strobům
/MR, /MW, /IOR, /IOW. Umí vkládat WAIT, generovat přerušení /INT0 a /INT1 (NMI), resetovat SAPI (/RTL),
ovládat MAP1 a MAP2 a převzít sběrnici jako bus master (/HOLD, /HLDA). Na desce je i slot microSD.
Logika je v DIL pouzdrech (74LVC245, 74HCT574/273, 74LS05).

![DPI-1](docs/DPI-1_top.png)

- Hardware: KiCad 10, projekt `DPI-1.kicad_pro`. Projektová knihovna v `lib/`.
- **Souhrn a jak navázat: [docs/SOUHRN.md](docs/SOUHRN.md)**
- Návrh, mapa GPIO a pravidla pro firmware: [docs/navrh.md](docs/navrh.md)
- Podklady (pinout sběrnice, formát karty, mapa I/O, DTR-1, MZPico): [docs/podklady.md](docs/podklady.md)
- Schéma PDF: [docs/DPI-1_schema.pdf](docs/DPI-1_schema.pdf), BOM: [docs/DPI-1_BOM.csv](docs/DPI-1_BOM.csv)
- Firmware (další krok) bude vycházet z [MZPico-firmware](https://github.com/MZPico/MZPico-firmware).

Inspirace: [SAPI_DTR-1](https://github.com/mlukasek/SAPI_DTR-1),
[MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board),
[MZPico-800-Deluxe-Board](https://github.com/MZPico/MZPico-800-Deluxe-Board).
