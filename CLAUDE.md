# SAPI_DPI-1 – kontext projektu

Deska **DPI-1** pro počítač SAPI-1 (sběrnice ARB-1C, CPU deska JPR-1V se Z80): **Raspberry Pi Pico 2 W**
na vnitřní sběrnici. Autor: Martin Lukášek (mlukasek, 8bity.cz). Komunikace s autorem **česky**.

## Kde co je

- **Souhrn práce a předávka:** `docs/SOUHRN.md`. Začni tady.
- Návrh, rozhodnutí, mapa GPIO, bity latche, poznámky k PIO a otevřené body: `docs/navrh.md`.
- Rešerše (pinout sběrnice FRB, formát karty, mapa I/O a paměti, DTR-1, MZPico): `docs/podklady.md`.
- KiCad 10 projekt: `DPI-1.kicad_pro/.kicad_sch/.kicad_pcb`, projektová knihovna `lib/` (symbol SAPI_Bus_62,
  footprint FRB_TY5176211_SAPI).
- Výrobní data: `production/` (gerber zip pro JLCPCB, `DPI-1_BOM_Mouser.csv`, README s parametry objednávky).
- Generační skripty: `tools/` (popis v `tools/README.md`).
- Sousední projekty v `..\` (ARB-1C_8slot, JPR-1V, ZRD-1V, SAPI_DTR-1, MZPico-800-*), pokud jsou na daném PC naklonované.

## Preference autora (dodržovat)

- Logika v DIL (THT), „SAPI styl“. SMD jen tam, kde THT není (microSD).
- **Výrobní data (gerbery, zip) negenerovat a negit-pushovat, dokud to autor výslovně neřekne.**
  Lokální commity jsou v pořádku.
- Důležité poznatky zapisovat do `docs/` (na projektu se pracuje z více počítačů).
- Česky správně: „routovat, naroutovat, přeroutovat“ (bez háčku nad r).
- Ptát se na cokoli nejasného. Doporučení dávat jako první možnost.

## Nástroje (instalace na novém PC)

- KiCad 10: `C:\Program Files\KiCad\10.0\` (kicad-cli, python s modulem pcbnew v `bin\`).
- Python 3 (pro `tools/gen_sch.py`, `gen_lib.py`, `gen_bom.py`). Skripty pro DPS spouštět KiCad pythonem.
- Autorouting (jen při přegenerování DPS): Freerouting 2.4.x jar + **Java 25** (přenosná Temurin JRE).
  `JAVA=... FREEROUTING=... TMP=... ./tools/build_pcb.sh`. Tento skript **přepíše DPS**, ruční změny se ztratí.
- Freerouting je deterministický. Když zůstane nespojená síť nebo zkrat, posunout nepatrně některou součástku
  v `tools/gen_pcb.py` (např. RN2) a spustit znovu.
- Náhledy PDF/PNG: `kicad-cli … export pdf` a `kicad-cli pcb render`.

## Stav a další kroky

- HW rev 1.0 je hotový a pushnutý (ERC/DRC bez chyb), DPS objednány 2026-10-02 (JLCPCB, spolu s DPI-1L).
- Footprint FRB TY 517 6211 ověřen podle katalogu TESLA a DTR-1 (`docs/podklady.md`), kupovat TY 517 6211/62.
  Součástky objednány u Mouseru 2026-10-02 (náhrady SN74HCT574N a EEU-FC1E470H už v BOM). Chybí konektor FRB.
- **Další krok: firmware** pro RP2350 na základě MZPico-firmware (https://github.com/MZPico/MZPico-firmware,
  zatím jen RP2040). Port vyžaduje:
  - `PICO_BOARD=pico2_w`,
  - odstranit `hardware_rtc`,
  - nový multiplex sběrnice přes PB0–7 a side-set GP8–11,
  - WAIT na GP18,
  - latche přes CLK GP19–21,
  - stavový registr přes ~OE_ST GP22.

  Detaily jsou v `docs/navrh.md` (sekce „Poznámky k PIO“, „Bezpečnost a časování“).
