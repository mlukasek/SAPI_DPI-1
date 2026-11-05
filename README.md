# SAPI_DPI-1
Deska připojení Raspberry Pi Pico pro počítačový systém SAPI-1.

**DPI-1** je karta na vnitřní sběrnici SAPI-1 (ARB-1C, CPU deska JPR-1V se Z80) s modulem
**Raspberry Pi Pico 2 W** (RP2350 + WiFi). Pico má přístup ke všem adresám A0–A15, datům D0–D7 a strobům
/MR, /MW, /IOR, /IOW. Umí vkládat WAIT, generovat přerušení /INT0 a /INT1 (NMI), resetovat SAPI (/RTL),
ovládat MAP1 a MAP2 a převzít sběrnici jako bus master (/HOLD, /HLDA). Na desce je i slot microSD.
Logika je v DIL pouzdrech (74LVC245, 74HCT574/273, 74LS05).

Jednodušší verze bez logických obvodů, jen pro I/O porty: [SAPI_DPI-1L](https://github.com/mlukasek/SAPI_DPI-1L).
SMD varianta k osazení přímo u výrobce (uživatel dopájí jen konektor FRB): [DPI-1S](smd/README.md) v podsložce `smd/`,
zatím nevyrobená.

![DPI-1](docs/DPI-1_3d.png)

<img src="docs/DPI-1_karta.png" alt="DPI-1 shora, konektor dole" width="300"> <img src="docs/DPI-1_ikona.svg" alt="Ikona DPI-1 pro web" width="120">

Render shora s konektorem FRB dole a ikona karty pro web firmwaru (`docs/DPI-1_ikona.svg`). Obrázek karty i 3D
náhledy v `docs/` dělá `python tools/render_card.py`: doplní modely konektoru, tlačítek, karty microSD a obvody
do patic.

## Stav

| | |
|---|---|
| Hardware | **rev 1.2** (2026-11-04): čtyřvrstvá deska (vnitřní vrstvy zem a napájení), slot microSD push-push, 330 Ω v sérii s /RTL, pull-down na /RES a místo pro kondenzátor na /INT1. Výrobní data hotová, deska zatím nevyrobená. Signálové cesty jsou stejné jako u **rev 1.0**, která je vyrobená a od 2026-10-17 běží v SAPI-1 ([docs/navrh.md](docs/navrh.md), oddíl Rev 1.2). |
| Firmware | [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), společný s DPI-1L, verze **0.5.3** (2026-10-28, [vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases/tag/v0.5.3) s `.uf2`, vzorovou SD kartou a programy pro CP/M). Rev 1.2 nepotřebuje jiný firmware než rev 1.0. |
| Výrobní data | [production/](production/README.md): gerbery pro JLCPCB, BOM pro Mouser |
| DPI-1S | SMD varianta pro osazení v JLCPCB, [smd/](smd/README.md): rev 1.2 (2026-11-05), schéma, deska a výrobní data pro JLCPCB hotové, zatím nevyrobená |

## Co karta umí

S firmwarem [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware) (podrobně v jeho README):

- **emulace karet SAPI-1** z obrazů na microSD, bez změny softwaru SAPI: řadiče disket RPD-1, FDC-1 a MFC-1A (DMA bus
  masterem), PMD32-SD na DPP-1, IDE-1, sériové karty DSM-1 / DSM-1V a DSP-1 (linky přes telnet a USB), kazeta,
  RAM disky ZRD-1V / ZRMD-1 a RMD-1, hodiny, tiskárna; i celá paměťová karta RAM-1V;
- **úložiště souborů** na microSD pro programy pod CP/M (Repository API jako Unicard, `DPI.COM`) a **síť** přes Wi-Fi
  (síťová hra BomberNet);
- **bus master do celé paměti**: nahrání a spuštění programu z PC, záloha fyzického RAM disku, test karet v rámu,
  obraz obrazovek AND-1V a CGA-1V;
- **přerušení** /INT0 (IM 1, IM 2) a NMI, **lehký debugger** programu v SAPI (registry, body přerušení, krokování);
- ovládání **webem** (`http://dpi.local/`), telnetem a konzolí na USB, MCP server pro Claude Code.

## Vlastnosti desky

- **Formát SAPI:** karta 150 × 140 mm do rámu SAPI-1, konektor FRB TY 517 6211 (klíč C6), čtyři vrstvy.
  Součástky THT, logika v DIL v paticích, jen slot microSD je SMD.
- **Pico 2 W v patici** u přední hrany, anténa nad výřezem v desce. S Pico v dutinkových lištách se do vedlejšího
  slotu karta nevejde. Kdo chce obsadit i vedlejší slot, Pico zapájí nebo použije nízké lišty.
- **Sběrnice:** adresy, data a stroby přes 74LVC245 (napájené 3,3 V, vstupy snesou 5 V), adresy pro bus master
  z 74HCT574, řídicí latch 74HCT273, výstupy na sběrnici (WAIT, /INT0, /INT1, /RTL, /HOLD, MAP1, MAP2) přes 74LS05
  s otevřeným kolektorem. Stavový registr čte /RES, /HLDA, /AEN, MAP1, MAP2, tlačítko a propojky.
- **Ovládání a měření:** tlačítka RESET Pico (SW1) a BTN (SW2), LED (D3 uživatelská, D4 napájení), propojky CFG1 a CFG2,
  měřicí lišty na straně sběrnice (J5–J8) a u Pico (J3, J4), měřicí očka +5 V, +3V3 a GND.
- **microSD** na SPI1 (GP26–GP28), CS trvale aktivní (stejně jako MZPico).
- **Napájení** ze sběrnice přes Schottkyho diodu, USB může být připojené současně (konzole, nahrávání firmwaru).

## Výroba a osazení

1. **Deska:** [production/README.md](production/README.md) (zip gerberů pro JLCPCB, parametry objednávky). Čtyřvrstvá
   FR-4 1,6 mm, HASL bez olova nebo ENIG. Slot microSD (jediný SMD díl) jde nechat osadit u JLCPCB.
2. **Součástky:** [production/DPI-1_BOM_Mouser.csv](production/DPI-1_BOM_Mouser.csv) pro Mouser BOM Tool, včetně patic,
   lišt a propojek. Konektor FRB TY 517 6211/62 Mouser nemá, mají ho místní prodejci.
   C16 (220 pF na /INT1) se neosazuje. R7 (pull-down /RES) je volitelný.
3. **Osazení** ručně: microSD jako první, obvody do patic, Pico zatím mimo patici. Bez Pico zkontrolovat zkraty +5 V
   a +3,3 V proti GND.
4. **Firmware:** z [vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases/tag/v0.5.3) soubor
   `dpi-0.5.3-DPI-1.uf2`. Podržet BOOTSEL na Pico, připojit USB a soubor přetáhnout na disk `RP2350`.
5. **SD karta:** obsah `DPI_SD_DEMO-0.5.3.zip` z téhož vydání zkopírovat do kořene microSD (FAT32 nebo exFAT). Wi-Fi se nastaví
   v `/DPI/SECRET.INI`, návod je v `README.TXT` na kartě.
6. Do vypnutého SAPI zasunout a zapnout. Konzole na USB (`status`, `help`), web `http://dpi.local/`.

## Struktura repozitáře

| Soubor / složka | Obsah |
|---|---|
| `DPI-1.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | projekt v KiCadu 10 (zdroj pravdy) |
| `lib/` | projektová knihovna: konektor sběrnice SAPI, footprint FRB TY 517 6211 |
| `production/` | výrobní data rev 1.2 (gerbery, vrtání, zip pro JLCPCB), BOM pro Mouser |
| `docs/` | schéma v PDF, BOM, obrázky, návrh a rozhodnutí, rešerše |
| `tools/` | skripty: schéma, BOM, obrázky (aktuální), deska rev 1.0 a routování, přechod na rev 1.2 (`rev12_pcb.py`) |
| `smd/` | DPI-1S, SMD varianta: projekt, knihovna, dokumentace a skripty ([smd/README.md](smd/README.md)) |

### Dokumentace

- [docs/navrh.md](docs/navrh.md): návrh, mapa GPIO, bity latche, stavový registr, pravidla pro firmware, rev 1.2.
- [docs/SOUHRN.md](docs/SOUHRN.md): souhrn práce, stav, otevřené body, historie oživení.
- [docs/podklady.md](docs/podklady.md): pinout sběrnice, formát karty, mapa I/O a paměti, DTR-1, MZPico.
- [docs/DPI-1_schema.pdf](docs/DPI-1_schema.pdf): schéma, [docs/DPI-1_BOM.csv](docs/DPI-1_BOM.csv): BOM.

## Úpravy návrhu

Deska se upravuje ručně v KiCadu 10. Schéma generuje `python tools/gen_sch.py` (drží se aktuální). Skripty
`gen_pcb.py` a `build_pcb.sh` vytvořily dvouvrstvou desku rev 1.0 a **přepíšou ruční změny**, na hlavní soubory
projektu je nespouštějte. Rev 1.2 vznikla skriptem `rev12_pcb.py` z rev 1.0 ([tools/README.md](tools/README.md)).
BOM pro Mouser: `python tools/gen_bom.py`. Gerbery: příkazy `kicad-cli` v [production/README.md](production/README.md).

## Licence a poděkování

Hardware je pod licencí **GNU GPL v3** ([LICENSE](LICENSE)), stejně jako firmware.

Inspirace: [SAPI_DTR-1](https://github.com/mlukasek/SAPI_DTR-1),
[MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board),
[MZPico-800-Deluxe-Board](https://github.com/MZPico/MZPico-800-Deluxe-Board). Repository API a síťová část firmwaru
vycházejí z [MZPico-firmware](https://github.com/MZPico/MZPico-firmware) a Unicardu. Podklady o SAPI-1:
[sapi.cz](https://sapi.cz), katalog TESLA (konektor FRB).

Autor: Martin Lukášek ([8bity.cz](https://8bity.cz)).
