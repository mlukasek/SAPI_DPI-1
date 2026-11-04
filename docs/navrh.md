# DPI-1 – návrh hardware

Stav: rev 1.0 vyrobená a ověřená v SAPI (2026-10), **rev 1.2 navržená 2026-11-04** (oddíl Rev 1.2, výrobní data hotová, zatím nevyrobená). Podklady a rešerše viz [podklady.md](podklady.md).

## Rozhodnutí (odsouhlaseno s autorem)

| Téma | Rozhodnutí |
|---|---|
| Modul | **Raspberry Pi Pico 2 W** (RP2350A + CYW43439). Pinově kompatibilní i s Pico W, firmware cílí na RP2350. |
| Rozsah | Plný přístup na sběrnici: **A0–A15, D0–D7, /MR, /MW, /IOR, /IOW**, /M1, /INTA, přerušení /INT0 a /INT1, RDY (WAIT), reset /RTL, čtení /RES, **bus master** (/HOLD, /HLDA, buzení adres i strobů), MAP1 a MAP2. |
| Převod úrovní | Buffery **74LVC245** (napájené 3,3 V, vstupy 5 V tolerantní). Výstupy na sběrnici přes **74HCT574/273** (5 V). Open-collector výstupy přes **74LS05**. |
| Montáž | Vše **THT, logika v DIL** (SAPI styl). Výjimka: slot microSD je SMD. |
| Pico | V patici (2× dutá lišta 1×20). **Anténa k přední hraně** karty, pod anténou je výřez v desce. |
| Extra | Žádný OLED ani UART. Ovládání přes WiFi a USB (CDC/MSC). |
| Přední hrana | Bez konektoru. Jsou tam jen Pico, SD karta, LED a tlačítka. |
| Nástroj | KiCad 10, projektové knihovny `lib/SAPI.kicad_sym` a `lib/SAPI.pretty`, jinak standardní knihovny KiCad. |

## Blokové zapojení

Pico 2 W má jen 26 volných GPIO (GP23–25 a GP29 používá WiFi modul). Adresa a data proto sdílí
8bitovou „vnitřní“ sběrnici **PB0–PB7 = GP0–GP7** a jednotlivé buffery se na ni připínají přes /OE
(časový multiplex řízený PIO, stejně jako MZPico Deluxe).

| Ref | Obvod | Strana A (sběrnice SAPI) | Strana B (Pico) | DIR | /OE |
|---|---|---|---|---|---|
| U1 | 74LVC245 | A0–A7 | PB0–7 | 3V3 (A→B) | ~OE_AL (GP8) |
| U2 | 74LVC245 | A8–A15 | PB0–7 | 3V3 | ~OE_AH (GP9) |
| U3 | 74LVC245 | D0–D7 | PB0–7 | DIR_D (GP11), H = sběrnice→Pico | ~OE_D (GP10) |
| U4 | 74LVC245 | **A = Pico** GP12–15, **B = sběrnice** /MR, /MW, /IOR, /IOW | (obráceně!) | MASTER (L = sběrnice→Pico, H = Pico budí) | GND |
| U5 | 74LVC245 | /M1, /INTA | GP16, GP17 | 3V3 | GND |
| U6 | 74LVC245 | stav: /RES, /HLDA, /AEN, MAP1, MAP2, ~BTN, CFG1, CFG2 | PB0–7 | 3V3 | ~OE_ST (GP22) |
| U7 | 74HCT574 | → A0–A7 (bus master) | D = PB0–7 | – | ~MASTER, CLK = CLK_AL (GP19) |
| U8 | 74HCT574 | → A8–A15 (bus master) | D = PB0–7 | – | ~MASTER, CLK = CLK_AH (GP20) |
| U9 | 74HCT273 | řídicí latch (viz níže) | D = PB0–7 | – | CLK = CLK_CTL (GP21), /MR = ~POR z U12 |
| U12 | MCP100-450DI/TO (TO-92) | supervisor +5 V: ~POR = L při +5V < ~4,38 V a ~350 ms po náběhu | | | |
| U10 | 74LS05 | OC: ~MASTER, /HOLD, /RTL, /INT0, /INT1, RDY | | | |
| U11 | 74LS05 | OC: MAP1, MAP2 (4 hradla rezerva) | | | |

### Řídicí latch U9 (74HCT273, nulovaný supervisorem U12 MCP100-450)

| Bit | Signál | Význam při log. 1 |
|---|---|---|
| Q0 | MASTER | Pico je bus master: povolí U7 a U8 (adresa) a otočí U4 (Pico budí /MR, /MW, /IOR, /IOW). Pouze po /HLDA = L! U4 má DIR přímo z MASTER, takže při chybějícím +5 V (Pico jen z USB) zůstává ve směru sběrnice→Pico. |
| Q1 | HOLD_O | /HOLD = L (žádost o sběrnici → Z80 /BUSRQ) |
| Q2 | RTL_O | /RTL = L (reset SAPI) |
| Q3 | INT0_O | /INT0 = L (→ Z80 /INT) |
| Q4 | INT1_O | /INT1 = L (→ Z80 /NMI) |
| Q5 | MAP1_O | MAP1 = L |
| Q6 | MAP2_O | MAP2 = L |
| Q7 | LED_O | LED D3 (uživatelská) svítí |

Nulový stav (po zapnutí) = vše neaktivní. ~MASTER vzniká z MASTER přes 74LS05 (OC) s pull-upem 4k7 na +5 V.

### Stavový registr U6 (čtení: ~OE_ST = L, DIR_D jedno, ostatní /OE = H)

| PB | Signál |
|---|---|
| 0 | /RES |
| 1 | /HLDA |
| 2 | /AEN |
| 3 | MAP1 |
| 4 | MAP2 |
| 5 | ~BTN (tlačítko SW2, L = stisknuto) |
| 6 | CFG1 (jumper JP1, L = osazen) |
| 7 | CFG2 (jumper JP2, L = osazen) |

## Přiřazení GPIO (Pico 2 W)

| GPIO | Signál | Pozn. |
|---|---|---|
| GP0–GP7 | PB0–PB7 | sdílená sběrnice adresa/data/stav/latche |
| GP8 | ~OE_AL | pull-up 10k (po resetu buffery vypnuté) |
| GP9 | ~OE_AH | pull-up 10k |
| GP10 | ~OE_D | pull-up 10k |
| GP11 | DIR_D | H = čtení ze sběrnice, L = Pico budí D0–D7 |
| GP12 | ~P_MR | /MR (vstup; výstup v režimu master) |
| GP13 | ~P_MW | /MW |
| GP14 | ~P_IOR | /IOR |
| GP15 | ~P_IOW | /IOW |
| GP16 | ~P_M1 | /M1 |
| GP17 | ~P_INTA | /INTA |
| GP18 | WAIT | H = RDY na sběrnici L (vloží WAIT). Pull-down 1k. |
| GP19 | CLK_AL | náběžná hrana zapíše PB → U7. Pull-down 4k7. |
| GP20 | CLK_AH | náběžná hrana zapíše PB → U8. Pull-down 4k7. |
| GP21 | CLK_CTL | náběžná hrana zapíše PB → U9. Pull-down 4k7. |
| GP22 | ~OE_ST | pull-up 10k |
| GP26 | SD_SCK | SPI1 SCK |
| GP27 | SD_MOSI | SPI1 TX (CMD) |
| GP28 | SD_MISO | SPI1 RX (DAT0) |
| RUN | ~RUN | tlačítko SW1 = reset Pico |
| VSYS | VSYS | z +5 V sběrnice přes 1N5817. USB a sběrnici lze připojit současně. |

Vlastnosti využívané PIO:
- Side-set GP8–11 (4 piny za sebou) řídí multiplex.
- `in pins` / `wait` na GP12–15 (stroby) a GP0–7 (data).

SD karta: SPI, CS (DAT3) trvale na GND, stejně jako MZPico (kompatibilní s jeho `hw_config`).

## Bezpečnost a časování (poznámky pro firmware)

- Smí být aktivní **vždy jen jeden** z ~OE_AL, ~OE_AH, ~OE_D, ~OE_ST, jinak vznikne zkrat na PB.
  Když je PB výstupem Pico (zápis do latchí, budí D), musí být všechny ~OE v H. Výjimka: ~OE_D = L s DIR_D = L.
- Do režimu bus master vstupovat v tomto pořadí:
  1. HOLD_O = 1
  2. čekat na /HLDA = L (s timeoutem!)
  3. připravit adresu v U7 a U8
  4. MASTER = 1
  5. Pico budí GP12–15 (nejdřív všechny H, pak stroby)

  Při ukončení: GP12–15 = H a vstup, MASTER = 0, HOLD_O = 0.
- **Backplane ARB-1C, jumper JP3** (ověřeno ve schématu ARB-1C). Střední pin vede na /OE adresních latchí 8282
  pro slot X1, jejichž STB drží R5 v H, takže jsou trvale průchozí.
  - Poloha 2–3 = /AEN: standardní poloha pro JPR-1V v X1. Při HOLD jde /AEN do H a 8282 se odpojí, bus master pak funguje.
  - Poloha 1–2: /OE trvale H (výstupy v Z). Slouží pro CPU desky zasunuté v běžném slotu.
- Dlouhý HOLD/WAIT zastaví refresh DRAM s obnovou ze Z80 (RAM-1, RAM-1Z). DMA dávky proto krátké.
  RAM-1V je statická (SRAM), tam to nevadí (opraveno 2026-10-18 podle autora).
- RDY (WAIT) aktivovat rychle po sestupné hraně strobu. Uvolnit, až jsou data na sběrnici.
- U5 nemá /OE: /M1 a /INTA jsou vidět trvale.

## Napájení

- +5 V ze sběrnice (piny 15–18), GND (19, 20, 53, 54). ±12 V, −5 V ani S3–S6 se nepoužívají.
- Na 5 V: U7, U8, U9, U10, U11, U12, pull-up ~MASTER.
- Na 3V3 z Pico (pin 36, max cca 300 mA): U1–U6, SD karta, pull-upy.

## Mechanika

- Karta 150 × 140 mm, 4 vrstvy (rev 1.0 dvouvrstvá), konektor FRB TY 517 6211 (rozteč 2,5 mm), klíč C6. Detaily viz podklady.md.
- Výška součástek ≤ 15 mm (rozteč slotů 20 mm). Pico v patici má cca 13–14 mm. **V praxi (Martin 2026-10-18):** s Pico
  v dutinkových lištách se karta do vedlejšího slotu už nevejde, se zapájeným Pico ano.
- Anténa Pico u přední hrany (x = 150) nad výřezem v DPS. Pod anténou ani u ní žádná měď.

## Rev 1.2 (2026-11-04, výrobní data hotová, zatím nevyrobená)

Revize před veřejným vydáním, stejné číslo jako DPI-1L rev 1.2 (rev 1.1 DPI-1 nebyla). Zkušenosti z rev 1.0, jen
mírné změny, **firmware se nemění**. **Signálové cesty zůstaly jako v ověřené rev 1.0**, autorouter se nepouštěl:
desku upravil skript `tools/rev12_pcb.py` přímo na rev 1.0 (jednorázově, na desce rev 1.2 už nic neudělá).

- **4 vrstvy:** F.Cu signály, **In1.Cu GND** přes celou desku, **In2.Cu napájení**, B.Cu signály. Cesty a prokovy
  GND, +5V a +3V3 jsou pryč (kromě +3V3 k měřicímu očku TP2, to leží v oblasti +5V), THT vývody jdou do ploch přes
  tepelné můstky, vnější rozlití GND zůstává.
  - In2.Cu: **+5V** = pruh u J1 (x < 74, y < 112, J1, C1, TP1) + horní pás (y < 81, D1) + prostřední sloupec
    U7–U12 (x 113–149, do y 164). **+3V3** = sloupec U1–U6 (x 74–112, y > 81) + dolní pás (y > 164) + pravá část
    (x > 149,6: Pico, RN1, RN3, C2, C15, R5, J2) s úzkým pásem vlevo od řad vývodů Pico a J3/J4 (x 146,2–149,6,
    y 58–93). Mezi oběma plochami 0,6 mm. Řady vývodů s roztečí 2,54 mm plocha mezi vývody neprojde, pás je obchází.
  - Zakázaná oblast pod anténou Pico platí i pro vnitřní vrstvy (je ve výřezu desky).
- **microSD push-push Hirose DM3AT-SF-PEJM5** (JLCPCB C114218, Mouser 798-DM3AT-SF-PEJM5; footprint i 3D model jsou
  v knihovně KiCadu) místo Molex 104031-0811, **na stejném místě** (střed (191,1; 101), rot 90). Kontakty má vzadu
  (x = 183,38, y 98,22 DAT2 až 105,92 DAT1), o 13 mm dál od hrany než Molex, a pod tělem zakázané oblasti na F.Cu.
  - Linky z RN3: DAT2 a MOSI po F.Cu (45° dolů, pak rovně do vývodu), MISO a DAT1 dolů po B.Cu (DAT1 mezi CFG2
    a CFG1) a prokovem pod linku MOSI. SCK z Pico: původní cesta po B.Cu kousek dál, prokov (184,29; 90,6) a po F.Cu
    pod tělem slotu vpravo od kontaktů. GND a +3V3 slotu prokovy do ploch, horní stínění prokovem na GND.
    Kontakt vložené karty (9, 10) nezapojený.
  - C15 (100 nF u SD) je pod slotem (176; 109,6), původní místo leželo v cestě linkám.
  - Zasunutá karta vyčnívá asi 4,9 mm přes hranu: zatlačit = vysunout.
- **R6 330 Ω do série s /RTL** (U10 pin 6 budí teď síť `/RTL_OC`, R6 ji spojí s /RTL na sběrnici). Omezí proud LS05
  při vybíjení 20 µF na JPR-1V (dřív špička až 50 mA, LS05 má I_OL 8 mA). R6 leží v mezeře mezi U1 a U4 svisle
  (nápad Martina): vývod 2 na rovném úseku /RTL (96; 111,45, strana U10), vývod 1 o 10,16 mm níž (96; 121,61, mezi
  MAP1 a MAP2 na F.Cu, mezi /M1 a /INTA na B.Cu). Z něj vede B.Cu k prokovu na /RTL (93,6; 111,45, strana J1),
  úsek /RTL mezi prokovem a vývodem 2 je pryč. Ležící ve směru cesty se nevešel (patice U4).
- **R7 10 kΩ, pull-down na /RES** (vývod 1 na cestě /RES u J1 (69,46; 84,27), vývod 2 do GND). Vstup /RES v U6
  (74LVC245) při vypnutém SAPI plaval. S R7 čte L. Firmware ho nepotřebuje, lze neosadit.
- **C16 220 pF na /INT1** (NMI), **standardně neosazený** (DNP, v BOM pro Mouser není; KEMET C322C221J1G5TA,
  Mouser 80-C322C221J1G). Proti špičkám 4–6 ns na /INT1 při WAIT (změřeno 2026-10-24, dvojité NMI se
  nepotvrdilo). Cesta /INT1 se neposouvala: na desce nevede vedle RDY/WAIT a hodiny Z80 (FI2) po DPI-1 nevedou,
  souběh je jen s CLK_CTL (mění se jen při zápisu do U9). Špičky tedy nejspíš vznikají v konektoru nebo na sběrnici,
  pomůže hlavně souvislá zem v In1.
- Potisk „rev 1.2  2026-11  8bity.cz“, popisky J2 a U12 posunuté (překryv potisku). Pole U7, U8 (SN74HCT574N)
  a C1 (EEU-FC1E470H) jako ve schématu, hodnoty C1 a C2 podle objednaných dílů (47u/25V, 10u/50V).
- **Kontrola:** ERC 0 chyb, 17 varování jako v rev 1.0. DRC 0 chyb, 0 nespojených, schéma odpovídá desce,
  4 původní varování potisku u výřezu antény.
- **Nevzato do rev 1.2** (velký zásah nebo chybí GPIO): nulování latche U9 při resetu Pico (firmware ho nuluje hned
  po startu), /RES jako hrana na GPIO, vedení /INT1 jinudy, rozpoznání krátkého vypnutí SAPI (s R7 ho pozná
  firmware podle /RES v L), CS karty na GPIO.

## DPS rev 1.0 – stav

- Schéma `DPI-1.kicad_sch` (A2, 1 list) a DPS `DPI-1.kicad_pcb` jsou vygenerované skripty v `tools/`.
  Od teď se upravují ručně v KiCadu.
- DPS: 150 × 140 mm, 2 vrstvy, signály 0,25 mm, +5V a VSYS 1,0 mm, +3V3 a GND 0,6 mm,
  prokovy 0,7/0,35 mm (napájení 1,0/0,5 mm), min. šířka 0,15 mm (krk u microSD), GND polygon na obou vrstvách.
  Routing: Freerouting 2.4.1, 100 % spojů.
- ERC: 0 chyb, 17 varování. Jde o očekávané pin_to_pin: nepoužité vstupy '245 na GND, sdílení MAP1/MAP2
  (OC výstup U11 + čtení U6) a DAT3 microSD na GND.
- DRC: 0 chyb, 2 varování. Potisk obrysu Pico zasahuje do výřezu pro anténu (kosmetické).
- Montážní díry konektoru FRB: šrouby M1,6 (díry NPTH 2,0 mm), zespodu se utahuje matice, proto je ve footprintu kolem obou děr keepout
  r = 3 mm (F.Cu i B.Cu: žádné cesty, prokovy ani polygon).
- microSD (J2) je otvorem k přední hraně, karta vyčnívá asi 3 mm za hranu desky (rev 1.0; rev 1.2 push-push asi 4,9 mm).
- Výstupy v `docs/`: `DPI-1_schema.pdf`, `DPI-1_BOM.csv`, `DPI-1_top.png`, `DPI-1_bottom.png`.

## Otevřené body / k ověření

- [x] Footprint FRB TY 517 6211 (`lib/SAPI.pretty`) ověřen 2026-10-01 podle katalogu TESLA (sv. 3, str. 620–626)
  a desky DTR-1: rozteč 2,5/5 mm, L 75, M 85, tělísko 93 × 8 mm, řady 10 a 15 mm od hrany, díry M1,6. Viz podklady.md.
  Kupovat **TY 517 6211/62** (varianta 6241 má matici M2,5 a do děr 2,0 mm nepasuje).
- [x] Polarita a význam MAP1/MAP2 (změřeno 2026-10-18 v sestavě autora, firmware `docs/mereni.md`): port 63h b7–b6
  karty RAM-1V = MAP2, MAP1. Při MAP1 = L má RAM-1V díru F800h–FFFFh (AND-1V), při MAP1 = H díru C000h–FFFFh,
  CGA-1V je tam při MAP1 = MAP2 = H. MAP2 RAM-1V ignoruje. MAP budí karta RAM-1V, DPI je v U6 čte. Při emulaci RAM-1V
  je budí DPI přes U9 a 74LS05 (funguje, karta RAM-1V je pak venku).
- [x] WAIT při 4 MHz: u paměťových cyklů ho DPI nepotřebuje. Okno paměti i emulace RAM-1V odpovídají bez čekacích
  taktů (PIO + DMA, data M1 nejpozději 252 ns po /MR, Z80 je bere ve 328 ns: rezerva asi 80 ns). U I/O jde RDY dolů
  52–72 ns po /IOR, termín je asi 320 ns. TURBO vypínat není potřeba.
- [x] Mechanika: výška Pico vůči rozteči slotů 20 mm (Martin 2026-10-18): **s Pico v dutinkových lištách se karta do
  vedlejšího slotu nevejde, se zapájeným Pico ano.** Vedle DPI-1 s paticí tedy nechat slot volný, nebo Pico zapájet.
  Rev 1.1: zvážit nízké lišty, nebo Pico rovnou pájet. Přístup k USB (konektor Pico míří dovnitř karty).
  Rev 1.2: deska beze změny, v návodu: Pico zapájet nebo nízké dutinkové lišty, pokud má být vedlejší slot obsazený.
- [x] Výrobní data rev 1.0 (gerbery, vrtání) hotová a deska vyrobená (2026-10-02).
- [x] Rev 1.2: pull-down na /RES ověřený 2026-11-04 na DPI-1L (4k7 na GPIO): /RES při vypnutém SAPI čte 0,
  zapnutí i krátké vypnutí firmware pozná, resety v pořádku (firmware `docs/mereni.md`). Na DPI-1 (R7 10k do
  74LVC245, bez erratu E9) stejný princip, na desce zatím nezkoušeno.
- [x] Rev 1.2: výrobní data (gerbery se 4 vrstvami, vrtání) vygenerovaná 2026-11-04 (`production/`).
- [ ] Rev 1.2: objednávka a ověření v SAPI.

### Zjištění při srovnání s DPI-1L (2026-10-17, pro firmware a rev 1.1)

Celý rozbor: `SAPI_DPI-firmware/docs/dpi1.md`.

- [ ] **Latch U9 přežije reset Pico** (pád, watchdog, nahrání firmwaru), nuluje ho jen U12 při náběhu +5 V.
  Při MASTER = 1 by U4 budil stroby sběrnice z nenastavených GP12–15. Firmware musí U9 vynulovat jako první věc
  po startu. Rev 1.1: zvážit nulování U9 i při resetu Pico.
- [ ] **/RTL bez sériového odporu:** LS05 (I_OL 8 mA) vybíjí 20 µF na JPR-1V přes R13 100 Ω, špička až 50 mA, τ ≈ 2 ms.
  Rev 1.1: 330 Ω do série jako R1 na DPI-1L. **Rev 1.2: R6 330 Ω.**
- [ ] **/RES je jen v U6**, takže chybí hrana pro přerušení. Pulz /RES po /RTL trvá jednotky µs, firmware ho musí
  chytat častým čtením U6 v PIO.
- [ ] **Možný zákmit na /INT1 (NMI), 2026-10-23, k prozkoumání později:** při testu debuggeru se jednou z asi 40
  zastavení vzalo NMI dvakrát. Druhé přišlo hned po první instrukci obsluhy, tedy jednotky µs po prvním, zhruba
  v době náběžné hrany pulsu 2 µs přes U9 a 74LS05 (otevřený kolektor, pull-up, pomalý náběh). Softwarový souběh
  zápisů do latche to podle rozboru není. Neměřeno. Firmware je proti tomu teď odolný (/INT1 dole až do zastavení
  obsluhy, pak RETN na 0066h; firmware `docs/funkce/debug.md`, „Dvojité NMI“). Ověřit: Saleae (analogově i digitálně)
  na /INT1 u JPR-1V a `debug stop` ve smyčce, případně jinde i `bus nmi`. Kdyby se zákmit potvrdil, pro rev 1.1
  zvážit menší pull-up nebo Schmittův obvod a pro jiné uživatele NMI (např. `bus go`, `bus run`) to samé ošetření.
  **Změřeno 2026-10-24 v noci** (firmware `docs/mereni.md`): pull-up na /INT1 je (5,05 V), sestupná hrana ~60 ns,
  náběžná RC ~100 ns, monotónní. Při WAIT od DPI (RDY dole) jsou na /INT1 dole špičky 4–6 ns po hranách CLK
  (na DPI i na Z80, se zemí sond), jinak ne; RDY z téhož U10 je čisté. 100× `debug stop` bez dvojitého NMI.
  Pro rev 1.1 případně: vedení /INT1 dál od WAIT/RDY a CLK/FI2 (pin 60 sběrnice je vedle /INT1), malý
  kondenzátor na /INT1 u U10 (100–220 pF, hrana zůstane pod 1 µs) nebo NMI bez WAIT okolo.
- [x] **Rozpoznání desky firmwarem:** pull-up 10k na GP8–11 a GP22, pull-down 4k7 na GP19–21 (DPI-1L tam má
  sběrnici). Ověřeno na obou deskách (DPI-1L 2026-10-17 i bez SAPI a mimo rám, DPI-1 2026-10-18: „board check OK“).

## Poznámky k volbě součástek

- **Napájecí cesty:** +5V a VSYS mají 1,0 mm, +3V3 a GND 0,6 mm. Už 0,6 mm unese přes 1 A při oteplení 10 °C, odběr desky je
  odhadem do 0,5 A (Pico 2 W s WiFi špičkově ~300 mA, SD karta ~100 mA, logika desítky mA). GND je navíc
  rozlitý na obou vrstvách.
- **HCT místo LS u U7, U8, U9** ('574/'273):
  - Jejich vstupy budí Pico 3,3 V přes sdílenou sběrnici PB. HCT má vstupy CMOS s TTL prahy, tedy nulový
    vstupní proud. LS by každou linku PB zatěžoval proudem až 0,4 mA v úrovni L.
  - Hodiny CLK_AL/AH/CTL drží v klidu v L pull-down 4k7. U LS vstupu by proud 0,4 mA × 4k7 dal ~1,9 V,
    tedy neplatnou úroveň. Pull-down by musel být pod 1k.
  - Výstupy HCT jsou rail-to-rail 5 V a pro TTL vstupy karet na sběrnici stačí.
- **74LS05** zůstává LS, protože open-collector inverter v řadě HCT běžně v DIL není. Jeho vstupy
  (WAIT z Pico s pull-downem 1k, výstupy U9) jsou na to dimenzované.
- **Nulování latche U9 po zapnutí** je nutné. Jinak by se 273 probudil v náhodném stavu a dokud ho firmware
  nepřepíše (stovky ms, nebo vůbec, pokud chybí Pico), mohl by aktivovat MASTER (kolize s CPU), /HOLD, /RTL,
  INT nebo MAP. Původní RC + dioda byly nahrazeny supervisorem **MCP100-450DI/TO** (TO-92, bondout D:
  1 = /RST, 2 = VDD, 3 = VSS, push-pull, typicky 350 ms). Nulování ze sběrnicového /RES nebylo zvoleno:
  bez CPU desky chybí a /RTL by se přes /RES sám zrušil.
- **Doplňky:**
  - SW1 resetuje Pico (RUN), spolu s BOOTSEL slouží k nahrání firmwaru.
  - SW2 je uživatelské tlačítko, JP1 a JP2 konfigurační jumpery. Obojí firmware čte přes U6.
  - D3 je uživatelská LED (bit Q7 latche U9), D4 indikuje napájení 3,3 V.

## Čelní panel a měřicí body (změny po rev 1.0 – návrh)

- **Čelní hrana = ovládací panel:**
  - Tlačítka SW1 (RESET Pico) a SW2 (BTN) jsou pravoúhlá **Omron B3F-3150**, hmatník přesahuje hranu asi o 0,5 mm.
  - LED D3 a D4 jsou pravoúhlé 3 mm (footprint `LED_D3.0mm_Horizontal_O3.81mm_Z2.0mm`, vývody ohnuté 3,81 mm
    od těla, osa 2 mm nad DPS).
  - microSD je otvorem k hraně.
- **Montážní díry H1–H4 zrušeny** (nejsou potřeba).
- **Pico** je posunuté o 3 mm níž (řady pinů y = 65,22 a 83), výřez pro anténu se posunul s ním.
- **Měřicí lišty pro logický analyzátor** (piny 2,54 mm, na potisku jsou popisky ke každému pinu):

  | Lišta | Piny | Obsah |
  |---|---|---|
  | J3 | 1×20 | souběžně s Pico piny 1–20 (GP0–GP15 + GND), 5,08 mm od řady patice, takže se vejdou konektory Dupont |
  | J4 | 1×20 | souběžně s Pico piny 40–21 (VBUS, VSYS, 3V3, 3V3_EN, GP16–22, GP26–28, RUN, GND). ADC_VREF nezapojen |
  | J5 | 1×12 | strana sběrnice: GND, /MR, /MW, /IOR, /IOW, /M1, RDY, /INTA, /INT0, /RES, /HOLD, /HLDA |
  | J6 | 1×10 | GND, D0–D7, GND |
  | J7 | 1×10 | GND, A0–A7, GND |
  | J8 | 1×10 | GND, A8–A15, GND |
  | TP1–TP4 | očka | +5V, +3V3, GND, GND |

  Ladění firmwaru: J5 slouží ke kontrole časování strobů a RDY proti sběrnici. J3 a J4 ukazují, co dělá
  Pico (multiplex PB, /OE, CLK, WAIT). J6 a J7 slouží k ověření dat a adres na sběrnici.
- Schéma je kvůli lištám na formátu **A2**.

## Poznámky k PIO (pro firmware)

- Všechny sběrnicové SM musí být v **jednom PIO bloku** (např. pio0, 4 SM). Funkce pinu se volí pro celý blok.
- `in pins, 18` s IN_BASE = 0 sejme jedním čtením PB0–7, GP8–11 (stav bran), stroby GP12–15, /M1 a /INTA.
  Na RP2350 jde maskovat počet vstupních pinů (IN_COUNT) pro `mov x, pins`.
- Čekání na začátek cyklu: smyčka `mov x, pins` (IN_BASE = 12, 4 piny) + `jmp x!=y` (y = 0b1111),
  nebo `wait 0 gpio 12..15` v samostatných SM.
- Multiplex bufferů: side-set 4 bity na GP8–11 (~OE_AL, ~OE_AH, ~OE_D, DIR_D) → zbývá 1 bit pro zpoždění.
- Data na sběrnici: `out pins, 8` + `out pindirs, 8` (OUT_BASE = 0), U3 se otáčí side-setem ve stejné instrukci.
- WAIT (GP18): `set pins` se SET_BASE = 18. Není v side-setu, side-set s 5 piny by sebral všechny bity zpoždění.
- Bus master: `out pins, 16` nastaví PB, brány i stroby GP12–15 najednou (GP12–15 přepnout na výstup).
  Hodiny latchí GP19–21 a ~OE_ST GP22 jsou souvislé, takže jdou ovládat side-setem jiného SM.
- /RES je jen ve stavovém registru U6, reset SAPI se proto zjišťuje dotazováním mezi cykly (není na GPIO).
- **RP2350-E9:** na PB (GP0–7) nezapínat vnitřní pull-down, PB je ve stavu Z, když není povolen žádný buffer.
- Pro rychlost použít INPUT_SYNC_BYPASS na vstupech sběrnice (jinak přidává 2 takty zpoždění).
- SD karta: hardwarové SPI1 (GP26 SCK, GP27 TX, GP28 RX), CS trvale aktivní.

## Úpravy rozmístění (USB, název karty, BOM)

- **Prostor před USB konektorem Pico je volný** (x ~110–148, y ~66–82). Kabel jde z Pico směrem dovnitř
  karty ve výšce ~12–15 mm. C2, R1 a R2 jsou přesunuté pod Pico, lišty sběrnice J5–J8 k horní hraně.
- **Název karty „DPI-1“** je na potisku svisle podél sběrnicové hrany nad konektorem FRB, jako na původních
  deskách (AND-1Z, AND-1Z/89).
- Popis desky (SAPI-1 DPI-1, rev, 8bity.cz) je vpravo dole.
- Elektrolyty C1 a C2 mají footprint s roztečí 2,0 mm (běžné 5mm elektrolyty).
- Symboly ve schématu mají pole **Manufacturer, MPN, Mouser**. BOM pro Mouser: `production/DPI-1_BOM_Mouser.csv`
  (`python tools/gen_bom.py`), včetně patic, dutinkových lišt a propojek.
