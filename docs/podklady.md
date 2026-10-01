# DPI-1 – podklady a zjištění (rešerše)

Shrnutí rešerše okolních projektů (`D:\History\SAPI\GIT\*`), webu sapi.cz / 8bity.cz / pmd85.cz
a MZPico projektů. Slouží jako kontext pro návrh desky DPI-1 (Raspberry Pi Pico na sběrnici SAPI-1).
Sepsáno 2026-10-01.

## 1. Systém, ve kterém deska poběží

- Procesorová deska **JPR-1V** (Libor Lasota, pmd85.cz/?page_id=2120): **Z80**, CPU 2/4 MHz (TURBO,
  přepínatelné za chodu), **hodiny sběrnice FI2 = 2 MHz** vždy. 100% kompatibilní s JPR-1Z.
  - Boot ROM 0000–07FF (28C64, 2 banky po 2 KB), vypíná se **OUT 00h**. Porty JPR: 00h–07h (rezervováno).
  - Datová sběrnice: 74LS245, /OE=/AEN, DIR k CPU jen při /MR, /IOR, /INTA → periferie smí budit D0–D7
    jen během svého /IOR (případně /INTA při dodání vektoru, a při /MR pro paměťové karty).
  - Řídicí signály buzeny 74LS125, /MR,/MW,/IOR,/IOW jdou do Z při HOLD/BUSAK.
  - Adresa jde z CPU nebuferovaná na konektor, bufferují ji dva **8282** na backplane ve slotu X1.
  - RDY → Z80 /WAIT (1k pull-up na JPR), /INT0 → Z80 /INT, /INT1 → Z80 /NMI, /HOLD → /BUSRQ.
  - Pin 7 = /REF (refresh pro RAM-1Z), STSTB generuje 74LS123 (~100 ns).
- **Backplane ARB-1C 8slot** (EC1045, Martinova varianta): 200×165 mm, rozteč slotů 20 mm, X1 = CPU (klíč F3),
  X2–X8 periferie (klíč **C6**). Pull-upy 10k na /MR,/IOR,/MW,/IOW; R1–R4 (FI2,/INTA,/INT0,/INT1) neosazeny.
  Napájení ATX/AT, −5 V z 7905 nebo ATX, S4 (pin 48) může být +5VSB.
- Logika sběrnice: **5 V TTL (LS)**.

## 2. Konektor sběrnice a pinout (slot periferie X2–X8)

Konektor karty: **Tesla FRB TY 517 6211** (alt. TY5256211), 62 pin, vidlice úhlová s vodicím kolíkem,
2 řady × 31, **rozteč 2,5 mm** (ne 2,54!), rozteč řad 5,0 mm. Protikus na backplane TX 518 6212 / TX5186242.

| Pin | Signál | Směr (z pohledu karty) | Pin | Signál | Směr |
|---|---|---|---|---|---|
| 1 | /RTL (reset tlačítko, OC) | OUT | 2 | /HOLD (→ /BUSRQ) | OUT (OC) |
| 3 | RDY (→ Z80 /WAIT, L = čekej) | OUT (OC) | 4 | STSTB | IN |
| 5 | /HLDA (= /BUSAK) | IN | 6 | /M1 | IN |
| 7 | /REF (Z80) / INTE (8080) | IN | 8 | /RES (reset systému) | IN |
| 9 | /MR | IN | 10 | /IOR | IN |
| 11 | /MW | IN | 12 | /IOW | IN |
| 13 | /AEN | IN | 14 | /DEN (JPR-1V nebudí) | – |
| 15–18 | +5 V | | 19, 20 | 0 V | |
| 21 | S1 = MAP1 | | 22 | S2 = MAP2 | |
| 23 | A9 | IN | 24 | A15 | IN |
| 25 | A11 | IN | 26 | A14 | IN |
| 27 | A13 | IN | 28 | A12 | IN |
| 29 | A10 | IN | 30 | A8 | IN |
| 31 | D4 | BD | 32 | D3 | BD |
| 33 | D6 | BD | 34 | D5 | BD |
| 35 | D2 | BD | 36 | D7 | BD |
| 37 | D0 | BD | 38 | D1 | BD |
| 39 | A1 | IN | 40 | A0 | IN |
| 41 | A3 | IN | 42 | A2 | IN |
| 43 | A5 | IN | 44 | A4 | IN |
| 45 | A7 | IN | 46 | A6 | IN |
| 47 | S3 (−15 V) | | 48 | S4 = UZ (záložní +5 V / +5VSB) | |
| 49 | S5 | | 50 | S6 (+15/+30 V) | |
| 51, 52 | +12 V | | 53, 54 | 0 V | |
| 55, 56 | −5 V | | 57, 58 | −12 V | |
| 59 | /INT1 (→ /NMI) | OUT (OC) | 60 | FI2 (2 MHz TTL) | IN |
| 61 | /INTA | IN | 62 | /INT0 (→ /INT) | OUT (OC) |

I/O adresy: Z80 dekóduje jen A0–A7 spolu s /IOR, /IOW (na sběrnici není /IORQ ani /RD,/WR).

## 3. Formát karty

- **150 × 140 mm**, 2 vrstvy. Konektor sběrnice na hraně 140 mm (vlevo, x=0), přední hrana x=150
  (periferní konektory FRB TY 513 3011, 30 pin).
- Rozteč karet 20 mm → výška součástek cca ≤ 15 mm (strana součástek), ≤ 2 mm ze strany spojů.
- Souřadnice (strana součástek nahoře, počátek vlevo dole, konektor vlevo):
  - lichý pin n: x = 10,0; y = 107,5 − 2,5·((n−1)/2)
  - sudý pin n: x = 15,0; y = 107,5 − 2,5·(n/2 − 1)
  - pin 1 (10; 107,5), pin 2 (15; 107,5), pin 61 (10; 32,5), pin 62 (15; 32,5), střed y = 70
  - tělo konektoru x 0…8, y 23,5…116,5; čelo zarovnáno s hranou desky
  - montážní díry konektoru (5,0; 112,5) a (5,0; 27,5) pro šrouby M1,6 (JPR: NPTH 2,0 mm)
  - pady: vrták 0,8 mm, průměr 1,4 mm (DTR-1: 0,8128 / 1,4224)
- Další díry v desce (ZRD-1V): Ø3,0 mm na (3,125; 6,25), (3,125; 133,75), (144,375; 6,25), (144,375; 133,75).
- Kódovací klíč periferní karty: **C6**.

## 4. Mapa paměti a I/O (CP/M sestava s JPR-1V)

- RAM 0000–FFFF, boot ROM překrývá 0000–07FF do OUT 00h. AND-1Z/AND-1V video RAM **F800–FFFF**.
- MAP1 umožňuje RAM-1Z uvolnit spodních 16 KB (překrytí jinou pamětí).

| Porty | Karta |
|---|---|
| 00h–07h | JPR (00h W = BOOT off, 01–03 porty 3212) |
| 04–0F | MFC-1A / FDC-1 |
| 10h–13h (alt 14/18/1C) | DSM-1 / DMR-1 / DSM-1V / DTR-1 (10 modem, 11 UART stat., 12 data, 13 reset) |
| 20–25, 3C–3F | RPD-1 |
| 2C–2F | DPP-1 (PMD 32-SD) |
| 40–43 | RMD-1 |
| 43–4C | RKD-1 |
| 58–5F | IDE-1 (IDE 8255 / PMD 32-SD 8255) |
| 60h–63h | ZRMD-1 / ZRD-1V (60 data auto-inc, 61–63 adresa) |
| 70–7F | ZRMD-1 RTC |
| C0–CB | RMP-1 |
| D0–D3 | ROM-1 |
| F8–FF | PDS-1Z |

Pravděpodobně volné: 30–3B, 48–57, 64–6F, **80–BF**, CC–CF, D4–F7.

Poznámky: nepřítomné porty „plavou“ (DTR-1 zkušenost); monitor V5 detekuje AND-1 zápisem/čtením 3800h –
karta nesmí „echovat“ data. Časování: T = 500 ns při 2 MHz, systém očekává přístup ≤ 450 ns,
pomalejší karty RDY. Dlouhý WAIT/HOLD zastaví refresh DRAM (RAM-1/RAM-1Z) – pozor.

## 5. DTR-1 (předchozí deska, PSoC 5LP)

- CY8CKIT-059 napájený z +5 V přes Schottky 1N5817 → PSoC GPIO 5 V, **bez převodníků úrovní**.
- SRAM 628128 + 74LS245 (emulace RAM 0000–F7FF), emulace DSM-1 portů 10h–13h (konzole přes UART/MAX232),
  bus master přes /HOLD,/HLDA (ZRMD-1 dump/upload Intel HEX přes USB), trace M1 + RDY, reset přes BS170 na /RTL,
  OLED SSD1306 I2C, MAP1 trvale L.
- Poučení: RDY po startu držen v L až do inicializace (2 s USB); chybí timeouty při čekání na HLDA;
  CMOS prahy vstupů vs. TTL úrovně sběrnice jsou na hraně.

## 6. MZPico (vzor)

- **Frugal**: Pico přímo na 5 V sběrnici MZ-800 (bez bufferů), GP0–7 A0–7, GP8–15 D0–7, GP16 /EXWAIT,
  GP17 /M1, GP18 /INT, GP19 RESET, GP20 /IORQ, GP21 /RD, GP22 /WR, SD na SPI1 GP26/27/28 (CS na GND),
  VSYS přímo z +5 V (varování: nepřipojovat USB). KiCad 9, knihovny jako git submoduly MZPico/kicad-symbols,
  kicad-footprints. Pico: `MCU_Module:RaspberryPi_Pico` / `Module:RaspberryPi_Pico_Common_Unspecified`.
- **Deluxe**: 4× SN74LVC245A, sdílená 8bit sběrnice GP0–7 multiplexovaná (A0–7, A8–15, D0–7) přes /OE
  řízené PIO side-setem GP8–11 (EN0, EN1, EN2, RD0=DIR), řídicí vstupy přes 4. '245 natrvalo,
  /EXWAIT a /INT přímo. Napájení: P-MOSFET DMG2305UX ideální dioda (gate=VBUS) – USB i sběrnice současně.
- **Firmware** v0.4.0: pouze RP2040 (port na RP2350 nutný: PICO_BOARD=pico2_w, odstranit hardware_rtc,
  erratum E9 pull-down). Core1 obsluha sběrnice (PIO + polling), core0 WiFi (lwIP), USB MSC režim,
  emulace QD, FDC, ramdisků, cloud:/ přes HTTP, WebSocket NET.
- CI workflows: MZPico/github-actions (kicad-actions ERC/DRC, release gerbery, PDF, BOM).

## 7. Zdroje

- sapi.cz: arb-1.php (pinout), arb-1x.php, jpr-1z.php, doku2/zps.php, desky.php; PDF schémata `https://sapi.cz/sapi/pdf/<deska>.pdf`
- 8bity.cz: články DTR-1, IDE-1, ZRMD-1, JPR-1V (2024)
- pmd85.cz/?page_id=2120 (JPR-1V)
- Lokální: `..\ARB-1C_8slot`, `..\JPR-1V`, `..\ZRD-1V`, `..\SAPI_DTR-1`, `..\MZPico-800-*`
