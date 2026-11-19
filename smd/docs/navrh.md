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
| USB | micro-USB na Pico uvnitř karty | **USB-C J3** na přední hraně (HRO TYPE-C-31-M-12), D+/D− na TP3/TP2 modulu souběžně s jeho micro-USB (TP2 = D− ověřil Martin 2026-11-05 na Pico 2 W), VBUS na pin 40, CC1/CC2 přes 5k1 (R8, R9) na GND |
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
| Tlačítka | Omron B3F-3150 (THT úhlová) | boční SMD Yuandi TS-1091C-A9B3-D2 (4,5 × 4,5 mm, hmatník 3,7 mm přes hranu desky) |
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
- Přední hrana shora: výřez antény, slot microSD (jako rev 1.2), RESET (SW1, y = 118), BOOTSEL (SW3, y = 128), BTN
  (SW2, y = 138), LED zelená (D3, y = 155,9) a žlutá (D4, y = 161,9), USB-C (J3, y = 171,4 na úrovni U3, U6, U9).
  Rozestup tlačítek 10 mm a poloha LED a USB-C podle Martina (2026-11-05).
- Boční tlačítka Yuandi TS-1091C mají vpředu kovový jazýček do pokovené drážky 1,1 × 0,5 mm. Drážka je 0,5 mm od hrany,
  čelo těla tedy 0,9 mm za hranou a hmatník (H = 7,5 mm) přečnívá přes hranu desky 3,7 mm: počítá se s čelním panelem
  3 mm. Footprint `DPI-1S:SW_Yuandi_TS-1091C_Horizontal_H7.5` podle výkresu Yuandi (`smd/tools/gen_lib.py`).
- Pravidla (`smd/tools/rules.py`): cesty 0,2 mm, mezery 0,15 mm, prokovy 0,6/0,3 mm, +5V a VSYS 0,8 mm, VBUS 0,5 mm
  (plošky USB-C jsou široké 0,6 mm). Prokovy jsou zakryté maskou (pod modulem Pico jich je 22).

### Routování

Freerouting 2.4.1 neumí dobře připojovat plošky k vnitřním rovinám: síť +3V3 vedl cestami mezi ploškami a do roviny
dal jediný prokov. Proto (`smd/tools/build_pcb.sh`):

1. `gen_pcb.py`: obrys, rozmístění, sítě, roviny In1 GND a In2 +3V3.
2. `stitch.py fanout`: každá SMD ploška GND a +3V3 dostane krátkou cestu a prokov do své roviny (113 prokovů, zamčené).
3. `route.py export` a `dsn_planes.py`: v DSN pro Freerouting chybí sítě GND a +3V3 (jejich plošky jsou překážky),
   prokovy z bodu 2 jsou keep-outy. Freerouting routuje jen signály, +5V, VSYS a VBUS.
4. Freerouting (deterministický): signály, +5V, VSYS a VBUS (zbylé jednotlivé spoje řeší posun dílu nebo `patch_vbus.py`).
5. `route.py import` (zamčené prokovy zůstanou), plochy GND na F.Cu a B.Cu, `stitch.py stitch`: prošívací prokovy GND
   v mřížce 7,5 mm, `patch_vbus.py`, `silk.py`: označení dílů.

Výsledek 2026-11-05 (tlačítka Yuandi, LED a USB-C dole): **DRC 0 chyb, 0 nespojených**, parita se schématem bez
chyb. Zbývají 2 varování: potisk footprintu USB-C (KiCad) zasahuje za hranu desky. 574 prokovů (326 GND, 33 +3V3),
1660 úseků cest (10 m). Freerouting nechal nespojenou druhou plošku VBUS konektoru USB-C (B4/A9), spojuje ji
`patch_vbus.py` (cesta 0,3 mm a prokov na B.Cu).

## Skripty

Popis v [../tools/README.md](../tools/README.md).

## Otevřené body

- Oživení a stav vyrobených kusů: [oziveni.md](oziveni.md). Plošky TP2 (D−), TP3 (D+) a TP6 (BOOTSEL) ověřené na
  skutečném Pico 2 W (2026-11-18).
- Pico 2W má JLCPCB jen 13 ks (viz [dily.md](dily.md)).
- Výrobní data pro JLCPCB jsou v [../production/](../production/README.md) (2026-11-05), natočení dílů opravené
  podle náhledu osazení JLCPCB.
