# DPI-1S – návrh

DPI-1S je SMD varianta karty DPI-1 pro ty, kdo neumí pájet: celou desku osadí JLCPCB, uživatel dopájí jen konektor
FRB TY 517 62 11. Zapojení je stejné jako u DPI-1 rev 1.2, proto má DPI-1S také číslo revize 1.2. Firmware je
stejný (`.uf2` pro DPI-1, karta se hlásí jako DPI-1).

Zadání a rozhodnutí Martina (2026-11-05):

- Pico 2 W jako SMD modul, USB-C na přední hraně, tlačítko BOOTSEL.
- Logika **stejných a ověřených typů jako DPI-1, jen v jiném pouzdře**, žádné experimenty (TSSOP, kde ho týž typ
  má, jinak SOIC). U9: CD74HCT273 v TSSOP neexistuje a v SOIC ho JLCPCB nemá, proto **SN74HCT273PWR** (Martin).
- LED a tlačítka SMD, osadí JLCPCB.
- Měřicí lišty, měřicí očka a propojky CFG vypustit.
- Projekt v podsložce `smd/` repa SAPI_DPI-1, routování Freeroutingem.
- D1 **SS14** (Basic díl), ochrana USB **USBLC6-2SC6**.

Výběr dílů se skladem v JLCPCB je v [dily.md](dily.md).

## Rozdíly proti DPI-1 rev 1.2

Ověřeno porovnáním netlistů (`python smd/tools/net_compare.py`): všechny sítě sběrnice, GPIO, latche, stavového
registru, napájení a SD karty jsou stejné. Rozdíly:

| Co | DPI-1 rev 1.2 | DPI-1S |
|---|---|---|
| Pico 2 W | v dutinkových lištách (Pico 2 WH) | připájený modul (castellated), plošky na spodní straně TP1–TP6 a D1–D3 |
| USB | micro-USB na Pico uvnitř karty | **USB-C J3** na přední hraně (HRO TYPE-C-31-M-12), D+/D− na TP3/TP2 modulu souběžně s jeho micro-USB, VBUS na pin 40, CC1/CC2 přes 5k1 (R8, R9) na GND |
| ESD | – | **U13 USBLC6-2SC6** na D+, D− a VBUS |
| BOOTSEL | tlačítko na Pico | **SW3** na plošce TP6 modulu (na přední hraně) |
| Logika | DIL v paticích | TSSOP-20 (U1–U9), SOIC-14 (U10, U11), SOT-23 (U12) |
| U9 | CD74HCT273E | SN74HCT273PWR |
| D1 | 1N5817 | SS14 |
| C1, C2 | elektrolyty 47u/25V, 10u/50V | keramické 22u/25V (1206), 10u/25V (0805) |
| Pull-upy | RN1 8 × 10k, RN2 4 × 4k7, RN3 4 × 10k (SIP se společným vývodem) | pole 4 × 0603: RN1 a RN4 (10k), RN2 (4k7, čtvrtý odpor volný), RN3 (10k) |
| CFG1, CFG2 | propojky JP1, JP2 | bez propojek, trvale H (pull-up) |
| Měření | lišty J3–J8, očka TP1–TP4 | nic |
| LED | Kingbright WP710A10 (THT) | boční SMD Lite-On LTST-S270KGKT / KSKT, stejné předřadné odpory |
| Tlačítka | Omron B3F-3150 (THT úhlová) | boční SMD Alps SKRTLAE010 |
| Deska | 4 vrstvy (rev 1.2) | 4 vrstvy: In1 GND, In2 celá +3V3, +5V/VSYS/VBUS vedené cestami |

## Deska

- Obrys, výřez pod anténou a poloha konektoru FRB jsou stejné jako u DPI-1. Pico je na stejném místě (anténa nad
  výřezem u přední hrany), footprint `DPI-1S:RaspberryPi_Pico_2_W_SMD` je KiCad `Module:RaspberryPi_Pico_W_SMD`
  (podle doporučeného footprintu v datasheetu Pico 2 W, obr. 5) bez „RF keep-out“ za koncem modulu, který leží
  mimo kartu. Keep-out pod anténou na všech vrstvách zůstává.
- Obvody jsou na místech patic DPI-1 (stejné natočení), jen **U4 je otočený o 180°**: má stranu A (od Pico) a
  stranu B (sběrnice) obráceně než ostatní 74LVC245, u TSSOP to bránilo naroutování /P_IOR. Všechny SMD díly jsou
  nahoře (JLCPCB osazuje jednu stranu).
- Pull-upy RN1 a RN4 jsou pod kanálem pod řadou vývodů 11–20 Pico (v kanálu blokovaly cesty), RN3 u slotu SD.
- Přední hrana shora: výřez antény, slot microSD (jako rev 1.2), RESET (SW1, y = 116 jako DPI-1), BOOTSEL (SW3,
  y = 122), BTN (SW2, y = 128 jako DPI-1), LED zelená (D3) a žlutá (D4) na místě LED DPI-1, USB-C (J3, y = 160).
- Boční tlačítka Alps SKRT mají montážní plošky až u čela pouzdra, proto jsou 0,25 mm od hrany desky (vlastní pravidlo
  v `DPI-1S.kicad_dru`) a hmatník končí zhruba v rovině hrany (u DPI-1 přečnívá asi 0,5 mm).
- Pravidla (`smd/tools/rules.py`): cesty 0,2 mm, mezery 0,15 mm, prokovy 0,6/0,3 mm, +5V a VSYS 0,8 mm, VBUS 0,5 mm
  (plošky USB-C jsou široké 0,6 mm). Prokovy jsou zakryté maskou (pod modulem Pico jich je 29).

### Routování

Freerouting 2.4.1 neumí dobře připojovat plošky k vnitřním rovinám: síť +3V3 vedl cestami mezi ploškami a do roviny
dal jediný prokov. Proto (`smd/tools/build_pcb.sh`):

1. `gen_pcb.py`: obrys, rozmístění, sítě, roviny In1 GND a In2 +3V3.
2. `stitch.py fanout`: každá SMD ploška GND a +3V3 dostane krátkou cestu a prokov do své roviny (113 prokovů, zamčené).
3. `route.py export` a `dsn_planes.py`: v DSN pro Freerouting chybí sítě GND a +3V3 (jejich plošky jsou překážky),
   prokovy z bodu 2 jsou keep-outy. Freerouting routuje jen signály, +5V, VSYS a VBUS.
4. Freerouting (deterministický): **všech 182 spojů naroutovaných**.
5. `route.py import` (zamčené prokovy zůstanou), plochy GND na F.Cu a B.Cu, `stitch.py stitch`: prošívací prokovy GND
   v mřížce 7,5 mm (229), `silk.py`: označení dílů.

Výsledek 2026-11-05: **DRC 0 chyb, 0 nespojených**, parita se schématem bez chyb. Zbývají 2 varování: potisk
footprintu USB-C (KiCad) zasahuje za hranu desky. 539 prokovů (307 GND, 33 +3V3), 1644 úseků cest (10 m).

## Skripty

Popis v [../tools/README.md](../tools/README.md).

## Otevřené body

- Před objednávkou ověřit na skutečném Pico 2 W, že ploška TP2 je D− a TP3 D+ (prozvonit na micro-USB: pin 2 D−,
  pin 3 D+). Polohy plošek jsou z KiCadu a z datasheetu, ale čísla TP v obrázku footprintu nejsou.
- Pico 2W má JLCPCB jen 13 ks (viz [dily.md](dily.md)).
- Boční tlačítka: Alps SKRTLAE010 končí zhruba v rovině hrany. Jiná možnost je Korean Hroparts K2-1114SA-A4SW-06
  (C136662, 1 240 ks), hmatník přečnívá asi 0,9 mm, footprint by se kreslil podle výkresu výrobce. Rozhodne Martin.
- Výrobní data pro JLCPCB jsou v [../production/](../production/README.md) (2026-11-05). Natočení dílů zkontrolovat
  v náhledu osazení JLCPCB.
