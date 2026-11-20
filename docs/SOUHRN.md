# DPI-1 – souhrn práce a předávka (stav k 2026-11-04: rev 1.0 běží v SAPI, rev 1.2 připravená k výrobě, firmware 0.5.3)

Shrnutí, co bylo uděláno a jak navázat na jiném počítači. Podrobnosti:
- [navrh.md](navrh.md) – rozhodnutí, bloky, mapa GPIO, bity latche, pravidla pro firmware, otevřené body
- [podklady.md](podklady.md) – rešerše
- [oziveni.md](oziveni.md) – oživení a hardwarový test každé nové karty DPI-1 / DPI-1S (skript
  `tools/hwtest/board_test.py` ve firmwaru), výsledky po kartách

## Rev 1.2 (2026-11-04, větev `rev-1.2`)

Před veřejným vydáním, stejné číslo revize jako DPI-1L. **4 vrstvy** (In1 GND, In2 +5V / +3V3), **microSD
push-push** Hirose DM3AT-SF-PEJM5 na stejném místě, **R6 330 Ω do /RTL**, **R7 10k pull-down na /RES**,
**C16 220 pF na /INT1** (neosazený). Signálové cesty z rev 1.0 beze změny, firmware beze změny, ERC a DRC čisté,
BOM pro Mouser hotový, výrobní data hotová (`production/`). Podrobně v [navrh.md](navrh.md), oddíl Rev 1.2.

## Co je hotové (rev 1.0, první verze)

1. **Rešerše.** Sběrnice ARB-1C a JPR-1V (Z80, sběrnice 2 MHz, CPU 2/4 MHz), pinout FRB 62 pin, formát karty 150 × 140 mm,
   mapa I/O a paměti, rozbor DTR-1 (PSoC) a MZPico Frugal/Deluxe včetně firmwaru. Vše je v `podklady.md`.
2. **Rozhodnutí s autorem.**
   - Pico 2 W (RP2350).
   - Plný přístup na sběrnici: A0–A15, D0–D7, stroby, WAIT, INT0/INT1, RTL, MAP1/2, bus master.
   - 74LVC245 a další logika v DIL. microSD je SMD.
   - Pico v patici, anténa k přední hraně nad výřezem v DPS.
   - Bez OLED a UART, bez konektoru na přední hraně.
3. **Projektová knihovna `lib/`.**
   - Symbol `SAPI:SAPI_Bus_62`.
   - Footprint `SAPI:FRB_TY5176211_SAPI`: rozteč 2,5 mm, řady 5 mm, pin 1 je 10 mm od hrany, díry M1,6.
4. **Schéma `DPI-1.kicad_sch`.** A3, ERC 0 chyb (17 očekávaných varování).
5. **DPS `DPI-1.kicad_pcb`.**
   - 2 vrstvy, naroutováno Freeroutingem na 100 %, GND polygony na obou vrstvách.
   - DRC 0 chyb (2 kosmetická varování potisku u výřezu antény).
6. **Výstupy v `docs/`.** Schéma PDF, BOM CSV, 3D náhledy top/bottom.

## Klíčové technické informace (rychlý přehled)

- **GPIO Pico 2 W:**

  | GPIO | Funkce |
  |---|---|
  | GP0–7 | PB0–7, sdílená sběrnice |
  | GP8 | ~OE_AL |
  | GP9 | ~OE_AH |
  | GP10 | ~OE_D |
  | GP11 | DIR_D |
  | GP12–15 | /MR, /MW, /IOR, /IOW |
  | GP16 | /M1 |
  | GP17 | /INTA |
  | GP18 | WAIT |
  | GP19–21 | CLK_AL, CLK_AH, CLK_CTL |
  | GP22 | ~OE_ST |
  | GP26–28 | SD SPI1 (SCK, MOSI, MISO; CS trvale na GND) |

- **Buffery:**

  | Ref | Obvod | Funkce |
  |---|---|---|
  | U1, U2 | '245 | A0–7 / A8–15 → PB |
  | U3 | '245 | D ↔ PB |
  | U4 | '245 | stroby, A = Pico, B = sběrnice, DIR = MASTER |
  | U5 | '245 | /M1, /INTA |
  | U6 | '245 | stavový registr |
  | U7, U8 | HCT574 | adresa pro bus master |
  | U9 | HCT273 | řídicí latch |
  | U10, U11 | LS05 | OC výstupy |

- **Řídicí latch U9 (Q0..Q7):** MASTER, HOLD, RTL, INT0, INT1, MAP1, MAP2, LED. Nuluje ho supervisor U12 (MCP100-450): při +5V < ~4,38 V a ~350 ms po zapnutí.
- **Stavový registr U6 (PB0..7):** /RES, /HLDA, /AEN, MAP1, MAP2, ~BTN, CFG1, CFG2.
- **Bus master:** JP3 na ARB-1C musí být v poloze /AEN (2–3). To je standardní poloha pro JPR-1V v X1: 8282 se při HOLD odpojí.
  Poloha 1–2 drží výstupy 8282 trvale v Z a je určena pro CPU desky v běžném slotu.
- **Napájení:** +5 V sběrnice → 1N5817 → VSYS. USB a sběrnici lze připojit současně.

## Změny po první verzi (2026-10-01)

- POR: RC + dioda nahrazeny supervisorem **U12 MCP100-450DI/TO** (TO-92).
- +5V a VSYS mají 1,0 mm, +3V3 a GND 0,6 mm.
- microSD otvorem k přední hraně. Keepout r = 3 mm kolem montážních děr FRB (matice M1,6 zespodu).
- Čelní panel: pravoúhlá tlačítka Omron B3F-3150, pravoúhlé 3mm LED.
- Měřicí lišty J3/J4 (souběžně s Pico), J5 (řídicí signály sběrnice), J6–J8 (D, A0–7, A8–15) a očka TP1–TP4.
  Popisky pinů jsou na potisku.
- Zrušeny montážní díry H1–H4. Pico je o 3 mm níž. Prostor před USB je volný.
- Název „DPI-1“ je svisle u sběrnicové hrany (jako AND-1Z).
- Elektrolyty mají rozteč 2,0 mm.
- BOM pro Mouser: `production/DPI-1_BOM_Mouser.csv`. Pole Manufacturer, MPN a Mouser jsou ve schématu.
- Schéma je A2.
- Generování desky: `tools/build_pcb.sh`. Freerouting je deterministický; když zůstane chyba, pomůže nepatrně
  posunout některou součástku a spustit znovu.

## Objednávky (2026-10-02)

- DPS rev 1.0 objednány u JLCPCB, v jedné zásilce s DPI-1L.
- Součástky objednány u Mouseru, v jednom košíku se sadou pro DPI-1L. Náhrady za díly, které nebyly skladem, jsou už ve schématu i v BOM:
  - U7, U8: **SN74HCT574N** místo CD74HCT574E. Stejná řada HCT od TI, PDIP-20, přímá náhrada.
  - C1: **EEU-FC1E470H** místo EEU-FR1E470. Panasonic FC 47 µF/25 V, 5×11 mm, rozteč 2 mm, 105 °C.
- Konektor FRB TY 517 6211/62 Mouser neměl. Deska je přesto osazená a od 2026-10-17 běží v SAPI.

## Jak pokračovat na jiném počítači

1. `git clone https://github.com/mlukasek/SAPI_DPI-1` (nebo `git pull`) a otevřít `DPI-1.kicad_pro` v KiCad 10.
   Projektové knihovny se načtou přes `sym-lib-table` a `fp-lib-table` (`${KIPRJMOD}/lib`). Ostatní jsou standardní knihovny KiCad.
2. Při prvním uložení KiCad 10 povýší formát schématu (bylo zapsáno ve formátu 9), to je v pořádku.
3. **Úpravy dělat ručně v KiCadu.** Skripty v `tools/` sloužily k vygenerování rev 1.0.
   `tools/build_pcb.sh` desku kompletně přegeneruje a ruční změny DPS ztratí. Popis skriptů je v `tools/README.md`.
4. Ruční úprava zapojení: změnit schéma, v DPS spustit „Update PCB from Schematic“ (F8) a doroutovat ručně.
   Pro autorouting lze použít Freerouting:
   - Freerouting 2.4.x potřebuje **Javu 25** (např. přenosná Temurin JRE).
   - V DPS: File → Export → Specctra DSN, pak `java -jar freerouting.jar -de x.dsn -do x.ses`, pak File → Import → Specctra Session.
5. Netclassy (Default 0,25 mm, Power 0,6 mm pro +3V3 a GND, Power5V 1,0 mm pro +5V a /VSYS) jsou v `DPI-1.kicad_pro`.
   Skripty je nastavují přes `tools/rules.py`.
6. Pro Claude Code: kontext je v `CLAUDE.md` a v `docs/`.

## Otevřené body

Viz `navrh.md`, sekce „Otevřené body“. Body před výrobou rev 1.0 jsou vyřešené: footprint FRB, polarita MAP1/MAP2
(změřená), WAIT při 4 MHz (u paměti není potřeba). Zbývá:
- mechanika: s Pico v dutinkových lištách se karta do vedlejšího slotu nevejde, se zapájeným ano (Martin 2026-10-18),
- pro rev 1.1 (v rev 1.2 z toho 330 Ω do /RTL a pull-down na /RES): nulování latche U9 i při resetu Pico,
  /RES jako hrana na GPIO (`navrh.md`),
- možný zákmit na /INT1 (jednou dvojité NMI při testu debuggeru 23. 10.), změřit Saleae (`navrh.md`).

## Firmware (historie vývoje; aktuálně 0.5.3, [vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases))

Firmware je společný s DPI-1L: repo [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), překlad
`-DDPI_BOARD=DPI1`. Plán a stav: jeho `docs/dpi1.md`, měření: `docs/mereni.md`. V SAPI ověřeno:
- emulace karet a Repository API, rozhodnutí náš/cizí port v PIO + DMA (cizí IN bez čekacího taktu),
- odposlech celé sběrnice (adresy, data, M1, paměť i I/O),
- bus master do paměti i I/O (záloha ZRMD-1, `tools/sapimem.py`: nahrání a spuštění programu přes NMI, zprávy na AND-1V),
- přerušení /INT0 (IM 1) a NMI přes /INT1, reset SAPI přes /RTL,
- okno paměti 16 KB na C000h a emulace celé karty RAM-1V (bez čekacích taktů, rezerva M1 asi 80 ns).

- kontrola, že karty z `[bench]` v rámu opravdu jsou (`bench check`, fajfky na webu): I/O karty podle podpisů
  registrů, na DPI-1 i paměťové karty RAM-1V, AND-1V a CGA-1V.

- vektor pro IM 2 v cyklu INTA (`bus int0 <n> <vektor>`, rezerva ~175 ns).

- noční zátěžový test 18./19. 10. (7,5 h): DPI bez chyby, hodiny ZRMD-1 přesné. CP/M ale dostávalo „R/W err!“ na
  PMD32-SD (D:), když DPI zároveň pracovalo se SD; opraveno 19. 10. (protokol PMD32-SD v přerušení časovače).
- RAM podle karet (19. 10. odpoledne): halda pevně 32 KB, zapnuté karty si berou stránky z poolu, zbytek je cache
  RAM disku (164 KB); `card add`, `card remove`, `card list`, na webu Add a card a Remove; vypnutá karta zůstává
  v rámu zašedlá, odebraná zmizí; dva kusy DPP-1, IDE-1, DSM-1, ZRD a RMD, ověřené ze Z80. Studený start: DPI
  zapnutá spolu se SAPI drží Z80 ve WAIT, dokud karty neběží, pak SAPI resetuje (`dpi restart cold` ověřeno
  na Saleae; skutečné zapnutí bez USB: WAIT za 70 ms, Z80 po power-on resetu stojí na prvním fetchi). Po zapnutí
  SAPI (i s DPI na USB) DPI smaže podpis ECMONu na F792h, ECMON ukáže menu (dřív zaváděl rozpadlou volbu). Řadiče disket s DMA FDC-1 a MFC-1A (DMA bus masterem): ECMON FDC8 a MFC8,
  PIP, FORM6, boot z diskety s monitory J. Bíby v PicoROM (firmware `docs/karty/fdc1.md`) (firmware `docs/funkce/pamet.md`, `docs/konfigurace.md`). Bajt 0 ZRMD-1 (po vypnutí SAPI 00h) vrácen na D5h.
- 20. 10.: MCP server pro Claude Code (`POST /mcp`), oprava livelocku zámku mezi jádry (nalezeno přes SWD), diskety
  FDC-1/MFC-1A na webu. **`bench test` ověřený s Martinem na všech kartách v rámu** (RAM-1V, AND-1V, CGA-1V s monoskopem,
  ZRMD-1 s daty beze změny, MPH-1V, DSM-1V se smyčkou, klávesnice JPR-1V). Superkapacitor ZRMD-1 udržel data i hodiny
  9,7 h bez napájení. RAM disk zapisuje na SD z kopie (při Prince of Persia karta odmítala bloky kvůli CRC; teď 0 chyb)
  a nejpozději 4 s po změně (`write_delay_ms`), DPI počítá zápisy na kartu.
- 20. 10. odpoledne: paměť SAPI na webu (stránka Memory: výpis s KOI-8, zápis bajtu, stažení BIN/HEX, nahrání
  a spuštění), obraz AND-1V a CGA-1V z videopaměti jako PNG, bench test pamětí navíc s March C- a na Z80 v plné
  rychlosti, cache RAM disku vyhazuje napřed nezměněné bloky, MFC-1A na webu ověřená, MCP v Claude Code (`dpi1`).
- 20. 10. večer: lehký debugger, etapa 1 (program SAPI zastavený přes NMI, registry, změna, pokračování; web Debug
  s disassemblerem Zilog / Intel 8080; firmware `docs/funkce/debug.md`). Etapa 2 týž večer: body přerušení
  (RST 30h), Step a Over. Web DPI česky i anglicky (podle prohlížeče, nebo tlačítkem CZ / EN). S Martinem
  ověřené systémy ZPS-4 na JPR-1V s emulovanou RMD-1: CP/M R. Peřiny z RPD-1 i FDC-1 a ELIS v7.01. Konzoli na
  sériovou linku (DSM-1V, /DCD při startu) přepne jen Peřina z RPD-1 (MOR62Z). Potom DPI-1L zpět v rámu (DPI-1
  venku) a regrese firmwaru na ní prošla celá.
- 20. 10. ~22 h: DPI-1 zpět v rámu s 0.4.0, `bench test` na všech kartách prošel, ZRDBENCH na emulované ZRD-1V
  (ZRMD-1 venku). 21. 10. v noci: emulovaný RAM disk rychlejší. Čekání prodlužovala délka kódu jádra 1, ne
  sběrnice; rychlá cesta jádra 1 a obsluha zápisu až po odpovědi (`DEVIO_WRITE_ORDER`). `INIR` 27,9 → 25,6 T na
  bajt, `OTIR` 29,0 → 24,9 T (DPI-1L 24,0, fyzická ZRD-1V 21,1), data ověřená, PIO beze změny (firmware
  `docs/devio.md`, `docs/mereni.md`).
- 21. 10. dopoledne: noc s PoP 6 h 20 min bez chyby; virtuální COM (emulovaná DSM-1V přes telnet `dpi1.local:2323`)
  ověřený; emulace RAM-1V s novým kódem (`RAMT`, `MEMIO` 0 rozdílů, NMI, rezerva M1 ~90 ns); pojistka proti kartě
  RAM-1V v rámu (bus master ji pozná, emulace se vypne, ve vaně na webu červený rámeček). Cizí `OUT` na DPI-1 čeká
  ~1 µs (`OTIR` 25 T místo 21), kandidát na změnu PIO (firmware `docs/plan.md`).
- 21. 10. odpoledne a večer: XMODEM přes virtuální DSM-1V (telnet i USB, 17/17); celodenní test našel zaseknutí CP/M
  v přístupu na PMD32-SD: monitor sběrnice DPI po jednom chybném vzorku resetoval karty (8255 DPP-1 do módu 0),
  opraveno (3 ms), jedna delší událost se sleduje. Nové: terminál CP/M na webu (písmo AND-1V), MCP `cpm`, LED D3
  a tlačítko BTN (IP adresa, SD karta do PC), telnet převezme nový klient a keepalive (firmware `docs/mereni.md`).
  Regrese DPI-1L s tímto firmwarem prošla (disky, XMODEM DSM-1V i DSP-1, tiskárna, RMD-1, terminál, 10× reset).
  Na noc zpět DPI-1 a celodenní test linek se záznamem monitoru (firmware `docs/plan.md` bod 12, 9a).
  Noc ukázala příčinu zaseknutí CP/M po 80 min: přetečení 32bitového času µs ve firmwaru (2^32 µs po resetu SAPI
  „SAPI neběží“ → reset karet). Opraveno 22. 10. ráno, na DPI-1 nahráno a ověřeno, vydáno jako firmware **0.4.1**.
  Den 22. 10. (9–17 h) test linek s opravou bez jediného zaseknutí, regrese okna C000h v pořádku (firmware `docs/mereni.md`).
  Večer: web odolnější proti špatné Wi-Fi (opakování GET, uvolňování slotů), reset s namapovaným oknem resetuje
  emulované karty, SAPIemu hlásí 0.4.1, SD karta DPI-1 uklizená (`/_KOS`, `/DPITEST`). Vzorová SD karta pro obě
  desky (firmware `sd/README.md`): skript, výchozí `DPI.INI` a varianty, RAM disky v Intel HEX, ověřená naostro na
  DPI-1 (SD DPI-1 má teď vzorový obsah, původní v `/_PUVODNI`, web `dpi.local`); všechny varianty A–F ověřené
  s Martinem (hry, Bad Apple, PoP), na DPI-1L A, C, E. **Vydán firmware 0.4.2** (vzorová karta jako zip ve vydání,
  web odolnější, reset s oknem); oprava přetečení času ověřená i na DPI-1L. V rámu zase DPI-1 s 0.4.2 a původním
  obsahem SD (vzorový v `/_DEMO`), DPI-1L venku se vzorovou kartou. Noc 22./23. 10.: DPI chytila snifferem vadu
  karty RAM-1V (čtení 049Ch občas D3 = 1, firmware `docs/mereni.md`). Dopoledne: chyba jde s čipem 62256 z patice A
  (i bez I/O, `CHIPT4`; refresh to není). Mapa: chyby jen na několika adresách čipu, slabé buňky; večer důkaz
  s čipem v patici B (`CHIPT6`).
  Odpoledne 23. 10.: lehký debugger, etapa 3 (podmíněné body `if A=03 every 5`, Over přes celou smyčku, běh na
  adresu; web a MCP). Při testu se jednou NMI vzalo dvakrát; obsluha je teď proti tomu odolná (/INT1 dole až do
  zastavení, pak RETN na 0066h). Totéž ošetření dostal `bus run` (můstek pod CCP čeká, přerušení CCP zachová).
  Na DPI-1 nahráno, nevydáno (firmware `docs/funkce/debug.md`, `docs/funkce/sapimem.md`).
  24. 10.: vada RAM-1V objasněná (firmware `docs/mereni.md`): slabé buňky D3 podezřelého čipu 62256 (posun DJNZ F7
  na 049Ch, 119Ch, 659Ch) se v patici A čtou občas jako 1, spouští to rušení na /CS A (Y0 dekodéru IC7). Sonda ~10 pF
  nebo kondenzátor 22 pF na /CS A chybu odstraní (CHIPT7 405 tisíc běhů bez chyby). Pád testu jednou zapsal paměť na
  RAM disk A: (ZRMD-1), obnoveno ze zálohy. Čip Martin vymění.
  Večer: `RAMTEST.COM` (firmware `docs/funkce/ramtest.md`), test paměti pod CP/M bez DPI pro kohokoli; režim
  smyčky `L` vadný čip najde, s 22 pF bez chyby, ověřeno i bez DPI-1 v rámu. Hodiny 72421 na ZRMD-1 stály (STOP,
  TEST po vybití superkapacitoru), znovu nastavené. Nově DPI-1 pozná fyzickou kartu na portech emulované karty (i mimo
  `[bench]`): emulovaná se ztlumí, ve vaně na webu červeně, po vytažení fyzické se vrátí sama (ověřeno s DSM-1V).
  Regrese DPI-1L s 0.4.3 prošla, **vydán firmware 0.4.3** (`v0.4.3` s `.uf2` a `RAMTEST.COM`). V rámu DPI-1L s 0.4.3,
  DPI-1 venku (0.4.3 nahrát při návratu, na její SD zkopírovat zálohu ZRMD-1 `/ZRMD/NOW_1024B.BIN` z DPI-1L).
  Týž večer zase DPI-1 v rámu s 0.4.3, záloha ZRMD-1 `/ZRMD/NOW_1024.BIN` i na její SD (CRC32 `96E704AD`).
  V noci změřené /INT1 (NMI) analyzátorem: hrany v pořádku, krátké špičky jen při WAIT od DPI, 100× `debug stop`
  bez dvojitého NMI (`docs/navrh.md`). Noc 24./25. 10. `RAMTEST L` přes celou TPA s 22 pF: 2 kola, 0 chyb.
  25. 10.: rozbor schémat RAM-1V/JPR-1V; zemní drát IC10–IC7 chybu neodstraní, 22 pF u IC10 i u IC7 ano
  (rušení na celém vodiči /CS A). Další krok osciloskopem s vlastní sondou (firmware `docs/osciloskop.md`).
  Odpoledne zásobník jádra 0 firmwaru do hlavní SRAM (16 KB místo 6 KB, MSPLIM), na DPI-1 nahráno, regrese prošla.
  Večer `DPI.COM` 7–8× rychlejší (bloky místo bajtů), hodiny ZRMD-1 znovu nastavené. Verze firmwaru zvednutá na
  **0.5.0** (REVD 00 05, nevydaná; vydání po regresi DPI-1L), na DPI-1 nahraná; nový `DPI.COM` na A:, B: a SD DPI-1.
  Snímky za sekundu: Bad Apple 28,7/s, PoP úvod 3,08/s. Regrese DPI-1L s 0.5.0 prošla (75 zkoušek), DPI-1L v rámu.
  Ověřené i vypnuté emulované karty (ZRD-1V, RMD-1, RTC 72421, RTC-1, DSP-1, RPD-1). **Vydán firmware 0.5.0**
  (`v0.5.0` s `.uf2`, vzorovou kartou, `RAMTEST.COM`, `RDBENCH.COM`); SAPIemu hlásí 0.5.0.
  Noc 25./26. 10. s PoP z emulované ZRD-1V: zaseknutí ve WAIT (známý mechanismus STSTB při INTA, SAPIemu
  `JPR-1V.md`), spouštěčem nejspíš vadné bajty od hlídače RAM disku kvůli chybě `bus stats` ve firmwaru (opraveno).
  26. 10. den s PoP 8 h bez zaseknutí; ZRMD-1 zpět v rámu (A: beze změny, hodiny po ~19 h venku ~2 s od PC).
  DPI-1 teď pozná i fyzický RAM disk na portech emulovaného (256 čtení 60h) a ztlumí ho; kontroly drží Z80 po
  startu SAPI ~0,65 ms (s emulovaným RAM diskem ~1,4 ms). Regrese DPI-1L s 0.5.1 prošla, **vydán firmware 0.5.1**
  (`v0.5.1`), SAPIemu hlásí 0.5.1.
  26./27. 10. **brána při startu SAPI** (firmware `docs/plan.md` 9f, `docs/mereni.md`): po zapnutí i studeném startu
  DPI drží Z80 ve WAIT v prvním M1, 10 ms po power-on resetu /HOLD (Z80 dá sběrnici z WAIT za ~1 µs, změřeno
  290/290 na DPI-1L a 80/80 na DPI-1), zkontroluje emulované karty proti rámu, ztlumí, na DPI-1 smaže podpis ECMONu,
  pak první instrukce; Z80 při zapnutí čeká 300 ms (bez brány 289 ms). Po resetu bez držení, ztlumení přes
  `dpi restart`. Studený start trvá 1,31 s (Wi-Fi 0,79 s, karty 0,38 s; Martin: nechat). Na DPI-1 ověřeno, v rámu
  DPI-1 s tímto firmwarem a ZRMD-1; DPI-1L čeká na zkoušky, pak vydání 0.5.2.
  27. 10. dopoledne (Martin remote): kontrola kódu agenty, kde jádro 0 stojí, zatímco Z80 čeká; opravy (zápis do
  latche U9 jedním pokusem, čekání příkazů a webu obsluhují karty, zásah hlídače do logu), ověřeno na DPI-1,
  regrese po etapách bez odpovědí hlídače. Zkušební skripty ve firmwaru `tools/hwtest/`.
  27. 10. večer: zkoušky DPI-1L s Martinem (zapnutí s USB i bez, RESET, 10× `sapi reset`, ztlumení přes
  `dpi restart`, test funkcí, regrese CP/M, XMODEM) prošly; nalezena a opravena chyba časového razítka (`now | 1u`
  o 1 ms napřed, DPI-1L po každém druhém resetu nekontrolovala emulované karty). **Vydán firmware 0.5.2** (`v0.5.2`),
  SAPIemu hlásí 0.5.2. Od ~20:40 v rámu zase DPI-1 s 0.5.2 a ZRMD-1 (ověřeno zapnutím se Saleae, brána, menu
  ECMONu, `bench check`); při zapnutí jedna neškodná odpověď hlídače na fantomový cyklus z rampy napájení (oprava
  na 0.5.3, firmware `docs/plan.md` 12.4).
  Týž večer změřená rychlost Prince of Persia (DOS build) s Martinem: skutečná sestava ukázka 10,8 snímku/s bez
  omezovače, s emulovanou RAM-1V a ZRD-1V 7,6 (Z80 67 %, cache RAM disku 80 KB nestačí; jen ZRD-1V emulovaná 8,4,
  91 %). Firmware `docs/mereni.md`, nápad víc RAM pro cache v `docs/plan.md` 12.5.
  28. 10. (firmware po 0.5.2, na DPI-1): **XMODEM s Tera Termem přes telnet.** Programy J. Bíby píšou mezi pakety
  text na tutéž linku (DOPC10 „Vysilam paket NN“, DOCPM10 „Cekam paket #NN“); Tera Term na každý cizí bajt zahodí
  celý buffer i s paketem a „C“ z „Cekam“ bere jako žádost o CRC, přes TCP přijde text s paketem v jednom kuse
  (zjištěno TCP prostředníkem, firmware `docs/mereni.md`). DPI teď přenos pozná (hlavička paketu, NAK od SAPI),
  na jeho dobu vypne převod češtiny a do PC pouští jen protokol (`xmodem=1`). Ověřeno s Martinem: DOPC10/DOCPM10
  tam a zpět na 9600 i 115200 Bd, binary i UTF-8. U DOCPM10 spustit Send až po „Cekam paket #01“. Bez klíčů se
  linka chová jako skutečná karta; vzorová karta a konfigurace DPI-1 mají na 10h `charset=utf-8` a `xmodem=1`.
  Rychlost, převod a XMODEM každé linky DSM-1V jdou měnit za běhu (`lines set`, web Cards; na panelu v rámu místo
  K3/K2). Firmware `docs/karty/dsm1.md`. DPI-1L: nahrát firmware a doplnit `xmodem=1`, až bude v rámu.
  Týž den rychlosti emulované DSM-1V: `lines set` a web do 460800 Bd jako skutečná karta (Liborova umí 230400
  a 460800), `DPI.INI` ručně do 921600. Linka nic neztratí, ale CP/M přes BDOS stihne ~1,8 KB/s při jakékoli
  rychlosti (`TYPE` 40 KB za ~23 s při 115200 i 921600 Bd, brzdí Z80) a XMODEM se nezrychlí (firmware
  `docs/mereni.md`). CP/M na sestavě autora stránkuje výpis po 22 řádcích. Web: stránka Cards je teď „Emulované
  karty“ (Emulated cards).
  28. 10. odpoledne: **verze 0.5.3** (nevydaná): navíc hlídač při zapnutí a vypnutí SAPI se počítá zvlášť (fantomový
  cyklus z rampy napájení, firmware plán 12.4), opravy časových razítek (RTC-1 v 64 bitech, `bench check`, USB, RPD-1,
  RAM disk; 12.3), konec paketu XMODEM podle součtu nebo CRC. DPI-1L s 0.5.3 v rámu jako **`dpi1l.local`** (DPI-1 je
  `dpi1.local`, vzorová karta `dpi.local`): test funkcí 72/75, regrese CP/M, XMODEM všech linek a Tera Term napřímo
  v pořádku. Vydání 0.5.3 a nová vzorová karta čekají na Martinovu kontrolu karty.
  28. 10. večer: DPI-1 zpět v rámu s finální 0.5.3. DSP-1 má stejné nastavení linek za běhu jako DSM-1V (rychlost
  přepínače SA3/SA4, UTF-8 / binary, XMODEM; konzole, web, panel), Martin přes ni ověřil DOPCP a DOCPMP tam i zpět.
  BomberNet 0.3.0 na A: (ZRMD-1), v kořeni SD DPI-1 a v obrazu `RD60.BIN`; Martin: „funguje to jako víno“.
  ~21 h: na SD DPI-1 vzorová karta 0.5.3 (Martinův obsah v `/_PUVODNI`, web `dpi.local`), Martin ji prohlédl: dobrá;
  přidán BomberNet 0.3.0 (Prince of Persia zatím ne). `DPI DIR` pod CP/M už nevypisuje `System Volume Information`
  (skryté a systémové položky, jako web), ověřeno na DPI-1.
  ~21:45 DPI-1L v rámu s finální 0.5.3, BomberNet 0.3.0 a vzorovou kartou 0.5.3 na SD (`dpi1l.local`); Martin ověřil
  `DPI DIR /`. **~22 h vydáno 0.5.3** (`v0.5.3` s `.uf2` obou desek, `DPI_SD_DEMO-0.5.3.zip`, `DPI.COM`,
  `RAMTEST.COM`, `RDBENCH.COM`). DPI-1 je venku se vzorovou kartou (Martinův obsah v `/_PUVODNI`).

Zbývá podle potřeby: další okna paměti (ROM). Nápady do budoucna (výkon her z fyzického
a emulovaného RAM disku, odposlech AND-1V) jsou ve firmwaru v `docs/plan.md`.
