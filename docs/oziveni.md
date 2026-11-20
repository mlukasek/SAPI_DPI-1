# Oživení a test nové karty DPI-1 / DPI-1S

Postup pro každou nově osazenou kartu: DPI-1 (THT, rev 1.2) i DPI-1S (SMD z JLCPCB, `smd/`). Obě mají stejné
zapojení a stejný firmware (`-DDPI_BOARD=DPI1`, hlásí se jako DPI-1). Cílem je ověřit hardware: že každá cesta
na desce vede, kam má (buffery U1–U8, latch U9, hradla OC U10/U11, signály konektoru FRB). Firmware je odladěný
zvlášť.

Automatickou část dělá skript `tools/hwtest/board_test.py` v repozitáři **SAPI_DPI-firmware**. Jede jen přes USB
(dva COM porty karty), Wi-Fi ani `SECRET.INI` nepotřebuje. Výsledek je PASS/FAIL po kontrolách a na konci tabulka
po signálech.

## Co je potřeba

- PC s Pythonem 3 a `pyserial`, klon SAPI_DPI-firmware (skript, programy pro Z80 v `tests/z80`; chybí-li `.com`,
  skript si je přeloží pasmem `E:\SAPI_GIT\Tools\pasmo-0.5.3\pasmo.exe`, jinde proměnná `PASMO`).
- Firmware DPI-1 (`.uf2` z vydání na GitHubu) a karta microSD se vzorovým obsahem (zip ze stejného vydání).
- SAPI s JPR-1V, RAM-1V, ZRMD-1 (CP/M) a AND-1V. Další karty nevadí, jen nesmí sedět na portech emulovaných karet
  (10h–17h, 28h–2Fh, 58h–5Fh, B0h–B1h; DPI je při startu pozná a ztlumí se).

## 1. Na stole (bez SAPI)

1. **Lupa:** pájení TSSOP a SOIC (DPI-1S), patice a orientace obvodů (DPI-1), **zemní vývody tlačítek** (DPI-1S č. 1:
   studený spoj na SW3), USB-C, slot microSD, okraje modulu Pico, polarita D1 a elektrolytů.
2. **Multimetr bez napájení:** +5 V (FRB piny 15–18) a +3,3 V proti GND (piny 19, 20, 53, 54). Nesmí být zkrat.
3. **USB:** prázdné Pico se ohlásí jako disk `RP2350` i bez tlačítka BOOT. Nahrát firmware (`.uf2` na disk, nebo
   `picotool load -x dpi.elf --ser <sériové číslo> -f`). Zapsat si sériové číslo Pico a oba COM porty: první je
   konzole DPI, druhý linka A emulované DSM-1V (10h).
4. **Skript, etapa desk:** `python tools/hwtest/board_test.py --con COMx --line COMy desk`. Ověří kontrolu desky
   (`400F00`: pull-upy a pull-downy GP8–11 a GP18–22), VSYS, že U6 budí PB a že /RES je bez SAPI v 0 (R7).
5. **Ručně:** RESET (SW1) restartuje Pico, BOOT (SW3) s RESET dá disk `RP2350`, LED D4 (PWR) svítí, BTN (SW2)
   etapou `btn`. Pohodlněji `python tools/hwtest/u6_watch.py COMx 180`: vypisuje každou změnu bitu v U6 a restart
   Pico. Během něj sundat a nasadit JP1, pak JP2 (DPI-1; CFG1/CFG2 0 → 1 → 0), 3× krátce BTN, 1× RESET. LED D3 svítí jen s +5 V: zdroj 5 V do děr FRB 15–18 a 19/20 (DPI-1S před zapájením FRB),
   odběr ~60 mA, D3 pomalu bliká (bez Wi-Fi).
6. **Karta SD:** v konzoli `sd stress 20` (0 chyb) a `sd pc` (karta jako disk v PC), `sd sapi` zpět.
7. DPI-1S: FRB zapájet až potom.

## 2. V SAPI

1. SAPI vypnuté, karta do slotu, USB do PC (oba COM porty volné, žádný Tera Term). **Rev 1.2 má slot microSD
   push-push:** při zasouvání karty do rámu na kartu SD netlačit, snadno se vysune (2026-11-20 nová DPI-1). Bez karty
   DPI nenačte `DPI.INI` a neemuluje DSM-1V a ECMON pak po zapnutí čeká na port 11h bez obrazu, stejně jako
   SAPI bez karty DSM-1. Pomůže zasunout kartu, `dpi restart`, `sapi reset`. Skript to hlásí v etapě `desk`.
2. Zapnout SAPI. DPI podrží Z80, zkontroluje karty a pustí ho, ECMON ukáže menu: na klávesnici **3** (CP/M ze ZRMD-1).
3. `python tools/hwtest/board_test.py --con COMx --line COMy` (všechny automatické etapy, asi 5 minut, výpis i do
   `board_test_<datum>.log`). Během testu na nic nesahat. Skript resetuje SAPI přes /RTL s otevřeným druhým COM
   portem, takže CP/M vezme konzoli na DSM-1V (DCD); menu zavaděče ZRMD-1 „Zadej 0-3“ odpoví sám (`--boot-key 3`).
   TPA přepisuje (testovací programy), na disky nezapisuje.
4. Ručně: `board_test.py --con COMx --line COMy led btn` (otázky a/n v terminálu). BTN mačkat **krátce**: dlouhý
   stisk půjčí kartu SD do PC (pak `sd sapi` v konzoli).
5. Napájení jen ze SAPI: se zapnutým SAPI vytáhnout USB na 30 s a vrátit. `dpi` v konzoli: doba běhu pokračuje
   (Pico nezačalo znovu), VSYS nejníž kolem 4,7 V (+5 V přes D1).
6. Konzole CP/M zůstane na DSM-1V. Zpět na AND-1V: zavřít druhý COM port, `sapi reset`, 3 na klávesnici.

### Co ověří která etapa

| Etapa | Jak | Signály a součástky |
|---|---|---|
| `desk` | `dpi`, `bus pins` | kontrola desky (GP8–11, GP18–22, odpory), VSYS (ADC), U6 budí PB (~OE_ST); bez SAPI /RES = 0 (R7) |
| `idle` | `bus pins`, `bus trace any` | U6: /RES = 1, /HLDA = 1, /AEN = 0, ~BTN = 1, CFG1/CFG2 (vypíše); latch U9 v klidu; sniffer vidí M1 a MR |
| `reset` | `sapi reset`, počitadlo resetů | /RTL (U9 RTL, U10, R6), /RES do U6, boot CP/M s konzolí na DSM-1V (emulované IN/OUT, DCD) |
| `hold` | `bus holdtest 20 200` | /HOLD (U9 HOLD, U10), /HLDA, /AEN (bus master hlídá, že /AEN jde do H) |
| `master` | 512 B 00h–FFh a zpět na 3000h; putující bity adresy na 1555h a 2AAAh (17 adres každá); `bus map 40 peek C000` | bus master: D0–D7 oběma směry (U3), /MR, /MW (U4 ven), A0–A15 (U7, U8) bez zrcadlení, MASTER (U9) a ~MASTER (U10), /IOW (OUT 63h do RAM-1V) |
| `sniff` | `HWBUS.COM R`, `W`, `I` pod `bus trace`, každý cyklus proti simulaci programu | sniffer A0–A7 (U1), A8–A15 (U2), D0–D7 (U3 dovnitř), /M1 (U5), /MR, /MW, /IOR, /IOW (U4): putující jednička a nula na adrese v M1, MR, MW, IN, OUT a putující data; zápisy Z80 přečte bus master zpět; NMI (U9 INT1, U10 /INT1) při každém `bus run` |
| `data` | `HWBUS.COM D` | OUT BFh 00h–FFh (všech 256 hodnot do `bus log`: data ze Z80); IN latchí emulovaného 8255 IDE-1 2 × 4096 (DPI budí D0–D7, U3 ven, RDY: U10, GP18) |
| `irq` | `INT0T.COM` + `bus int0 100`, `IM2T.COM` + `bus int0 100 40` | /INT0 (U9 INT0, U10), /INTA (U5), vektor IM 2 na D0–D7 v cyklu /INTA |
| `win` | `WINT.COM` s oknem C000h | čtení paměti obsluhované DPI v plné rychlosti (16 KB, A0–A13, D0–D7), MAP1 z RAM-1V do U6 |
| `disks` | `DIR B:` až `E:` (`--drives`) | emulované IDE-1 a PMD32-SD přes kartu SD |
| `sd` | `sd stress 10` se zapnutým SAPI | karta SD (GP26–28) při provozu sběrnice, žádná nová chyba od začátku testu |
| `wifi` | `wifi scan` | CYW43 a anténa nad výřezem (počet odpovědí a nejsilnější signál) |
| `led`, `btn` | ručně | LED D3 (U9 LED, R4), BTN (SW2) do U6 |

### Co skript neověří

- **Výstupy MAP1/MAP2 (U9 MAP1/MAP2, U11):** s kartou RAM-1V v rámu MAP budí ona. Ověřit jde jen s RAM-1V venku
  a emulací RAM-1V v DPI (`bus ram1v on`, `dpi restart`, firmware `docs/funkce/ram1v.md`), pak `RAMTEST`
  a CGA-1V přes `bus map C0`.
- **U12 (MCP100, nulování U9 po zapnutí):** při zapnutí SAPI s DPI na USB má `config log` řádek „SAPI switched on:
  held in WAIT 300 ms; start gate…“ a SAPI se rozběhne (bez náhodného /HOLD, /RTL, NMI).
- **Propojky CFG1/CFG2 (DPI-1 JP1/JP2):** nasazená dá v U6 nulu (etapa `idle` je vypíše).
- **Karty v rámu bus masterem (volitelně):** `bench add` pro každou kartu, `bench test all` (RAM-1V vzorem podle
  adresy, CGA-1V přes MAP, ZRMD-1 4 MB přes I/O se zálohou a obnovou, AND-1V s obrazcem; firmware
  `docs/funkce/benchtest.md`). Přepíše paměť SAPI.
- **Wi-Fi spojení (web, telnet, FTP):** až s `/DPI/SECRET.INI` na kartě SD.

### Firmware 0.5.3: věci, se kterými skript počítá

Zapsané ve firmwaru (`docs/plan.md`, bod 15), desky se netýkají:
- `bus trace` občas ztratí kus záznamu nebo několik cyklů zopakuje. Skript proto porovnává bez ohledu na pořadí
  a záznam opakuje (blok I má dvě spouště). Vadný vodič by dal ve všech průchodech tytéž špatné bity.
- `bus int0` v IM 1 pouští /INT0 pozdě, krátká obsluha INT0T vezme některé pulsy dvakrát (PASS: Z80 napočítá 100,
  DPI vidí /INTA).
- `bus cycles all` v těsné smyčce I/O počítá M1 špatně, `idle` proto čte `bus trace any`.

## Výsledky

| Karta | Datum | Výsledek | Podrobnosti |
|---|---|---|---|
| DPI-1S č. 1 (Pico `CF38E8E7DE03ECEA`) | 2026-11-20 | **vše PASS** (automaticky i ručně, napájení jen ze SAPI, Wi-Fi a web se `SECRET.INI`); neověřené jen výstupy MAP1/MAP2 (U11) | `smd/docs/oziveni.md` |
| DPI-1 rev 1.2 č. 1 (THT, Pico `0F8B9233990EF2F1`) | 2026-11-20 | **vše PASS** (29 z 30 v první jízdě, IM 2 pak 4 × 100/100); neověřené jen výstupy MAP1/MAP2 (U11) | níže |

### DPI-1 rev 1.2 č. 1 (2026-11-20 v noci)

Prázdné Pico 2 W, firmware z `main` (`build-dpi1/dpi.elf`, picotool). USB micro USB modulu: **COM27 konzole, COM28
DSM-1V A**. Karta SD „DPI1R12“ s kopií obsahu SD staré DPI-1 (Wi-Fi s `SECRET.INI`, web `dpi.local`, 192.168.1.173,
−60 dBm). Propojky JP1 a JP2 nasazené (CFG1 = CFG2 = 0, firmware je nepoužívá).

| Zkouška | Výsledek |
|---|---|
| Na stole (`desk sd wifi`) | kontrola desky `400F00`, VSYS 4,65 V, U6 budí PB (`20`), /RES = 0 (R7), `sd stress 10` 12 MB bez chyby, `wifi scan` 29 odpovědí (−56 dBm) |
| JP1, JP2 | sundání a nasazení: CFG1 i CFG2 v U6 0 → 1 → 0 (pull-upy RN1 piny 7 a 8) |
| BTN, RESET | BTN v U6 (`20` ↔ `00`), RESET (SW1) restartuje Pico |
| V SAPI `board_test.py --con COM27 --line COM28` | 29 z 30 PASS: U6 `23`, U9, /RTL → /RES, /HOLD → /HLDA 1,9–2,1 µs, bus master (data, putující adresy, OUT 63h), sniffer HWBUS R/W/I bit po bitu, NMI, IN 8255 2 × 4096 bez rozdílu, OUT BFh 00h–FFh, /INT0 + /INTA, okno C000h, DIR B:–E:, `sd stress` se SAPI, Wi-Fi; VSYS 4,83 V (+5 V přes D1) |
| IM 2 | v jízdě 100 dobrých a 2 chybné vektory, pak 4 × 100/100 bez chyby (možná souvisí s bodem 16 plánu firmwaru) |
| LED D3 | `bus led on` svítí, `off` zhasne (Martin) |

Poznámky:
- **Push-push slot microSD** vysunul kartu při zasouvání desky do rámu: bez karty ECMON po zapnutí čekal na port 11h
  bez obrazu (jako SAPI bez DSM-1). Karta zpět, `dpi restart`, `sapi reset`, pak v pořádku.
- Po celé jízdě DPI asi 49 s hlásilo „SAPI not running“ (U6 jako bez SAPI) a pak resetovalo SAPI (menu ECMONu). Totéž
  se stalo na DPI-1S, schválně se to nepodařilo vyvolat: podle všeho firmware (latch U9 dostane hodnotu U6, HOLD),
  firmware `docs/plan.md` bod 16.
