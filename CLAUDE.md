# SAPI_DPI-1 – kontext projektu

Deska **DPI-1** pro počítač SAPI-1 (sběrnice ARB-1C, CPU deska JPR-1V se Z80): **Raspberry Pi Pico 2 W**
na vnitřní sběrnici. Autor: Martin Lukášek (mlukasek, 8bity.cz). Komunikace s autorem **česky**.

## Kde co je

- **Souhrn práce a předávka:** `docs/SOUHRN.md`. Začni tady.
- Návrh, rozhodnutí, mapa GPIO, bity latche, poznámky k PIO a otevřené body: `docs/navrh.md`.
- Rešerše (pinout sběrnice FRB, formát karty, mapa I/O a paměti, DTR-1, MZPico): `docs/podklady.md`.
- KiCad 10 projekt: `DPI-1.kicad_pro/.kicad_sch/.kicad_pcb`, projektová knihovna `lib/` (symbol SAPI_Bus_62,
  footprint FRB_TY5176211_SAPI).
- Výrobní data: `production/` (gerber zip pro JLCPCB, `DPI-1_BOM_Mouser.csv` a `.xlsx`, README s parametry objednávky).
  BOM: `python tools/gen_bom.py` zapíše CSV, XLSX (`tools/xlsx.py`, bez knihoven) a tabulku v `README.md` mezi značkami BOM.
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
- Hardwarový test nové karty (`docs/oziveni.md`): Python 3 + `pyserial`, klon SAPI_DPI-firmware
  (`tools/hwtest/board_test.py`, `u6_watch.py`), pasmo 0.5.3 (`E:\SAPI_GIT\Tools\pasmo-0.5.3`) pro `tests/z80/*.asm`,
  picotool z `~/.pico-sdk` pro nahrání firmwaru, z88dk-nightly pro `DPI.COM`. COM porty karty se na každém PC
  liší: první port karty = konzole DPI, druhý = linka DSM-1V A (`--con`, `--line`).

## Stav a další kroky

- HW rev 1.0 je hotový a pushnutý (ERC/DRC bez chyb), DPS objednány 2026-10-02 (JLCPCB, spolu s DPI-1L).
- Footprint FRB TY 517 6211 ověřen podle katalogu TESLA a DTR-1 (`docs/podklady.md`), kupovat TY 517 6211/62.
  Součástky objednány u Mouseru 2026-10-02 (náhrady SN74HCT574N a EEU-FC1E470H už v BOM). Konektor FRB Mouser neměl, deska je přesto osazená.
- **Deska je osazená a oživená (2026-10-17/18), běží v SAPI.** Poslední vydaný firmware **0.5.3** (2026-10-28 večer, `v0.5.3`
  na GitHubu s `.uf2` a vzorovou SD kartou s BomberNetem; firmware `docs/plan.md` 12.7). V rámu od 28. 10. ~21:45
  DPI-1L (`dpi1l.local`), DPI-1 venku se vzorovou kartou na SD (`dpi.local`, Martinův obsah v `/_PUVODNI`). Na DPI-1 od 27. 10. firmware
  s „bránou“ (od 0.5.2): po zapnutí SAPI drží Z80, zkontroluje emulované karty proti rámu a ztlumí,
  pak první instrukce (firmware `docs/plan.md` 9f). Od 27. 10. dopoledne i opravy čekání jádra 0
  (latch U9, obsluha karet v čekání příkazů a webu). 27. 10. večer zkoušky DPI-1L
  prošly (skripty ve firmwaru `tools/hwtest/`), při nich opravena chyba časového razítka, vydáno 0.5.2. Firmware je společný s DPI-1L v repu
  `..\SAPI_DPI-firmware` (`-DDPI_BOARD=DPI1`), plán a stav po krocích v jeho `docs/dpi1.md`, měření
  v `docs/mereni.md`. Ověřeno: kontrola desky, U6 (BTN, CFG, /RES, /HLDA, /AEN, MAP), U9 (LED, /RTL), sniffer
  všech cyklů (adresy a data proti ECMON), emulace portů (IDE-1, Repository API ze Z80, cizí IN bez čekacího taktu).
- Ověřen i bus master (U7/U8, MASTER, /HOLD, /HLDA a /AEN z U6: `bus peek/poke`, ZRMD-1 přes `ramdisk save`) a NMI
  přes /INT1 (`bus nmi`, `bus run <soubor.COM>` nahraje program CP/M ze SD do TPA a spustí ho).
- Ověřeno i /INT0 (`bus int0`, IM 1, /INTA za 3–4 µs). MAP1/MAP2 s kartou RAM-1V budí karta, DPI je jen čte (U6);
  ZRMD-1 je nebudí.
- Emulace paměti: okno 16 KB DPI na C000h při `OUT 63h,40h` (MAP1 = H, MAP2 = L) bez čekacích taktů (čtení z PIO
  a DMA, i kód v okně, rezerva pro M1 asi 80 ns; firmware `docs/funkce/okno.md`). CGA-1V (C000h při MAP1 = MAP2 =
  H) jde zapisovat bus masterem přes `bus map C0`.
- **Emulace celé RAM-1V funguje (2026-10-18 večer, firmware `docs/funkce/ram1v.md`):** karta RAM-1V venku, DPI dává
  64 KB s dírami podle MAP a budí MAP1/MAP2 z latche U9. Boot CP/M, programy v C, testy paměti bez chyby. Je to
  „nice to have“, karta RAM-1V se dá kdykoli vrátit (`bus ram1v off`, `dpi restart`, vypnout SAPI, zasunout).
- Režim s kartou RAM-1V (zpět v rámu) po změnách z 18. 10. večer prověřen celou regresí bez nálezu (firmware
  `docs/mereni.md`). Bus master ZRMD-1 teď po relacích 512 B (dřív 4,6 ms ztrácelo znaky DSM-1V). `bench check`
  (jsou karty z `[bench]` v rámu?, fajfky na webu) hotový: I/O karty, na DPI-1 i RAM-1V, AND-1V a CGA-1V. Zbývá ve
  firmwaru: případně jiná okna (ROM); vektor pro IM 2 hotový 2026-10-19 (`bus int0 <n> <vektor>`). Hodiny 72421 na ZRMD-1 nastavené 18. 10. večer (stály ve STOP/TEST,
  vybitá baterie, teď superkapacitor na ~2 dny): 19. 10. ráno přesně (SAPI ale celou noc běželo, superkapacitor tedy
  zatím nezkoušený). Noční test 18./19. 10.: DPI bez chyby, ale PMD32-SD (D:) dostával „R/W err!“, když jádro 0
  dělalo dlouhou práci (`bench check`, `ramdisk save`). Opraveno 19. 10.: protokol PMD32-SD v přerušení časovače,
  SD v hlavní smyčce až po ACK (firmware `docs/karty/dpp1.md`, `docs/mereni.md`). RAM podle karet (pool, halda 32 KB)
  a přidávání/odebírání karet (`card add/remove`, web) hotové 19. 10. odpoledne (firmware `docs/funkce/pamet.md`).
  Řadiče disket s DMA FDC-1 a MFC-1A hotové 19. 10. večer (DMA bus masterem, firmware `docs/karty/fdc1.md`),
  i boot z diskety s monitory J. Bíby v PicoROM (`rom.py jb-fdc`, `jb-mfc`).
  Studený start ověřen skutečným zapnutím (WAIT za 70 ms) a po každém zapnutí SAPI (i s DPI na USB) DPI smaže podpis
  ECMONu na F792h, ECMON ukáže menu (firmware `docs/mereni.md`, `[bus] ecmon_menu`). Noc 19./20. 10.: ZRMD-1
  venku (test superkapacitoru, ráno porovnat se zálohou `/ZRMD/NOC1019.BIN`), Prince of Persia hraje
  z emulované ZRD-1V (firmware `docs/mereni.md`, `docs/pracoviste.md`). 20. 10. v noci: MCP server (`/mcp`),
  `bench test` (skutečný test karet), diskety FDC-1/MFC-1A na webu, oprava livelocku zámku mezi jádry
  (nalezeno přes SWD). COM8 po zaseknutí zmizel z Windows: přepojit USB kabel DPI-1.
  **20. 10. dopoledne: `bench test` ověřený s Martinem na všech kartách v rámu** (RAM-1V, AND-1V s obrazcem, CGA-1V
  s monoskopem, ZRMD-1 s daty beze změny, MPH-1V s melodií, DSM-1V se smyčkou, klávesnice JPR-1V; firmware
  `docs/funkce/benchtest.md`). Superkapacitor ZRMD-1: 9,7 h bez napájení, data i hodiny v pořádku. RAM disk zapisuje
  na SD z kopie (chyby CRC při Prince of Persia pryč) a nejpozději 4 s po změně. V rámu teď ZRMD-1 místo MPH-1V.
  **20. 10. odpoledne:** paměť SAPI na webu (výpis s KOI-8, zápis, stažení, nahrání a start), obraz AND-1V a CGA-1V
  z videopaměti jako PNG, bench test pamětí navíc s March C- a na Z80 v plné rychlosti, cache RAM disku napřed
  vyhazuje nezměněné bloky, MFC-1A na webu, MCP server DPI-1 připojený v Claude Code (`dpi1`). V `DPI.INI` teď
  MFC-1A místo FDC-1. **20. 10. večer: lehký debugger, etapa 1** (zastavení přes NMI do obsluhy v půjčené RAM
  0066h–00D1h, registry a jejich změna, pokračování; web Debug s disassemblerem Zilog / Intel 8080, konzole
  `debug`, MCP `debug`; firmware `docs/funkce/debug.md`). Web DPI je od 20. 10. večer i česky (podle prohlížeče
  nebo tlačítkem CZ / EN). Týž večer s Martinem ověřené systémy ZPS-4 (Peřina z RPD-1 i FDC-1, ELIS) s emulovanou
  RMD-1 (firmware `docs/karty/rmd1.md`); Peřina z RPD-1 (MOR62Z) dá konzoli na DSM-1V, když je při startu
  připojené PC (/DCD), MOR62ZF a ELIS ne. Večer 20. 10. byla v rámu DPI-1L (regrese firmwaru prošla), **od ~22 h zase DPI-1 s 0.4.0**
  (`bench test` na všech kartách, ZRDBENCH; ZRMD-1 venku, emulovaná ZRD-1V na 60h s obrazem PoP). **Etapa 2 hotová týž večer:** body přerušení RST 30h
  (klik na řádek kódu na webu, `debug break/clear`), Step a Over, ověřeno na CP/M i testovacím programu. **21. 10. v noci:** emulovaný RAM disk na DPI-1
  rychlejší (rychlá cesta jádra 1, `DEVIO_WRITE_ORDER`; `INIR` 27,9 → 25,6 T na bajt, `OTIR` 29,0 → 24,9 T, PIO beze
  změny; firmware `docs/devio.md`, `docs/mereni.md`). Další nápady (výkon her z emulovaného RAM disku, odposlech
  AND-1V jen bez zásahu do PIO) ve firmwaru `docs/plan.md`. **21. 10. dopoledne:** noc s PoP 6 h 20 min bez chyby,
  virtuální COM (emulovaná DSM-1V přes telnet) ověřený, emulace RAM-1V s novým kódem ověřená a nová **pojistka**:
  když je v rámu i karta RAM-1V, DPI emulaci vypne, ve vaně na webu je RAM-1V červeně orámovaná (firmware
  `docs/funkce/ram1v.md`). Cizí `OUT` na DPI-1 čeká ~1 µs (kandidát na změnu PIO, firmware `docs/plan.md`).
  **21. 10. odpoledne a večer:** terminál CP/M na webu (písmo AND-1V) a MCP `cpm`, LED D3 a tlačítko BTN ověřené,
  oprava zaseknutí CP/M v přístupu na PMD32-SD (monitor sběrnice resetoval karty po jednom vzorku; jedna delší
  událost se ještě sleduje), telnet převezme nový klient (firmware `docs/mereni.md`, `docs/plan.md` bod 12).
  Regrese DPI-1L týž večer prošla; na noc 21./22. 10. zpět DPI-1 s nočním testem linek (firmware `docs/plan.md` 9a).
  **23. 10. odpoledne: debugger etapa 3** (podmíněné body, Over přes smyčku, `debug to`; obsluha NMI odolná proti
  dvojitému NMI), na DPI-1 nahraný, nevydaný (firmware `docs/funkce/debug.md`). **23./24. 10.:** vada RAM-1V objasněná
  (slabé buňky čipu + rušení na /CS A, 22 pF na /CS A pomáhá), `RAMTEST.COM` pro kohokoli, DPI-1 pozná fyzickou kartu
  na portech emulované (ztlumí emulovanou); regrese DPI-1L prošla, **vydáno 0.4.3** (`v0.4.3` s `.uf2` a `RAMTEST.COM`).
  Od ~22:45 v rámu zase DPI-1 s 0.4.3 (firmware `docs/pracoviste.md`), DPI-1L venku. V noci změřené /INT1:
  dvojité NMI se nepotvrdilo, špičky jen při WAIT (`docs/navrh.md`). `RAMTEST L` přes noc s 22 pF: 0 chyb.
  **22. 10. ráno:** zaseknutí po 80 min = přetečení `time_us_32()` v `dpi_bus_sapi_running()` (reset karet 71,6 min po
  resetu SAPI), opraveno a na DPI-1 nahráno v 7:49 (firmware `docs/mereni.md`), chyba je i v 0.4.0. Ověřeno v 9:04
  (72 min bez resetu karet), **vydáno 0.4.1** (`v0.4.1` na GitHubu s `.uf2`); DPI-1 v rámu má tentýž kód s číslem 0.4.0.
  Večer 22. 10. vzorová SD karta (firmware `sd/`): všechny varianty A–F ověřené na DPI-1 s Martinem, monitory v `/ROM`;
  na SD DPI-1 je teď vzorový obsah (původní v `/_PUVODNI`, web `dpi.local`). DPI-1L s firmwarem z `main` prošla,
  **vydáno 0.4.2** (`v0.4.2` s `.uf2` a zipem vzorové karty). Od ~23:30 v rámu zase DPI-1 s 0.4.2 a původním
  obsahem SD (`dpi1.local`, vzorový obsah v `/_DEMO`); DPI-1L venku se vzorovou kartou.
  Den 22. 10. 9–17 h test linek bez zaseknutí (XMODEM B 22/22), regrese okna C000h v pořádku. Večer web odolnější
  (opakování GET, sloty), reset s namapovaným oknem resetuje karty, SD uklizená (firmware `docs/pracoviste.md`).
- Zjištění pro rev 1.1 jsou v `docs/navrh.md` (latch U9 přežije reset Pico, /RTL bez odporu, /RES jen v U6).
- **2026-11-04: rev 1.2** ve větvi `rev-1.2` (Martin: sjednotit DPI-1 i DPI-1L na rev 1.2 a vydat veřejně; jen
  mírné změny, signálové cesty neměnit, autorouter nepouštět): 4 vrstvy (In1 GND, In2 +5V / +3V3), microSD push-push
  Hirose DM3AT-SF-PEJM5 (Mouser 798-DM3AT-SF-PEJM5), R6 330R do /RTL (naplocho v mezeře U1/U4, prokov a kousek B.Cu), R7 10k pull-down /RES, C16 220p
  na /INT1 (DNP). Deska upravená skriptem `tools/rev12_pcb.py` z rev 1.0, ERC a DRC čisté, BOM pro Mouser hotový.
  Výrobní data rev 1.2 vygenerovaná 2026-11-04 (Martin), zatím neobjednaná. Popis v `docs/navrh.md` (Rev 1.2). DPI-1L má totéž v `..\SAPI_DPI-1L`.
  `gen_pcb.py` / `build_pcb.sh` dělají dvouvrstvou rev 1.0 a přepíšou desku: na rev 1.2 nespouštět.
- **2026-11-05: DPI-1S** (SMD varianta k osazení v JLCPCB, uživatel dopájí jen FRB) v `smd/`: díly se skladem
  v JLCPCB (`smd/docs/dily.md`, logika stejných typů v TSSOP/SOIC, U9 SN74HCT273PWR, D1 SS14, USB-C + USBLC6, BOOTSEL),
  schéma ze skriptu (zapojení = DPI-1 rev 1.2, `smd/tools/net_compare.py`), deska 4 vrstvy naroutovaná Freeroutingem
  (`smd/tools/build_pcb.sh`, DRC 0 chyb). Popis `smd/docs/navrh.md`. Tlačítka Yuandi TS-1091C-A9 (hmatník 3,7 mm přes hranu),
  Pico 2W jen 13 ks v JLCPCB (TP2 = D− Martin ověřil). Natočení v CPL opravené podle náhledu JLCPCB (`JLC_FIX`). Výrobní data pro JLCPCB 2026-11-05 (`smd/production/`, `python smd/tools/gen_jlc.py`), náhled osazení zkontrolovaný,
  pushnuto; Martin DPI-1S 2026-11-05 objednává u JLCPCB.
  **2026-11-18: 5 kusů DPI-1S z JLCPCB.** 2 z 5 se ohlásí na USB, 3 ne (podezření na pájení). Deska č. 1
  (Pico `CF38E8E7DE03ECEA`, COM25/COM24) na stole v pořádku: kontrola desky, U6, BTN, RESET, karta SD, +5 V ze zdroje
  (60 mA, LED D3 přes latch U9); BOOT nešel kvůli studenému spoji zemního vývodu SW3 (Martin propájel).
  **2026-11-20 v noci: deska č. 1 s FRB v SAPI, hardwarový test vše PASS** (`smd/docs/oziveni.md`). Postup a skript pro
  každou novou kartu (i novou DPI-1 rev 1.2): `docs/oziveni.md`, skript `tools/hwtest/board_test.py` a program
  `tests/z80/hwbus.asm` ve firmwaru (jen USB, dva COM porty). Neověřené zůstaly jen výstupy MAP1/MAP2 (U11, jen
  s RAM-1V venku); Wi-Fi a web po doplnění `SECRET.INI` (Martin) v pořádku. DPI-1S č. 1: USB-C COM25 konzole, COM24 DSM-1V A,
  web `dpi.local` 192.168.1.226.
  Freerouting 2.4.1 a Java 25 na tomto PC v `E:\SAPI_GIT\Tools\`.
- **2026-11-20 ~02 h: nová DPI-1 rev 1.2 č. 1 (THT) hardwarový test vše PASS** (`docs/oziveni.md`), v rámu ona (micro
  USB COM27 konzole, COM28 DSM-1V A, web `dpi.local` 192.168.1.173), DPI-1S a stará DPI-1 venku. Pozor: push-push
  slot microSD na rev 1.2 vysune kartu při zasouvání do rámu. Ve firmwaru zapsané nálezy z testů: `docs/plan.md`
  body 15 a 16 (16: DPI občas hlásí „SAPI vypnuté“ a pak resetuje SAPI, nejspíš latch U9 s hodnotou U6, HOLD).
  Stav pracoviště: firmware `docs/pracoviste.md`.
- **Na co navázat (2026-11-20, Martin: obě karty otestované a fungují, pokračovat na jiném PC):**
  1. firmware `docs/plan.md` bod 16 (DPI občas vidí SAPI jako vypnuté a resetuje ho; Saleae, místa zápisu latche),
  2. bod 15 (trace, `bus int0` IM 1, `bus cycles all`, IDE-1 po chybě SD) a bod 17 („později“: verze `DPI.COM`,
     Wi-Fi/IP v `DPI INFO`),
  3. výstupy MAP1/MAP2 (U11) s kartou RAM-1V venku, vadné kusy DPI-1S 2–5 (`smd/docs/oziveni.md`).
- **2026-11-30:** README s tabulkou součástek (DPI-1 z `gen_bom.py`, DPI-1S z BOM pro JLCPCB) a XLSX pro Mouser BOM Tool
  ze skriptu (staré ruční XLSX bylo rev 1.0). Díly ověřené na cz.mouser.com, asi 1 330 Kč za kartu; skladem nebyly U12
  MCP100-450DI/TO (dodávka 2027-04-26, náhrada MCP100-460DI/TO), D3 WP710A10GD (2026-12-07) a RN2 jen 1 ks. Martin:
  BOM nechat beze změny, jen poznámka v README.
- **2026-12-03:** v rámu DPI-1 rev 1.2 (Debug Probe na ní), od odpoledne **`http://dpi1.local/`** (`[web] name=dpi1`,
  192.168.1.173), MCP `dpi1` v Claude Code míří sem; PMD32-SD na DPP-1 kanál 2 podle BIOSu ECMONu v rámu. Firmware po
  0.5.3 (nevydáno): `bench check` ověří fyzickou ZRD-1V (256 čtení 60h v bráně při startu), popisky tlačítek na webu,
  FTP podle Unicardu (MLSD, MFMT, obraz v použití čitelný, 1 MB/s), MCP `write_file`, `ini_set`, `move`, `mkdir`,
  `copy`. Podrobně firmware `CLAUDE.md`, `docs/pracoviste.md`, `docs/mereni.md`.
- **2026-12-05:** firmware **0.6.0 vydaný** (první veřejné vydání), repa SAPI_DPI-1, SAPI_DPI-1L a SAPI_DPI-firmware
  **veřejná** (historie repa firmwaru přepsaná: na jiném počítači ho znovu naklonovat, ne `git pull`). Večer DPI-1
  zpět v rámu a celá na 0.6.0: firmware z vydání po síti, SD karta na vzorovou kartu 0.6.0, na fyzické ZRMD-1 (A:)
  `DPI.COM` 0.6.0 a nové programy. Podrobně firmware `docs/mereni.md`.
- **2026-12-05 pozdě večer:** firmware **0.6.1 vydaný** (oprava nahrávání přes web), DPI-1 v rámu s ním běží; README
  odkazuje na poslední vydání.
