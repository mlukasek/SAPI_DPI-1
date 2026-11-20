# DPI-1S – oživení

Desky rev 1.2 z JLCPCB (objednané 2026-11-05) přišly 2026-11-18: 5 kusů osazených výrobcem, konektor FRB
TY 517 62 11 zatím nezapájený. Na stole (bez SAPI) se zkouší, co jde, než se zapájí drahý FRB.

## USB na stole (5 kusů)

**2 z 5 se po připojení USB-C ohlásí, 3 ne** (ani „neznámé zařízení“). Prázdné Pico 2 W se má samo ohlásit jako disk
`RP2350` i bez tlačítka BOOT. Podle zkušenosti s deskou č. 1 (studený spoj na SW3, níže) je podezřelé pájení:
plošky TP2/TP3 pod modulem (USB D−/D+) nebo konektor USB-C J3.

Postup pro vadné kusy (zatím neprověřené):
1. Svítí žlutá LED D4 (PWR, z +3,3 V Pico)? Nesvítí: Pico nemá napájení (VBUS: J3, U13, pin 40 modulu).
2. Jde Pico přes micro-USB **přímo na modulu**? Jde: modul je v pořádku, vadná je cesta USB-C (TP2/TP3, J3, U13).
3. Lupa: J3 (zadní řada vývodů), U13 (USBLC6, tečka pinu 1 u značky), okraje modulu.

## Deska č. 1 (Pico `CF38E8E7DE03ECEA`)

Pico 2 W s RP2350 **A2**, při dodání prázdná flash. Nahraný firmware pro DPI-1 z `main` SAPI_DPI-firmware
(`193d2d7`, 0.5.3 a další úpravy, s opravou hlídání dlouhého /RES, který na stole drží R7):
`picotool load -x build-dpi1/dpi.elf -f`. USB: **COM25 konzole**, COM24 linka DSM-1. Karta SD „DPI1S1“ (14 GB,
FAT32) se vzorovým obsahem 0.5.3, bez `/DPI/SECRET.INI` (Wi-Fi zatím nenastavená).

| Zkouška (2026-11-18 večer) | Výsledek |
|---|---|
| USB-C | konzole i USB disk (karta SD do PC) přes USB-C |
| Kontrola desky (`dpi`) | **OK**, podpis `400F00` stejný jako DPI-1 (pull-upy RN1, pull-downy RN2) |
| Napájení jen z USB | VSYS 4,61 V, LED D4 svítí |
| Stavový registr U6 (`bus pins`, řádek „U6 drives PB“) | budí PB: `E0` = ~BTN, CFG1, CFG2 v 1, /RES v 0 (pull-down R7), /HLDA, /AEN, MAP1, MAP2 bez SAPI plavou (čtou 0) |
| BTN (SW2) | 40 s sledování: 17 stisků (U6 `E0` ↔ `C0`) i podržení 5 s |
| RESET (SW1) | restart Pico, USB se odpojí a připojí |
| BOOT (SW3) | nejdřív nefungoval (tlačítko na modulu ano): **studený spoj zemního vývodu SW3**, při prozvánění se přitlačením občas spojil. Martin propájel, pak BOOTSEL v pořádku. |
| Karta SD | `sd stress 20`: 25 MB, 0 chyb, 24 MHz; `sd pc`: disk F: „DPI1S1“ přes USB-C, 7 547 sektorů bez chyby; vzorová konfigurace načtená (PMD32-SD A: `DEMO.2MB`, B: `SLUZEB_A.8SD`, IDE-1, DSM-1V, Repository) |
| +5 V ze zdroje do děr FRB (piny 15–18 +5 V, 19/20 GND), bez USB | **60 mA**, Pico běží z +5 V přes D1, zelená D3 pomalu bliká (`led=status`: bez Wi-Fi) → latch U9, CLK_CTL, uvolnění nulování MCP100, R4 a D3 fungují |
| +5 V a USB | VSYS 4,66 V; `bus led on`, za 2 s `off`, pak `auto`: latch U9 potvrdil `80` (LED = 1); vizuálně Martin zatím nepotvrdil |

Ověřené na skutečném Pico 2 W:
- **TP2 = D−, TP3 = D+** (Martin prozvonil, USB-C na desce č. 1 funguje).
- **TP6 = BOOTSEL:** ve schématu Pico 2 W ([pico-2-w-schematic.pdf](https://datasheets.raspberrypi.com/picow/pico-2-w-schematic.pdf))
  spojuje tlačítko BOOTSEL uzel TP6 se zemí, z TP6 vede R11 1 kΩ na QSPI_SS. SW3 je s tlačítkem modulu na stejných
  uzlech (prozvoněno). Pořadí TP4–TP6 ve footprintu tedy sedí.

Poznámky:
- Mimo SAPI ukazuje řádek „status U6 FF“ v `bus pins` starou hodnotu: `dpi1_status()` při běžícím rámci portů
  nedostane vzorek a vrátí poslední (výchozí FF). Skutečný stav je na řádku „U6 drives PB“. Kandidát na opravu ve
  firmwaru.
- Výměnná jednotka s nulovou velikostí, která se ve Windows objeví po připojení, je USB disk firmwaru DPI (karta SD
  se do PC půjčuje příkazem `sd pc`), ne disk BOOTSEL `RP2350`.
- Pico 2 WH **není** stejná deska jako Pico 2 W: WH má na místě ladicího rozhraní SWD konektor JST, Pico 2 W tři
  prokovené díry.
- Konzole ze skriptu: `python tools/hwtest/dpi_con.py COM25 "status" "dpi"` ve firmwaru, sledování tlačítka
  `tools/hwtest/btn_watch.py COM25 40` (obojí v SAPI_DPI-firmware).

## Deska č. 1 v SAPI (2026-11-19/20 v noci)

FRB zapájený, v rámu JPR-1V, RAM-1V, CGA-1V, AND-1V, ZRMD-1, MPH-1V; USB COM25 (konzole) a COM24 (DSM-1V A).
Postup a skript pro každou novou kartu: [docs/oziveni.md](../../docs/oziveni.md) (`tools/hwtest/board_test.py`
ve firmwaru).

| Zkouška | Výsledek |
|---|---|
| Zapnutí SAPI | brána: Z80 ve WAIT, `bench check` bus masterem, ECMON menu, CP/M ze ZRMD-1 |
| `board_test.py` (všechny automatické etapy) | **vše PASS**: U6 (/RES, /HLDA, /AEN, ~BTN), latch U9, /RTL → /RES, /HOLD → /HLDA (1,8–4,6 µs), bus master 512 B a putující adresy bez zrcadlení, `OUT 63h` bus masterem, sniffer A0–A15 a D0–D7 v M1, MR, MW, IN, OUT bit po bitu (`HWBUS.COM`), NMI, IN 8255 2 × 4096 bez rozdílu (RDY), OUT BFh 00h–FFh, /INT0 a /INTA (IM 1, IM 2 s vektorem 40h), okno C000h 16 KB, `sd stress 10` při běžícím SAPI (12 MB, 0 chyb), `wifi scan` (36 odpovědí, nejlépe −54 dBm) |
| LED D3 | `bus led on` svítí, `off` zhasne (Martin) |
| BTN (SW2) | 4 stisky v U6 (`E3` ↔ `C3`); dlouhý stisk půjčil kartu SD do PC (`sd sapi` zpět, 0 chyb) |
| Napájení jen ze SAPI | USB 22 s vytažené: Pico běželo dál, VSYS nejníž 4,67 V (+5 V přes D1) |
| Zátěž emulace | Martin: `PIP B:=D:*.*[V]` (PMD32-SD → IDE-1) a programy z B: běží |
| Wi-Fi | Martin doplnil `/DPI/SECRET.INI`: připojení, NTP, web `dpi.local` (192.168.1.226) v pořádku, signál −60 dBm |

Poznámky:
- Jedna chyba čtení SD (FatFs 1) při prvním `DIR B:` po resetu; DPI kartu obnovila za 38 ms, ale IDE-1 čtení
  nezopakovala a BIOS visel (firmware `docs/plan.md` bod 15). Dál bez chyby.
- Kód 47 ve Windows (USB DPI „připravené k odebrání“) po omylem vysunutém USB disku DPI odpojí i oba COM porty;
  pomůže přepojit USB.

## Další kroky

1. Výstupy MAP1/MAP2 (U11) s kartou RAM-1V venku a její emulací (docs/oziveni.md, „Co skript neověří“).
2. Vadné kusy 2–5: postup výše, pak `board_test.py`.
