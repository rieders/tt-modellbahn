"""Schaltung der Trägerplatine Rev M (Modulvariante) – einzige Quelle für Bauteile und Netze.

Aufruf (aus tools/):  python gen.py
Konzept und Freigabe: ../docs/rev_m_konzept.md · Pinbelegung T-Display: ../../../docs/prototyp_tdisplay_s3.md
Nur THT-Teile und Buchsenleisten, alles selbst bestückt (JLCPCB liefert nur die Rohplatine).
"""
from kicad_gen import Block, Part, Sheet

# ------------------------------------------------------------------ Footprints (alle THT)
R_THT = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
C_KER = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
CP_470 = 'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm'
CP_100 = 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'
DO35 = 'Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal'
DO41 = 'Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal'
LED3 = 'LED_THT:LED_D3.0mm'
LOETOESE = 'TestPoint:TestPoint_THTPad_D3.0mm_Drill1.5mm'      # Stecklötöse RLP (Loch 1,5 mm)
BUCHSE_1X12 = 'BKL 10120951 (Buchsenleiste 1×12, 8,5 mm)'

_n = {}


def ref(prefix):
    _n[prefix] = _n.get(prefix, 0) + 1
    return f'{prefix}{_n[prefix]}'


def R(val, a, b, mpn, note=''):
    return Part(ref('R'), 'Device:R', val, {1: a, 2: b}, R_THT, mpn=mpn, note=note or 'THT')


def C(val, a, b, mpn='KERKO 100N'):
    return Part(ref('C'), 'Device:C', val, {1: a, 2: b}, C_KER, mpn=mpn, note='THT')


def TPt(net, label=None, fp=LOETOESE):
    return Part(ref('TP'), 'Connector:TestPoint', label or net, {1: net}, fp, mpn='RLP 100 (Lötöse)', note='THT')


# ================================================================== Blatt 1: Versorgung
J_DC = Part(ref('J'), 'Connector:Barrel_Jack_Switch', 'DC 12–15 V (5,5/2,1)', {1: 'VIN_RAW', 2: 'GND', 3: None},
            'traeger:DC-005C', 'C84007', mpn='DC-005C-20A (LCSC)', note='THT')
F_PTC = Part(ref('F'), 'Device:Polyfuse', 'PFRA 160 (1,6 A)', {1: 'VIN_RAW', 2: 'VIN_F'},
             'traeger:PTC_Radial_P5.08mm_W8.0mm', mpn='PFRA 160', note='THT')
Q_VP = Part(ref('Q'), 'Transistor_FET:IRF4905', 'IRF4905', {1: 'VP_G', 2: 'VIN_F', 3: 'V_IN'},
            'Package_TO_SOT_THT:TO-220-3_Vertical', mpn='IRF 4905', note='THT')
D_Z = Part(ref('D'), 'Device:D_Zener', 'ZF 15', {1: 'V_IN', 2: 'VP_G'}, DO35, mpn='ZF 15', note='THT')
R_G = R('10k', 'VP_G', 'GND', 'METALL 10,0K')
R_LED = R('6k8', 'V_IN', 'LED_A', 'METALL 6,80K', note='THT, LED 2 mA')
D_LED = Part(ref('D'), 'Device:LED', 'grün 2 mA', {2: 'LED_A', 1: 'GND'}, LED3, mpn='LED 3mm grün Low-Current', note='THT')

U_BUCK = Part(ref('U'), 'traeger:LM2596_Modul', 'LM2596-Modul 5,2 V', {1: 'V_IN', 2: 'GND', 3: '+5V_REG', 4: 'GND'},
              'traeger:LM2596_Modul', mpn='DEBO DCDC DOWN 1', note='Modul, auf 4 Stiften')
D_TD = Part(ref('D'), 'Device:D_Schottky', '1N5819', {2: '+5V_REG', 1: '+5V_TD'}, DO41, mpn='1N 5819', note='THT')
C_5V = Part(ref('C'), 'Device:C_Polarized', '100µ/16V', {1: '+5V_TD', 2: 'GND'}, CP_100, mpn='GA-A 100U 16', note='THT')
C_5Vk = C('100n', '+5V_TD', 'GND')

PWR1 = [Part('#FLG01', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'GND'}, in_bom=False),
        Part('#FLG02', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'VIN_RAW'}, in_bom=False),
        Part('#FLG03', 'power:PWR_FLAG', 'PWR_FLAG', {1: '+5V_TD'}, in_bom=False)]

blatt_versorgung = Sheet('Versorgung', 'versorgung.kicad_sch', 2, [
    Block('Eingang 12–15 V: DC-Buchse, PTC, Verpolschutz (P-FET)', 20, 30, 380, [J_DC, F_PTC, Q_VP, D_Z, R_G]),
    Block('Power-LED (an V_IN, 2 mA)', 20, 100, 120, [R_LED, D_LED]),
    Block('5 V für T-Display: LM2596-Modul + Schottky', 150, 100, 250, [U_BUCK, D_TD, C_5V, C_5Vk]),
    Block('Power-Flags (ERC)', 20, 170, 200, PWR1),
], notes=[(20, 210, 'Verpolschutz: IRF4905 (P-FET) in der Plusleitung, Drain am Eingang, Source = V_IN.\n'
                    'Gate über 10 k an GND; Z-Diode 15 V (ZF 15) zwischen Source und Gate begrenzt U_GS (IRF4905: ±20 V).\n'
                    'PTC PFRA 160: Haltestrom 1,6 A, Auslösestrom 3,2 A.\n'
                    'LM2596-Modul VOR dem ersten Einstecken des T-Display auf 5,2 V einstellen (hinter D3 ≈ 4,9 V).\n'
                    'D3 (1N5819) sperrt die Rückspeisung vom USB des T-Display in den LM2596.')])

# ================================================================== Blatt 2: Endstufe
U_INA = Part(ref('A'), 'traeger:Adafruit_INA219', 'Adafruit INA219 #904',
             {1: '+3V3', 2: 'GND', 3: 'I2C_SCL', 4: 'I2C_SDA', 5: 'V_MOT', 6: 'V_IN'},
             'traeger:Adafruit_INA219_904', mpn='BKL 10120948 (Buchsenleiste 1×6)', note='Modul, gesteckt')
C_M1 = Part(ref('C'), 'Device:C_Polarized', '470µ/25V', {1: 'V_MOT', 2: 'GND'}, CP_470, mpn='FM-A 470U 25A', note='THT')
C_M2 = C('100n', 'V_MOT', 'GND')
U_DRV = Part(ref('A'), 'traeger:Pololu_DRV8876', 'Pololu DRV8876 #4037',
             {1: 'V_MOT', 2: 'GND', 3: 'GLEIS_A', 4: 'GLEIS_B', 5: None, 6: 'DRV_nFAULT', 7: 'I_SENSE',
              8: 'VM', 9: 'GND', 10: 'DCC_EN', 11: 'DCC_PH', 12: 'GND', 13: '+3V3', 14: None},
             'traeger:Pololu_DRV8876_Carrier', mpn='FIS MK 01 7G (2 × Buchsenleiste 1×7)', note='Modul, gesteckt')
R_FLT = R('10k', '+3V3', 'DRV_nFAULT', 'METALL 10,0K')
R_EN = R('10k', 'DCC_EN', 'GND', 'METALL 10,0K', note='THT, Pull-down: Endstufe aus bei Reset')
J_GL = Part(ref('J'), 'Connector:Screw_Terminal_01x02', 'Gleis', {1: 'GLEIS_A', 2: 'GLEIS_B'},
            'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
            mpn='AKL 101-02', note='THT')
TP_A = TPt('GLEIS_A', 'Banane rot (A)')
TP_B = TPt('GLEIS_B', 'Banane schwarz (B)')
# Gleisspannungs-Anzeige: Duo-LED rot/grün antiparallel (2-polig) mit 4,7 kΩ direkt zwischen GLEIS_A und
# GLEIS_B. Aus = keine Spannung, gelb/orange = DCC (beide Farben wechseln), rot/grün = Analog je Richtung.
# 15 V / 4,7 kΩ ≈ 2,8 mA (Low-Current-LED hell genug, Standard-LED schwach sichtbar), P ≈ 48 mW.
# Feste Referenzen R8/D4 (nachgetragen), damit R7 (CS-Tiefpass) und die Platzierung gleich bleiben
R_GL = Part('R8', 'Device:R', '4k7', {1: 'GLEIS_A', 2: 'LED_GLEIS'}, R_THT, mpn='METALL 4,70K', note='THT, 0,25 W, Gleisanzeige')
D_GL = Part('D4', 'Device:LED_Dual_Bidirectional', 'Duo rot/grün', {1: 'LED_GLEIS', 2: 'GLEIS_B'}, LED3,
            mpn='Duo-LED 3 mm rot/grün 2-polig (prüfen)', note='THT, Kuppe bündig im Deckel')

PWR2 = [Part('#FLG04', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'V_IN'}, in_bom=False)]

blatt_endstufe = Sheet('Endstufe', 'endstufe.kicad_sch', 3, [
    Block('Strommessung INA219 (nur Zweig zur Endstufe, I2C 0x40)', 20, 30, 190, [U_INA]),
    Block('Pufferung an Pololu VIN', 220, 30, 120, [C_M1, C_M2]),
    Block('DCC-/Analog-Endstufe Pololu DRV8876 (PH/EN)', 20, 90, 250, [U_DRV, R_FLT, R_EN]),
    Block('Gleisausgang: Klemme RM 5,08 + Lötösen für Bananenbuchsen, Duo-LED „Gleis“', 280, 90, 130, [J_GL, TP_A, TP_B, R_GL, D_GL]),
    Block('', 20, 175, 60, PWR2),
], notes=[(90, 175, 'PMODE fest GND (PH/EN), SLEEP fest 3V3, IMODE und VREF offen (Modul: ITRIP ≈ 1,3 A).\n'
                    'CS (2,5 V/A, IPROPI über 2,49 k auf dem Modul) über RC 1 k / 47 nF an GPIO1; FAULT mit 10 k Pull-up an 3V3.\n'
                    'EN mit 10 k Pull-down: GPIO12 ist beim Reset und Flashen hochohmig.\n'
                    'Programmiergleis = Gleisausgang, Stromgrenze 250 mA nur in der Firmware.')])

# ================================================================== Blatt 3: Steuerung
U_TD = Part(ref('U'), 'traeger:T-Display-S3', 'LilyGO T-Display S3',
            {1: '+3V3', 2: 'GND', 3: 'GND', 4: None, 5: 'ENC_A', 6: 'ENC_B', 7: 'UPDI_TX', 8: 'UPDI',
             9: 'I2C_SDA', 10: 'I2C_SCL', 11: 'GND', 12: 'GND',
             13: '+5V_TD', 14: 'GND', 15: None, 16: None, 17: 'DCC_PH', 18: 'DCC_EN', 19: 'DRV_nFAULT',
             20: 'GPIO10', 21: 'GPIO3', 22: 'ENC_SW', 23: 'I_SENSE_F', 24: '+3V3'},
            'traeger:T-Display-S3_Buchsenleisten', mpn='2 × ' + BUCHSE_1X12, note='THT')
C_3V3 = C('100n', '+3V3', 'GND')
J_I2C = Part(ref('J'), 'Connector_Generic:Conn_01x04', 'I2C', {1: '+3V3', 2: 'GND', 3: 'I2C_SDA', 4: 'I2C_SCL'},
             'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', mpn='Stiftleiste 1×4 (von 1×40)', note='THT')
J_ENC = Part(ref('J'), 'Connector_Generic:Conn_01x05', 'KY-040',
             {1: 'ENC_A', 2: 'ENC_B', 3: 'ENC_SW', 4: '+3V3', 5: 'GND'},
             'Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical', mpn='Stiftleiste 1×5 (von 1×40)', note='THT')
R_SW = R('10k', '+3V3', 'ENC_SW', 'METALL 10,0K')
R_UTX = R('4k7', 'UPDI_TX', 'UPDI', 'METALL 4,70K')
JP_VCC = Part(ref('JP'), 'Jumper:SolderJumper_2_Bridged', 'UPDI-VCC 3V3', {1: '+3V3', 2: 'VCC_TGT'},
              'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm', in_bom=False,
              note='geschlossen: Ziel (Wagendecoder) wird über VCC mit 3,3 V versorgt; zum Trennen aufkratzen')
J_UPDI = Part(ref('J'), 'Connector_Generic:Conn_01x03', 'UPDI', {1: 'UPDI', 2: 'GND', 3: 'VCC_TGT'},
              'Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal', mpn='JST PH3P ST90', note='THT')
J_FL = Part(ref('J'), 'Connector_Generic:Conn_01x10', 'Flash-Halterung',
            {1: 'GLEIS_A', 2: 'GLEIS_B', 3: 'UPDI', 4: 'GND', 5: 'VCC_TGT', 6: None, 7: None, 8: None, 9: None,
             10: 'GND'},
            'Connector_JST:JST_XH_S10B-XH-A-1_1x10_P2.50mm_Horizontal', mpn='MOLEX 22057105', note='THT')   # Mini-SPOX, passt in den XH-Footprint
# CS-Tiefpass direkt am ADC-Pin (GPIO1): 1 k Serie, 47 nF nach GND.
# tau = (2,49 k auf dem Modul + 1 k) × 47 nF ≈ 0,16 ms; ACK (≥ 5 ms) und Überstrom (5-ms-Takt) unkritisch.
R_CS = R('1k', 'I_SENSE', 'I_SENSE_F', 'METALL 1,00K', 'THT, liegend unter dem T-Display')
C_CS = C('47n', 'I_SENSE_F', 'GND', 'KERKO 47N')
TPS = [TPt('V_IN'), TPt('+5V_TD', '5V'), TPt('+3V3', '3V3'), TPt('GND'), TPt('GND'), TPt('I_SENSE', 'CS'),
       TPt('VM'), TPt('GPIO3', 'IO3'), TPt('GPIO10', 'IO10')]

blatt_steuerung = Sheet('Steuerung', 'steuerung.kicad_sch', 4, [
    Block('T-Display S3 (ESP32-S3) auf 2 × 12 Buchsenleisten', 20, 30, 140, [U_TD, C_3V3, R_CS, C_CS]),
    Block('I2C-Stiftleiste (SCL = GPIO43, SDA = GPIO44)', 170, 30, 90, [J_I2C]),
    Block('Drehencoder KY-040 (Dupont 1×5)', 270, 30, 140, [J_ENC, R_SW]),
    Block('UPDI (SerialUPDI: TX über 4,7 k, RX direkt), VCC über Lötbrücke', 170, 100, 240, [R_UTX, JP_VCC, J_UPDI]),
    Block('Flash-Halterung (Mini-SPOX 10), TLED1–4 offen', 20, 160, 150, [J_FL]),
    Block('Testpunkte (Lötösen)', 180, 160, 230, TPS),
], notes=[(20, 215, 'Pull-ups I2C: auf dem INA219-Modul (10 k). Pull-ups CLK/DT: auf dem KY-040-Modul.\n'
                    'GPIO3 = Strapping-Pin, GPIO10 = Reserve RailCom: nur Testpunkte.\n'
                    '3,3 V kommen vom LDO des T-Display (INA219, Pull-ups, KY-040, SLEEP, UPDI-Ziel).')])

BLAETTER = [blatt_versorgung, blatt_endstufe, blatt_steuerung]

H = [Part(f'H{i}', 'Mechanical:MountingHole', 'M3', {}, 'MountingHole:MountingHole_3.2mm_M3', '', in_bom=False)
     for i in range(1, 5)]
ROOT_BLOCKS = [Block('Montagelöcher M3 (wie Rev A)', 30, 100, 120, H)]
ROOT_NOTES = [(30, 140,
               'Trägerplatine Rev M (Modulvariante) für LilyGO T-Display S3 – Lok-Teststand / Programmierpult\n'
               'Eingang 12–15 V · Pololu DRV8876 · Adafruit INA219 · LM2596-Modul · UPDI · KY-040 · Flash-Halterung\n'
               'Nur THT und Buchsenleisten, selbst bestückt. Konzept: docs/rev_m_konzept.md\n'
               'Schaltplan wird aus tools/schaltung.py erzeugt (python gen.py) – Änderungen dort vornehmen.')]
