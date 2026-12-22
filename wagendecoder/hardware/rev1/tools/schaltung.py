"""Schaltung Wagendecoder Rev 1 – einzige Quelle für Bauteile und Netze.

Aufruf (aus tools/):  python gen.py
Konzept und Freigabe: ../../../docs/rev1_konzept.md
Bestückt bei JLCPCB (nur Oberseite). Lötpads und Testpads ohne Bauteil (in_bom=False).
"""
from kicad_gen import Block, Part, Sheet

# ------------------------------------------------------------------ Footprints
R0402 = 'Resistor_SMD:R_0402_1005Metric'
R0805 = 'Resistor_SMD:R_0805_2012Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
SOD323 = 'Diode_SMD:D_SOD-323'
SMF = 'Diode_SMD:D_SMF'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOT363 = 'Package_TO_SOT_SMD:SOT-363_SC-70-6'
SOT89 = 'Package_TO_SOT_SMD:SOT-89-3'
QFN20 = 'Package_DFN_QFN:VQFN-20-1EP_3x3mm_P0.4mm_EP1.7x1.7mm'
TESTPAD = 'wagen:Testpad_Unten_D1.5'       # Unterseite, für die Pogo-Pins der Flash-Halterung
LOETPAD = 'wagen:Loetpad_1.5x1.8'          # Oberseite, für Litzen
PASSLOCH = 'wagen:Passloch_1.2'            # NPTH für die Passstifte der Flash-Halterung

# ------------------------------------------------------------------ LCSC (JLCPCB), per API geprüft 2026-12-22
LCSC_R = {'470R': 'C25117', '4k7': 'C25900', '10k': 'C25744', '33k': 'C25779', '100k': 'C25741'}  # 0402, Basic
B5819WS = 'C64886'      # Extended, "preferred" (keine Ladegebühr)
AO3400A = 'C20917'      # Basic
NX3008 = 'C396098'      # Extended; Doppel-N-FET 30 V, Vth 1,1 V (Ausgänge, Platz statt 4 × SOT-23)

_n = {}


def ref(prefix):
    _n[prefix] = _n.get(prefix, 0) + 1
    return f'{prefix}{_n[prefix]}'


def R(val, a, b, fp=R0402, lcsc=None, note=''):
    return Part(ref('R'), 'Device:R', val, {1: a, 2: b}, fp, lcsc or LCSC_R[val], note=note)


def C(val, a, b, fp, lcsc, mpn=''):
    return Part(ref('C'), 'Device:C', val, {1: a, 2: b}, fp, lcsc, mpn=mpn)


def SCHOTTKY(a, k):
    return Part(ref('D'), 'Device:D_Schottky', 'B5819WS', {2: a, 1: k}, SOD323, B5819WS, mpn='B5819WS')


def FET(gate, drain):
    return Part(ref('Q'), 'Transistor_FET:AO3400A', 'AO3400A', {1: gate, 2: 'GND', 3: drain}, SOT23, AO3400A,
                mpn='AO3400A')


def LP(net, label):
    return Part(ref('J'), 'Connector:TestPoint', label, {1: net}, LOETPAD, in_bom=False, note='Lötpad oben')


def TP(net, label):
    return Part(ref('TP'), 'Connector:TestPoint', label, {1: net}, TESTPAD, in_bom=False, note='Testpad unten')


# ================================================================== Gleis, Gleichrichter, Puffer
# Brücke aus 4 × B5819WS: GND ist der Minuspol.
D_BR = [SCHOTTKY('GLEIS_A', 'VR'), SCHOTTKY('GLEIS_B', 'VR'), SCHOTTKY('GND', 'GLEIS_A'), SCHOTTKY('GND', 'GLEIS_B')]
# TVS am Gleiseingang: kein Platz in der Bauteilzone 15–43 mm → Punkt für Rev 2 (Entscheidung 6).
PADS_GLEIS = [LP('GLEIS_A', 'GlA'), LP('GLEIS_B', 'GlB'), LP('VR', 'VS'), LP('GND', 'GND')]
TP_GLEIS = [TP('GLEIS_A', 'Gleis A'), TP('GLEIS_B', 'Gleis B')]

# ================================================================== 3,3 V
# HT7533-1 (30 V, 2,5 µA), Schottky in Reihe: das VCC-Pad darf die MCU von außen speisen,
# ohne über den LDO in VR zurückzuspeisen.
U_LDO = Part(ref('U'), 'Regulator_Linear:HT75xx-1-SOT89', 'HT7533-1', {1: 'GND', 2: 'VR', 3: 'VLDO'}, SOT89,
             'C14289', mpn='HT7533-1')
C_IN = C('1µ/25V', 'VR', 'GND', C0402, 'C52923', 'CL05A105KA5NQNC')
C_LDO = C('10µ/6,3V', 'VLDO', 'GND', C0402, 'C15525', 'CL05A106MQ5NUNC')
D_RS = SCHOTTKY('VLDO', '+3V3')
C_MCU = C('100n', '+3V3', 'GND', C0402, 'C1525', 'CL05B104KO5NNNC')

# ================================================================== MCU
# ATtiny1616 VQFN-20. Pinbelegung: rev1_konzept.md (TCA0 Split: WO0 PB0, WO1 PB1, WO3 PA3, WO4 PA4).
U_MCU = Part(ref('U'), 'MCU_Microchip_ATtiny:ATtiny1616-M', 'ATtiny1616-MNR',
             {1: None,          # PA2 frei
              2: 'A3_G',        # PA3 WO3
              3: 'GND', 4: '+3V3',
              5: 'A4_G',        # PA4 WO4
              6: None,          # PA5 frei
              7: 'DCC_IN',      # PA6 DCC (voll asynchron)
              8: 'ACK_G',       # PA7 ACK
              9: None, 10: None,
              11: None,         # PB3 RailCom RX (Rev 2)
              12: None,         # PB2 RailCom TX (Rev 2)
              13: 'A2_G',       # PB1 WO1
              14: 'A1_G',       # PB0 WO0
              15: None, 16: None, 17: None, 18: None,
              19: 'UPDI_MCU',   # PA0 UPDI
              20: 'U_MESS',     # PA1 AIN1
              21: 'GND'},
             QFN20, 'C507118', mpn='ATTINY1616-MNR')
R_UPDI = R('470R', 'UPDI', 'UPDI_MCU', note='Schutz; der Teststand hat 4,7 k im TX-Zweig')
R_DCC = [R('33k', 'GLEIS_A', 'DCC_IN'), R('10k', 'DCC_IN', 'GND')]
R_U = [R('100k', 'VR', 'U_MESS'), R('10k', 'U_MESS', 'GND')]
TP_UPDI = [TP('UPDI', 'UPDI'), TP('GND', 'GND'), TP('+3V3', 'VCC')]

# ================================================================== ACK-Last und Ausgänge
# ACK: 2 × 300 Ω 0805 parallel = 150 Ω (Basic statt 150 Ω 1206 Extended), je 1 W für 6 ms bei 18 V.
R_ACK = [R('300R', 'VR', 'ACK_L', R0805, 'C17617', 'je 125 mW, parallel 150 Ω'),
         R('300R', 'VR', 'ACK_L', R0805, 'C17617', 'je 125 mW, parallel 150 Ω')]
Q_ACK = FET('ACK_G', 'ACK_L')
# A1–A4: 2 × NX3008NBKS (je 0,35 A, ≈ 1,5 Ω bei 3 V Gate) – reicht für LED-Beleuchtung bis ≈ 100 mA je Ausgang.
Q_OUT = [Part(ref('Q'), 'wagen:NX3008NBKS', 'NX3008NBKS',
              {2: f'A{a}_G', 6: f'A{a}', 1: 'GND', 5: f'A{b}_G', 3: f'A{b}', 4: 'GND'}, SOT363, NX3008,
              mpn='NX3008NBKS,115') for a, b in ((1, 2), (3, 4))]
R_PD = [R('100k', g, 'GND') for g in ('ACK_G', 'A1_G', 'A2_G', 'A3_G', 'A4_G')]
PADS_OUT = [LP('VR', 'V+')] + [LP(f'A{i}', f'A{i}') for i in range(1, 5)]

PWR = [Part('#FLG01', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'GND'}, in_bom=False),
       Part('#FLG02', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'VR'}, in_bom=False),
       Part('#FLG03', 'power:PWR_FLAG', 'PWR_FLAG', {1: '+3V3'}, in_bom=False)]

blatt = Sheet('Wagendecoder', 'wagendecoder_rev1.kicad_sch', 2, [
    Block('Gleis, Gleichrichter (4 × B5819WS), Puffer-Pads VS/GND', 20, 30, 190, D_BR + PADS_GLEIS + TP_GLEIS),
    Block('3,3 V: HT7533-1, Schottky gegen Rückspeisung (VCC-Pad)', 220, 30, 180, [U_LDO, C_IN, C_LDO, D_RS, C_MCU] + PWR),
    Block('ATtiny1616 (VQFN-20), UPDI, DCC-Eingang, Spannungsmessung', 20, 110, 250, [U_MCU, R_UPDI] + R_DCC + R_U + TP_UPDI),
    Block('ACK-Last 150 Ω und Ausgänge A1–A4 (Low-Side, gegen V+)', 280, 110, 130, R_ACK + [Q_ACK] + Q_OUT + R_PD + PADS_OUT),
], notes=[(20, 250, 'DCC: 33 k / 10 k von Gleis A, Klemmung über die interne Schutzdiode (≈ 0,5 mA bei 20 V).\n'
                    'U-Messung: 100 k / 10 k, VR bis 20 V → 1,8 V an AIN1.\n'
                    'Gate-Pulldowns 100 k: Ausgänge und ACK bleiben aus, bis die Firmware läuft (Flashen über VCC ≤ 50 mA).\n'
                    'Frei: PA2, PA5, PB4, PB5, PC0–PC3; PB2/PB3 für RailCom (Rev 2) freigehalten.')])

BLAETTER = [blatt]

H = [Part(f'H{i}', 'Mechanical:MountingHole', 'Passloch 1,2', {}, PASSLOCH, '', in_bom=False) for i in (1, 2)]
ROOT_BLOCKS = [Block('Passlöcher (Flash-Halterung)', 30, 100, 120, H)]
ROOT_NOTES = [(30, 140,
               'Wagendecoder Rev 1 – ATtiny1616, DCC (NmraDcc), 4 Ausgänge, ACK, 50 × 8 mm, 0,8 mm\n'
               'Konzept: docs/rev1_konzept.md · Maße: hardware/wagendecoder_mass.scad\n'
               'Schaltplan wird aus tools/schaltung.py erzeugt (python gen.py) – Änderungen dort vornehmen.')]
