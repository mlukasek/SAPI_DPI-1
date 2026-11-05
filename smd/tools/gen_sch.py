"""Schematic of DPI-1S (smd/DPI-1S.kicad_sch): DPI-1 rev 1.2 with SMD parts, assembled by JLCPCB.

The circuit is the one of tools/gen_sch.py (DPI-1 rev 1.2) and uses its helpers (symbols, stubs, labels).
Differences, all intended (smd/docs/navrh.md):
- SMD footprints, fields Manufacturer, MPN and LCSC (parts: smd/docs/dily.md),
- pull-up / pull-down networks as arrays 4 x 0603: RN1 + RN4 instead of the 8x network RN1,
- no measurement headers J3-J8, test loops TP1-TP4 and CFG jumpers JP1/JP2 (CFG1/CFG2 stay pulled up),
- Pico 2 W soldered as a module: USB-C J3 on its bottom pads TP2/TP3 with ESD protection U13 and CC resistors
  R8/R9, BOOTSEL button SW3 on TP6.
Run:  python smd/tools/gen_sch.py
"""
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
SMD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(SMD), 'tools'))
import gen_sch as g  # noqa: E402
from sexpr import Sym as S, parse, dump, findall  # noqa: E402

g.PROJECT = 'DPI-1S'
g.NS = uuid.UUID('5a91d1a0-0000-4000-8000-445049315300')
g.ROOT_UUID = g.uid('root')
g.PARTS = {}            # fields come from LCSC below
g.DNP = {'C16'}

_lib_orig = g._lib


def _lib(name):
    if name == 'DPI-1S' and name not in g._libcache:
        path = os.path.join(SMD, 'lib', 'DPI-1S.kicad_sym')
        g._libcache[name] = {s[1]: s for s in findall(parse(open(path, encoding='utf8').read()), 'symbol')}
    return _lib_orig(name)


g._lib = _lib

# ref -> (Manufacturer, MPN, LCSC)   JLCPCB parts library, checked 2026-11-05 (smd/docs/dily.md)
LCSC = {}


def part(refs, mfr, mpn, lcsc):
    for r in refs.split():
        LCSC[r] = (mfr, mpn, lcsc)


part('U1 U2 U3 U4 U5 U6', 'Texas Instruments', 'SN74LVC245APWR', 'C7848')
part('U7 U8', 'Texas Instruments', 'SN74HCT574PWR', 'C2652839')
part('U9', 'Texas Instruments', 'SN74HCT273PWR', 'C484754')
part('U10 U11', 'Texas Instruments', 'SN74LS05DR', 'C6798')
part('U12', 'Microchip', 'MCP100T-450I/TT', 'C134467')
part('U13', 'STMicroelectronics', 'USBLC6-2SC6', 'C7519')
part('A1', 'Raspberry Pi', 'SC1633 (Pico 2 W)', 'C42394205')
part('J1', 'Tesla', 'TY 517 62 11', '')
part('J2', 'Hirose', 'DM3AT-SF-PEJM5', 'C114218')
part('J3', 'Korean Hroparts Elec', 'TYPE-C-31-M-12', 'C165948')
part('D1', 'MDD', 'SS14', 'C2480')
part('D3', 'Lite-On', 'LTST-S270KGKT', 'C125113')
part('D4', 'Lite-On', 'LTST-S270KSKT', 'C133119')
part('SW1 SW2 SW3', 'Alps Alpine', 'SKRTLAE010', 'C110293')
part('C1', 'Samsung', 'CL31A226KAHNNNE', 'C12891')
part('C2', 'Samsung', 'CL21A106KAYNNNE', 'C15850')
part('C3 C4 C5 C6 C7 C8 C9 C10 C11 C12 C13 C15', 'Yageo', 'CC0603KRX7R9BB104', 'C14663')
part('C16', 'Samsung', 'CL10B221KB8NNNC', 'C1603')
part('R1 R4', 'UNI-ROYAL', '0603WAF1001T5E', 'C21190')
part('R2', 'UNI-ROYAL', '0603WAF4701T5E', 'C23162')
part('R5', 'UNI-ROYAL', '0603WAF6800T5E', 'C23228')
part('R6', 'UNI-ROYAL', '0603WAF3300T5E', 'C23138')
part('R7', 'UNI-ROYAL', '0603WAF1002T5E', 'C25804')
part('R8 R9', 'UNI-ROYAL', '0603WAF5101T5E', 'C23186')
part('RN1 RN3 RN4', 'UNI-ROYAL', '4D03WGJ0103T5E', 'C29718')
part('RN2', 'UNI-ROYAL', '4D03WGJ0472T5E', 'C1980')

FP_TSSOP20 = 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm'
FP_SOIC14 = 'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm'
FP_R = 'Resistor_SMD:R_0603_1608Metric'
FP_C = 'Capacitor_SMD:C_0603_1608Metric'
FP_RN = 'Resistor_SMD:R_Array_Convex_4x0603'
FP_SW = 'Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010'
FP_LED = 'DPI-1S:LED_LiteOn_LTST-S270'
PB = g.PB


def pl(lib_id, ref, value, x, y, nets, **kw):
    props = dict(kw.pop('props', None) or {})
    if ref in LCSC:
        props.update(zip(('Manufacturer', 'MPN', 'LCSC'), LCSC[ref]))
    g.place(lib_id, ref, value, x, y, nets, props=props, **kw)


def lvc245(ref, x, y, dirnet, oenet, a, b, note):
    """74LVC245: a = 8 nets for A0..A7 (bus side), b = 8 nets for B0..B7 (Pico side)."""
    nets = {'1': dirnet, '19': oenet, '10': 'GND', '20': '+3V3'}
    for i in range(8):
        nets[str(2 + i)] = a[i]
        nets[str(18 - i)] = b[i]
    pl('74xx:74HC245', ref, 'SN74LVC245APWR', x, y, nets, fp=FP_TSSOP20,
       ref_at=(x + 2.54, y - 22.86, 'left'), val_at=(x + 2.54, y + 22.86, 'left'))
    g.add_text(note, x, y + 29.21)


def rpack(ref, value, x, y, ends, rot=90):
    """4 x 0603 array (R_Pack04: R1 = pins 1-8, R2 = 2-7, R3 = 3-6, R4 = 4-5).
    ends = 4 pairs (net at pin 1..4, net at pin 8..5), None = not connected."""
    nets = {}
    for i, (a, b) in enumerate(ends):
        nets[str(1 + i)] = a
        nets[str(8 - i)] = b
    pl('Device:R_Pack04', ref, value, x, y, nets, rot=rot, fp=FP_RN)


def build():
    # ---- bus connector (same as DPI-1)
    pl('SAPI:SAPI_Bus_62', 'J1', 'SAPI bus (TY 517 6211)', 50.8, 110.49,
       {str(k): v for k, v in g.BUSNET.items()}, fp='SAPI:FRB_TY5176211_SAPI',
       ref_at=(50.8, 68.58), val_at=(50.8, 152.4))
    g.add_text('Sbernice SAPI-1 ARB-1C (slot periferie, klic C6)', 50.8, 66.04, 1.5)
    g.add_text('J1 THT, dopájí uživatel (JLCPCB neosazuje)', 50.8, 156.21)

    # ---- address / data / control input buffers (3.3 V)
    lvc245('U1', 116.84, 55.88, '+3V3', '~{OE_AL}', ['A%d' % i for i in range(8)], PB, 'A0-A7 -> PB')
    lvc245('U2', 116.84, 119.38, '+3V3', '~{OE_AH}', ['A%d' % i for i in range(8, 16)], PB, 'A8-A15 -> PB')
    lvc245('U3', 116.84, 182.88, 'DIR_D', '~{OE_D}', ['D%d' % i for i in range(8)], PB,
           'D0-D7 <-> PB (DIR_D=H: sbernice->Pico)')
    lvc245('U4', 177.8, 55.88, 'MASTER', 'GND',
           ['~{P_MR}', '~{P_MW}', '~{P_IOR}', '~{P_IOW}', 'GND', 'GND', 'GND', 'GND'],
           ['~{MR}', '~{MW}', '~{IOR}', '~{IOW}', 'GND', 'GND', 'GND', 'GND'],
           'Strobe: A=Pico, B=sbernice, DIR=MASTER')
    lvc245('U5', 177.8, 119.38, '+3V3', 'GND', ['~{M1}', '~{INTA}', 'GND', 'GND', 'GND', 'GND', 'GND', 'GND'],
           ['~{P_M1}', '~{P_INTA}', None, None, None, None, None, None], '/M1, /INTA -> Pico')
    lvc245('U6', 177.8, 182.88, '+3V3', '~{OE_ST}',
           ['~{RES}', '~{HLDA}', '~{AEN}', 'MAP1', 'MAP2', '~{BTN}', 'CFG1', 'CFG2'], PB, 'Stavovy registr')

    # ---- bus master address latches + control latch (5 V)
    for ref, y, clk, base in (('U7', 55.88, 'CLK_AL', 0), ('U8', 119.38, 'CLK_AH', 8)):
        nets = {'1': '~{MASTER}', '11': clk, '10': 'GND', '20': '+5V'}
        for i in range(8):
            nets[str(2 + i)] = PB[i]
            nets[str(19 - i)] = 'A%d' % (base + i)
        pl('74xx:74HCT574', ref, 'SN74HCT574PWR', 238.76, y, nets, fp=FP_TSSOP20,
           ref_at=(241.3, y - 22.86, 'left'), val_at=(241.3, y + 22.86, 'left'))
        g.add_text('PB -> A%d-A%d (bus master)' % (base, base + 7), 238.76, y + 29.21)
    q = ['MASTER', 'HOLD_O', 'RTL_O', 'INT0_O', 'INT1_O', 'MAP1_O', 'MAP2_O', 'LED_O']
    dpin = ['3', '4', '7', '8', '13', '14', '17', '18']
    qpin = ['2', '5', '6', '9', '12', '15', '16', '19']
    nets = {'1': '~{POR}', '11': 'CLK_CTL', '10': 'GND', '20': '+5V'}
    for i in range(8):
        nets[dpin[i]] = PB[i]
        nets[qpin[i]] = q[i]
    pl('74xx:74HCT273', 'U9', 'SN74HCT273PWR', 238.76, 182.88, nets, fp=FP_TSSOP20,
       ref_at=(241.3, 160.02, 'left'), val_at=(241.3, 205.74, 'left'))
    g.add_text('Ridici latch (DPI-1: CD74HCT273)', 238.76, 212.09)

    # ---- open collector drivers 74LS05
    gates = [('U10', 1, 'MASTER', '~{MASTER}'), ('U10', 2, 'HOLD_O', '~{HOLD}'), ('U10', 3, 'RTL_O', '~{RTL_OC}'),
             ('U10', 4, 'INT0_O', '~{INT0}'), ('U10', 5, 'INT1_O', '~{INT1}'), ('U10', 6, 'WAIT', 'RDY'),
             ('U11', 1, 'MAP1_O', 'MAP1'), ('U11', 2, 'MAP2_O', 'MAP2'), ('U11', 3, 'GND', None),
             ('U11', 4, 'GND', None), ('U11', 5, 'GND', None), ('U11', 6, 'GND', None)]
    io = {1: ('1', '2'), 2: ('3', '4'), 3: ('5', '6'), 4: ('9', '8'), 5: ('11', '10'), 6: ('13', '12')}
    for i, (ref, u, a, yv) in enumerate(gates):
        col, row = divmod(i, 6)
        x = 292.1 + col * 40.64
        y = 45.72 + row * 12.7
        ip, op = io[u]
        pl('74xx:74LS05', ref, 'SN74LS05DR', x, y, {ip: a, op: yv}, unit=u, fp=FP_SOIC14,
           ref_at=(x, y - 3.81), val_at=(x, y + 3.81), hide_val=True)
    for ref, x in (('U10', 292.1), ('U11', 332.74)):
        pl('74xx:74LS05', ref, 'SN74LS05DR', x, 133.35, {'14': '+5V', '7': 'GND'}, unit=7, fp=FP_SOIC14,
           ref_at=(x + 2.54, 127, 'left'), val_at=(x + 2.54, 139.7, 'left'))
    g.add_text('OC budice sbernice (74LS05)', 312.42, 36.83, 1.5)

    # ---- Raspberry Pi Pico 2 W, SMD module
    pico = {'1': 'PB0', '2': 'PB1', '3': 'GND', '4': 'PB2', '5': 'PB3', '6': 'PB4', '7': 'PB5', '8': 'GND',
            '9': 'PB6', '10': 'PB7', '11': '~{OE_AL}', '12': '~{OE_AH}', '13': 'GND', '14': '~{OE_D}',
            '15': 'DIR_D', '16': '~{P_MR}', '17': '~{P_MW}', '18': 'GND', '19': '~{P_IOR}', '20': '~{P_IOW}',
            '21': '~{P_M1}', '22': '~{P_INTA}', '23': 'GND', '24': 'WAIT', '25': 'CLK_AL', '26': 'CLK_AH',
            '27': 'CLK_CTL', '28': 'GND', '29': '~{OE_ST}', '30': '~{RUN}', '31': 'SD_SCK', '32': 'SD_MOSI',
            '33': 'GND', '34': 'SD_MISO', '35': None, '36': '+3V3', '37': None, '38': 'GND', '39': 'VSYS',
            '40': 'VBUS',
            'TP1': 'GND', 'TP2': 'USB_DM', 'TP3': 'USB_DP', 'TP4': None, 'TP5': None, 'TP6': 'BOOTSEL',
            'D1': None, 'D2': 'GND', 'D3': None}
    pl('DPI-1S:RaspberryPi_Pico_2_W_SMD', 'A1', 'Raspberry Pi Pico 2 W', 381.0, 101.6, pico,
       fp='DPI-1S:RaspberryPi_Pico_2_W_SMD', ref_at=(363.22, 60.96, 'left'), val_at=(386.08, 60.96, 'left'))
    g.add_text('Pico 2 W připájený jako SMD modul, anténa nad výřezem u přední hrany', 381.0, 146.05)
    g.add_text('Plošky na spodní straně: TP2/TP3 USB, TP6 BOOTSEL, TP1 a D2 zem', 381.0, 149.86)

    # ---- power
    pl('Device:D_Schottky', 'D1', 'SS14', 309.88, 167.64, {'2': '+5V', '1': 'VSYS'}, rot=0,
       fp='Diode_SMD:D_SMA', ref_at=(309.88, 163.83), val_at=(309.88, 171.45), flags={'1': 0})
    pl('Device:C', 'C1', '22u/25V', 284.48, 172.72, {'1': '+5V', '2': 'GND'},
       fp='Capacitor_SMD:C_1206_3216Metric', ref_at=(287.02, 171.45, 'left'), val_at=(287.02, 173.99, 'left'),
       flags={'1': 90})
    pl('Device:C', 'C2', '10u/25V', 337.82, 172.72, {'1': '+3V3', '2': 'GND'},
       fp='Capacitor_SMD:C_0805_2012Metric', ref_at=(340.36, 171.45, 'left'), val_at=(340.36, 173.99, 'left'))
    g.add_text('Napájení: +5V sběrnice -> SS14 -> VSYS (USB lze připojit současně)', 309.88, 156.21)
    for i in range(11):
        ref = 'C%d' % (3 + i)
        x = 284.48 + (i % 6) * 10.16
        y = 200.66 + (i // 6) * 22.86
        net = '+3V3' if i < 6 else '+5V'
        pl('Device:C', ref, '100n', x, y, {'1': net, '2': 'GND'}, fp=FP_C,
           ref_at=(x + 2.54, y - 1.27, 'left'), val_at=(x + 2.54, y + 1.27, 'left'))
    g.add_text('Blokování U1-U6 (+3V3), U7-U11 (+5V)', 309.88, 189.23)

    # ---- power-on reset of the control latch: MCP100-450 in SOT-23 (pins RST, VDD, VSS as TO-92 'D')
    pl('Power_Supervisor:MCP100-450D', 'U12', 'MCP100T-450I/TT', 251.46, 246.38,
       {'1': '~{POR}', '2': '+5V', '3': 'GND'}, fp='Package_TO_SOT_SMD:SOT-23-3',
       ref_at=(245.11, 243.84, 'right'), val_at=(245.11, 248.92, 'right'))
    g.add_text('POR: nulování latche U9 (+5V < 4,38 V, po náběhu ~350 ms)', 248.92, 227.33)

    # ---- pull-ups / pull-downs: arrays 4 x 0603 (DPI-1: RN1 8x 10k, RN2 4x 4k7 bussed)
    rpack('RN1', '10k', 134.62, 246.38, [('+3V3', '~{OE_AL}'), ('+3V3', '~{OE_AH}'), ('+3V3', '~{OE_D}'),
                                         ('+3V3', '~{OE_ST}')])
    rpack('RN4', '10k', 170.18, 246.38, [('+3V3', '~{BTN}'), ('+3V3', 'CFG1'), ('+3V3', 'CFG2'),
                                        ('+3V3', 'DIR_D')])
    rpack('RN2', '4k7', 195.58, 246.38, [('GND', 'CLK_AL'), ('GND', 'CLK_AH'), ('GND', 'CLK_CTL'), (None, None)])
    pl('Device:R', 'R1', '1k', 210.82, 241.3, {'1': 'WAIT', '2': 'GND'}, fp=FP_R,
       ref_at=(213.36, 240.03, 'left'), val_at=(213.36, 242.57, 'left'))
    pl('Device:R', 'R2', '4k7', 223.52, 241.3, {'1': '+5V', '2': '~{MASTER}'}, fp=FP_R,
       ref_at=(226.06, 240.03, 'left'), val_at=(226.06, 242.57, 'left'))
    g.add_text('Klidové stavy: /OE neaktivní, hodiny latchí a WAIT v L, ~MASTER v H', 177.8, 223.52)
    g.add_text('CFG1, CFG2 bez propojek (trvale H)', 170.18, 233.68)

    # ---- user I/O at the front edge: side buttons and side-looking LEDs
    pl('Switch:SW_Push', 'SW1', 'RESET Pico', 50.8, 190.5, {'1': '~{RUN}', '2': 'GND'}, fp=FP_SW,
       ref_at=(50.8, 186.69), val_at=(50.8, 194.31))
    pl('Switch:SW_Push', 'SW2', 'BTN', 50.8, 205.74, {'1': '~{BTN}', '2': 'GND'}, fp=FP_SW,
       ref_at=(50.8, 201.93), val_at=(50.8, 209.55))
    pl('Switch:SW_Push', 'SW3', 'BOOTSEL', 50.8, 220.98, {'1': 'BOOTSEL', '2': 'GND'}, fp=FP_SW,
       ref_at=(50.8, 217.17), val_at=(50.8, 224.79))
    pl('Device:R', 'R4', '1k', 81.28, 190.5, {'1': 'LED_O', '2': 'LED_A'}, fp=FP_R,
       ref_at=(83.82, 189.23, 'left'), val_at=(83.82, 191.77, 'left'))
    pl('Device:LED', 'D3', 'LED zelená (uživ.)', 81.28, 203.2, {'2': 'LED_A', '1': 'GND'}, rot=90,
       fp=FP_LED, ref_at=(85.09, 201.93, 'left'), val_at=(85.09, 204.47, 'left'))
    pl('Device:R', 'R5', '680', 81.28, 226.06, {'1': '+3V3', '2': 'PWR_A'}, fp=FP_R,
       ref_at=(83.82, 224.79, 'left'), val_at=(83.82, 227.33, 'left'))
    pl('Device:LED', 'D4', 'LED žlutá (napájení)', 81.28, 238.76, {'2': 'PWR_A', '1': 'GND'}, rot=90,
       fp=FP_LED, ref_at=(85.09, 237.49, 'left'), val_at=(85.09, 240.03, 'left'))
    g.add_text('Ovládání a indikace (boční SMD tlačítka a LED na přední hraně)', 50.8, 180.34, 1.5)

    # ---- SD card
    sd = {'1': 'SD_DAT2', '2': 'GND', '3': 'SD_MOSI', '4': '+3V3', '5': 'SD_SCK', '6': 'GND', '7': 'SD_MISO',
          '8': 'SD_DAT1', 'SH': 'GND'}
    pl('Connector:Micro_SD_Card', 'J2', 'microSD (SPI, CS=GND)', 381.0, 203.2, sd,
       fp='Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5', ref_at=(358.14, 187.96, 'left'),
       val_at=(358.14, 220.98, 'left'))
    rpack('RN3', '10k', 345.44, 246.38, [('+3V3', 'SD_MOSI'), ('+3V3', 'SD_MISO'), ('+3V3', 'SD_DAT1'),
                                         ('+3V3', 'SD_DAT2')])
    pl('Device:C', 'C15', '100n', 393.7, 236.22, {'1': '+3V3', '2': 'GND'}, fp=FP_C,
       ref_at=(396.24, 234.95, 'left'), val_at=(396.24, 237.49, 'left'))
    g.add_text('SD karta na SPI1 (GP26-28), CS trvale aktivní (kompatibilní s MZPico)', 381.0, 182.88)
    g.add_text('Slot push-push, kontakt vložené karty nezapojený', 381.0, 186.69)

    # ---- from DPI-1 rev 1.2: series resistor in /RTL, /RES pull-down, optional capacitor on /INT1
    pl('Device:R', 'R6', '330R', 309.88, 294.64, {'1': '~{RTL}', '2': '~{RTL_OC}'}, fp=FP_R,
       ref_at=(312.42, 293.37, 'left'), val_at=(312.42, 295.91, 'left'))
    pl('Device:R', 'R7', '10k', 335.28, 294.64, {'1': '~{RES}', '2': 'GND'}, fp=FP_R,
       ref_at=(337.82, 293.37, 'left'), val_at=(337.82, 295.91, 'left'))
    pl('Device:C', 'C16', '220p', 360.68, 294.64, {'1': '~{INT1}', '2': 'GND'}, fp=FP_C,
       ref_at=(363.22, 293.37, 'left'), val_at=(363.22, 295.91, 'left'))
    g.add_text('Jako DPI-1 rev 1.2', 335.28, 276.86, 1.5)
    g.add_text('R6: /RTL z U10 přes 330R (LS05 vybíjí 20u na JPR-1V)', 335.28, 307.34)
    g.add_text('R7: pull-down /RES (při vypnutém SAPI čte L)', 335.28, 311.15)
    g.add_text('C16: /INT1 (NMI) proti špičkám při WAIT, neosazuje se (DNP)', 335.28, 314.96)

    # ---- USB-C at the front edge (new): USB 2.0 device, VBUS to Pico VBUS (pin 40)
    usb = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS',
           'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM',
           'A8': None, 'B8': None, 'SH': 'GND'}
    pl('Connector:USB_C_Receptacle_USB2.0_16P', 'J3', 'USB-C', 452.12, 101.6, usb,
       fp='Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', ref_at=(441.96, 73.66, 'left'),
       val_at=(441.96, 76.2, 'left'))
    pl('Power_Protection:USBLC6-2SC6', 'U13', 'USBLC6-2SC6', 495.3, 101.6,
       {'1': 'USB_DP', '6': 'USB_DP', '3': 'USB_DM', '4': 'USB_DM', '2': 'GND', '5': 'VBUS'},
       fp='Package_TO_SOT_SMD:SOT-23-6', ref_at=(500.38, 90.17, 'left'), val_at=(500.38, 92.71, 'left'))
    pl('Device:R', 'R8', '5k1', 477.52, 129.54, {'1': 'CC1', '2': 'GND'}, fp=FP_R,
       ref_at=(480.06, 128.27, 'left'), val_at=(480.06, 130.81, 'left'))
    pl('Device:R', 'R9', '5k1', 487.68, 129.54, {'1': 'CC2', '2': 'GND'}, fp=FP_R,
       ref_at=(490.22, 128.27, 'left'), val_at=(490.22, 130.81, 'left'))
    g.add_text('USB-C na přední hraně (nové): D+/D- na ploškách TP3/TP2 modulu,', 469.9, 63.5, 1.5)
    g.add_text('souběžně s micro-USB Pico; VBUS na pin 40 (VBUS), CC 5k1 = zařízení', 469.9, 67.31, 1.5)


def write():
    build()
    lib_syms = [S('lib_symbols')] + [g.lib_symbol(lid) for lid in g.used_libs]
    sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
           [S('uuid'), g.ROOT_UUID], [S('paper'), 'A2'],
           [S('title_block'), [S('title'), 'DPI-1S - Raspberry Pi Pico 2 W pro SAPI-1 (SMD, osazení JLCPCB)'],
            [S('date'), '2026-11-05'], [S('rev'), '1.0'], [S('company'), 'SAPI-1 / 8bity.cz'],
            [S('comment'), 1, 'Zapojení DPI-1 rev 1.2, SMD díly, USB-C. Popis: smd/docs/navrh.md, díly smd/docs/dily.md'],
            [S('comment'), 2, 'Pico 2 W: GP0-7 = PB (multiplex A/D/stav/latch), GP8-11 /OE+DIR, GP12-17 řízení']],
           lib_syms] + g.items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]],
                                  [S('embedded_fonts'), S('no')]]
    path = os.path.join(SMD, 'DPI-1S.kicad_sch')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(sch) + '\n')
    print('wrote', path, len(g.items), 'items')


if __name__ == '__main__':
    write()
