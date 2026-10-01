# SAPI_DPI-1 – kontext projektu

Deska **DPI-1** pro počítač SAPI-1 (sběrnice ARB-1C, CPU deska JPR-1V se Z80): **Raspberry Pi Pico 2 W**
na vnitřní sběrnici. Autor: Martin Lukášek (mlukasek). Komunikace s autorem česky.

- Hardware v **KiCad 10** (`C:\Program Files\KiCad\10.0\`, kicad-cli a python s modulem pcbnew v `bin\`).
- Souhrn práce a předávka: `docs/SOUHRN.md`.
- Návrh a rozhodnutí: `docs/navrh.md` (mapa GPIO, bloky, pravidla pro firmware).
- Rešerše (pinout sběrnice, formát karty, mapa I/O a paměti, DTR-1, MZPico): `docs/podklady.md`.
- Sousední projekty v `..\` (ARB-1C_8slot, JPR-1V, ZRD-1V, SAPI_DTR-1, MZPico-800-*).
- Další krok po HW: firmware vycházející z MZPico-firmware (https://github.com/MZPico/MZPico-firmware),
  který je zatím jen pro RP2040 a je potřeba ho portovat na RP2350.
- Preference autora: logika v DIL (THT), SAPI styl. SMD jen tam, kde THT není (microSD).
- Důležité poznatky zapisovat do `docs/`, protože se na projektu pracuje z více počítačů.
