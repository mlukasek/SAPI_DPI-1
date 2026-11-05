# DPI-1S – výběr dílů pro osazení v JLCPCB

Sklad a ceny z knihovny dílů JLCPCB ke **2026-11-05** (vyhledávání na jlcpcb.com/parts). Basic díly osazuje JLCPCB
bez příplatku, za každý jiný Extended díl se platí jednorázový poplatek za zavedení do automatu (na objednávku).

Zásada: **logika stejných typů jako DPI-1, jen v jiném pouzdře** (TSSOP, kde ho týž typ má, jinak SOIC).
Pasivní díly z Basic knihovny.

## Integrované obvody

| Ozn. | DPI-1 (THT) | DPI-1S | Pouzdro | LCSC | Knihovna | Sklad | Poznámka |
|---|---|---|---|---|---|---|---|
| U1–U6 | SN74LVC245AN | **SN74LVC245APWR** (TI) | TSSOP-20 | C7848 | Extended | 29 995 | stejný typ |
| U7, U8 | SN74HCT574N | **SN74HCT574PWR** (TI) | TSSOP-20 | C2652839 | Extended | 3 715 | stejný typ; SOIC SN74HCT574DWR C6788 (1 305 ks) |
| U9 | CD74HCT273E | **SN74HCT273PWR** (TI) | TSSOP-20 | C484754 | Extended | 2 045 | 74HCT273 řady SN, viz níže |
| U10, U11 | SN74LS05N | **SN74LS05DR** (TI) | SOIC-14 | C6798 | Extended | 60 | stejný typ; SSOP SN74LS05DBR C2865958 (0 ks) |
| U12 | MCP100-450DI/TO | **MCP100T-450I/TT** (Microchip) | SOT-23-3 | C134467 | Extended | 347 | stejný čip, vývody RST, VDD, VSS jako TO-92 „D“ |

**U9, 74HCT273:** CD74HCT273 v TSSOP neexistuje, CD74HCT273M96 (TI, SOIC-20, C2860709) má JLCPCB jen **2 ks**,
CD74HCT273M 0 ks. Martin vybral 2026-11-05 **SN74HCT273PWR** (stejně jako u '574 je SN74HCT574 místo CD74HCT574).
Zvažované možnosti:

| Díl | Pouzdro | LCSC | Sklad | Poznámka |
|---|---|---|---|---|
| CD74HCT273M96 (TI) | SOIC-20 | C2860709 | 2 | týž typ jako DPI-1, jen přes Global Sourcing |
| **SN74HCT273PWR** (TI) | TSSOP-20 | C484754 | 2 045 | 74HCT273 řady SN od TI, stejná funkce a vývody |
| SN74HCT273DWR (TI) | SOIC-20 | C2652822 | 332 | totéž v SOIC |
| 74HCT273PW,118 (Nexperia) | TSSOP-20 | C513294 | 1 381 | jiný výrobce |

Pozor na **SN74LS05DR(LX)** od lingxingic (C22374094): podle parametrů (2–6 V, 16 ns) to není LS, nepoužít.

## Modul a konektory

| Ozn. | DPI-1 (THT) | DPI-1S | LCSC | Knihovna | Sklad | Poznámka |
|---|---|---|---|---|---|---|
| A1 | Pico 2 WH v dutinkových lištách | **Raspberry Pi Pico 2W** jako SMD modul | C42394205 | Extended | **13** | jediná nabídka Pico 2 W; JLCPCB vyžaduje rentgen |
| J1 | FRB TY 517 62 11 | totéž (THT) | – | – | – | **dopájí uživatel**, v BOM „sehnat jinde“ |
| J2 | Hirose DM3AT-SF-PEJM5 | totéž | C114218 | Extended | 17 591 | stejný slot jako DPI-1 rev 1.2 |
| J3 (nový) | – | USB-C **HRO TYPE-C-31-M-12** (16 pin, USB 2.0) | C165948 | Extended | 156 623 | footprint v KiCadu; na přední hraně |
| U13 (nový) | – | ESD **USBLC6-2SC6** (ST) | C7519 | Extended | 44 341 | ochrana D+/D− a VBUS (Martin: ano) |

Pico 2W má na spodní straně plošky TP2 (USB D−), TP3 (USB D+) a TP6 (BOOTSEL); KiCad footprint
`Module:RaspberryPi_Pico_W_SMD` je má. USB-C je souběžně s micro-USB modulu, VBUS z USB-C na VBUS modulu (pin 40).

## Indikace a ovládání (přední hrana)

| Ozn. | DPI-1 (THT) | DPI-1S | LCSC | Knihovna | Sklad | Poznámka |
|---|---|---|---|---|---|---|
| D3 | LED zelená Kingbright WP710A10GD | **Lite-On LTST-S270KGKT** (boční) | C125113 | Extended | 47 343 | svítí do strany, 1,6 × 1,2 mm |
| D4 | LED žlutá Kingbright WP710A10YD | **Lite-On LTST-S270KSKT** (boční) | C133119 | Extended | 9 824 | footprint podle datasheetu do knihovny projektu |
| SW1, SW2 | Omron B3F-3150 (úhlové) | **Yuandi TS-1091C-A9B3-D2** (boční SMD 4,5 × 4,5 mm, H = 7,5 mm) | C2874589 | Extended | 454 | RESET Pico, BTN; footprint podle výkresu výrobce |
| SW3 (nový) | – | totéž | C2874589 | | | BOOTSEL (ploška TP6 modulu) |
| SW1–SW3 (náhrada) | | Ensheng ES414X-10XX-75X-26-B (H = 7,5 mm, stejný footprint) | C55271178 | Extended | 2 000 | |

**Tlačítka (2026-11-05):** původně Alps SKRTLAE010 (C110293), hmatník ale končil v rovině hrany a delší provedení
Alps nedělá. Martin zvažuje čelní panel 3 mm, proto boční tlačítko 4,5 × 4,5 mm s dlouhým hmatníkem: H je délka od
zadní stěny těla po špičku hmatníku. Čelo těla je kvůli drážce pro kovový jazýček asi 0,9 mm za hranou desky, hmatník
s H = 7,5 mm přečnívá přes hranu desky asi 3,7 mm. Mouser tato tlačítka nemá, kusově je prodává LCSC (lcsc.com).
Stejný footprint a délky 3,8–8 mm mají řady Yuandi TS-1091C (A1–A10), G-Switch GT-TC072 (H038–H070) a Ensheng ES414X.

## Diody a pasivní součástky

| Ozn. | DPI-1 (THT) | DPI-1S | Pouzdro | LCSC | Knihovna | Sklad |
|---|---|---|---|---|---|---|
| D1 | 1N5817G | **SS14** (MDD), 40 V / 1 A Schottky (Martin: ano) | SMA | C2480 | Basic | 1,7 mil. |
| D1 (jiná možnost) | | 1N5817W (TWGMC), 20 V / 1 A | SOD-123 | C727113 | Extended | 86 783 |
| C1 | 47u/25V elektrolyt | 22u/25V X5R | 1206 | C12891 | Basic | 1,6 mil. |
| C2 | 10u/50V elektrolyt | 10u/25V X5R | 0805 | C15850 | Basic | 7,6 mil. |
| C3–C13, C15 | 100n | 100n/50V X7R | 0603 | C14663 | Basic | 37 mil. |
| C16 | 220p (DNP) | 220p/50V (DNP) | 0603 | C1603 | Basic | 0,8 mil. |
| R1, R4 | 1k | 1k 1 % | 0603 | C21190 | Basic | 28 mil. |
| R2 | 4k7 | 4k7 1 % | 0603 | C23162 | Basic | 14 mil. |
| R5 | 680 | 680 1 % | 0603 | C23228 | Basic | 1,8 mil. |
| R6 | 330 | 330 1 % | 0603 | C23138 | Basic | 3 mil. |
| R7 | 10k | 10k 1 % | 0603 | C25804 | Basic | 44 mil. |
| RN1 (8 × 10k, společný +3V3) | Bourns 4609X | 2 × pole 4 × 10k | 0603×4 | C29718 | Basic | 1,2 mil. |
| RN2 (3 × 4k7 na GND) | Bourns 4605X | pole 4 × 4k7 | 0603×4 | C1980 | Basic | 1,8 mil. |
| RN3 (4 × 10k, SD) | Bourns 4605X | pole 4 × 10k | 0603×4 | C29718 | Basic | 1,2 mil. |
| R8, R9 (nové) | – | 5k1 1 % (CC1, CC2 USB-C) | 0603 | C23186 | Basic | 20 mil. |

Pole odporů 4D03 jsou čtyři samostatné odpory (ne se společným vývodem), společný konec se propojí na desce.

## Dostupnost

- **Pico 2W má JLCPCB jen 13 ks** (C42394205, jediná nabídka). Před objednávkou koupit moduly do soukromé
  knihovny dílů JLCPCB (předobjednávka), nebo přes Global Sourcing, případně poslat vlastní moduly (consignment).
- SN74LS05DR jen 60 ks (2 na desku), na menší sérii stačí.
- Ostatní díly jsou skladem v tisících.

## Vypuštěno proti DPI-1

Měřicí lišty J3–J8, měřicí očka TP1–TP4, propojky CFG1/CFG2 (JP1, JP2; vstupy CFG v U6 zůstávají na pull-upech),
patice DIL a dutinkové lišty Pico.
