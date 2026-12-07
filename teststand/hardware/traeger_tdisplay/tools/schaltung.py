"""Schaltung der Trägerplatine T-Display S3 – einzige Quelle für Bauteile und Netze.

Aufruf (aus diesem Ordner):  python -m gen   bzw.  python gen.py
Pinbelegung: ../../../docs/prototyp_tdisplay_s3.md
"""
from kicad_gen import Block, Part, Sheet

# ------------------------------------------------------------------ Footprints
R0603 = 'Resistor_SMD:R_0603_1608Metric'
R1206 = 'Resistor_SMD:R_1206_3216Metric'
R2512 = 'Resistor_SMD:R_2512_6332Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
C1210 = 'Capacitor_SMD:C_1210_3225Metric'
LED0805 = 'LED_SMD:LED_0805_2012Metric'
SOD123 = 'Diode_SMD:D_SOD-123'
SMA = 'Diode_SMD:D_SMA'
SMB = 'Diode_SMD:D_SMB'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
TP = 'TestPoint:TestPoint_Pad_D1.5mm'

# ------------------------------------------------------------------ LCSC (JLCPCB)
# Alle Nummern über die JLCPCB-Teile-API geprüft (tools/pruefe_lcsc.py).
LCSC_R = {  # 0603, 1 %
    '10R': None, '100R': 'C22775', '270R': 'C22966', '470R': 'C23179', '680R': 'C23228',
    '1k': 'C21190', '1k5': 'C22843', '2k2': 'C4190', '2k7': 'C13167', '5k6': 'C23189', '4k7': 'C23162', '10k': 'C25804',
    '20k': 'C4184', '33k': 'C4216', '47k': 'C25819', '100k': 'C25803', '180k': 'C22827',
    '220k': 'C22961',
}
LCSC_C = {'100n': 'C14663', '10n': 'C57112', '22n': 'C21122'}

_n = {}


def ref(prefix):
    _n[prefix] = _n.get(prefix, 0) + 1
    return f'{prefix}{_n[prefix]}'


def R(val, a, b, fp=R0603, lcsc=None, dnp=False, note=''):
    return Part(ref('R'), 'Device:R', val, {1: a, 2: b}, fp, lcsc or LCSC_R.get(val) or '', dnp=dnp, note=note)


def C(val, a, b, fp=C0603, lcsc=None, dnp=False):
    return Part(ref('C'), 'Device:C', val, {1: a, 2: b}, fp, lcsc or LCSC_C.get(val, ''), dnp=dnp)


def LED(color, a, k, lcsc):
    return Part(ref('D'), 'Device:LED', color, {2: a, 1: k}, LED0805, lcsc)


def TPt(net, label=None):
    return Part(ref('TP'), 'Connector:TestPoint', label or net, {1: net}, TP, in_bom=False)


# ================================================================== Blatt 1: Versorgung
J_DC = Part(ref('J'), 'Connector:Barrel_Jack_Switch', 'DC 15–18 V (5,5/2,1)', {1: 'VIN_RAW', 2: 'GND', 3: None},
            'traeger:DC-005C', 'C84007', mpn='DC-005C-20A', note='THT')
J_IN = Part(ref('J'), 'Connector:Screw_Terminal_01x02', 'IN 15–18 V', {1: 'VIN_RAW', 2: 'GND'},
            'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm', 'C474881',
            mpn='KF301-5.0-2P', note='THT')
Q_VP = Part(ref('Q'), 'traeger:AO4407A', 'AO4407A', {1: 'VIN_PROT', 2: 'VIN_PROT', 3: 'VIN_PROT', 4: 'VP_G',
                                                     5: 'VIN_RAW', 6: 'VIN_RAW', 7: 'VIN_RAW', 8: 'VIN_RAW'},
            'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 'C2841482')
D_Z = Part(ref('D'), 'Device:D_Zener', 'BZT52C12', {1: 'VIN_PROT', 2: 'VP_G'}, SOD123, 'C43491')
R_GS = R('1k', 'VP_G', 'VP_GR', note='Gate-Reihenwiderstand')
R_G = R('100k', 'VP_GR', 'GND')
C_GS = C('100n', 'VIN_PROT', 'VP_G')
F1 = Part(ref('F'), 'Device:Polyfuse', 'PTC 2 A / 24 V', {1: 'VIN_PROT', 2: 'VIN'},
          'Fuse:Fuse_1812_4532Metric', 'C434887', mpn='SMD1812P200TF/24')
D_TVS1 = Part(ref('D'), 'Device:D_Zener', 'SMBJ24A', {1: 'VIN', 2: 'GND'}, SMB, 'C123819')
C_IN1 = C('10µ/50V', 'VIN', 'GND', C1206, 'C13585')
C_IN2 = C('100n', 'VIN', 'GND')

U_BUCK = Part(ref('U'), 'Regulator_Switching:AP63205WU', 'AP63205WU', {1: '+5V', 2: 'VIN', 3: 'VIN', 4: 'GND',
                                                                        5: 'SW5', 6: 'BST5'},
              'Package_TO_SOT_SMD:TSOT-23-6', 'C2071056')
C_BST = C('100n', 'BST5', 'SW5')
L1 = Part(ref('L'), 'Device:L', '4,7µH', {1: 'SW5', 2: '+5V'}, 'Inductor_SMD:L_Sunlord_SWPA6045S', 'C78804',
          mpn='SWPA6045S4R7MT')
C_O1 = C('22µ/25V', '+5V', 'GND', C1210, 'C52306')
C_O2 = C('22µ/25V', '+5V', 'GND', C1210, 'C52306')
U_LDO = Part(ref('U'), 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', {1: '+5V', 2: 'GND', 3: '+5V', 4: None, 5: '+3V3'},
              'Package_TO_SOT_SMD:SOT-23-5', 'C51118')
C_LI = C('10µ/25V', '+5V', 'GND', C0805, 'C15850')
C_LO = C('10µ/25V', '+3V3', 'GND', C0805, 'C15850')
D_TD = Part(ref('D'), 'Device:D_Schottky', 'B5819W', {2: '+5V', 1: '+5V_TD'}, SOD123, 'C8598')
R_L5 = R('1k5', '+5V', 'LED5_A')
D_L5 = LED('grün 5V', 'LED5_A', 'GND', 'C2297')

PWR1 = [Part('#FLG01', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'VIN'}, in_bom=False),
        Part('#FLG02', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'GND'}, in_bom=False),
        Part('#FLG03', 'power:PWR_FLAG', 'PWR_FLAG', {1: '+5V'}, in_bom=False),
        Part('#FLG04', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'VIN_RAW'}, in_bom=False),
        Part('#FLG06', 'power:PWR_FLAG', 'PWR_FLAG', {1: '+5V_TD'}, in_bom=False)]

blatt_versorgung = Sheet('Versorgung', 'versorgung.kicad_sch', 2, [
    Block('Eingang 15–18 V, Verpolschutz, PTC, TVS', 20, 30, 380, [J_DC, J_IN, Q_VP, D_Z, C_GS, R_GS, R_G, F1, D_TVS1, C_IN1, C_IN2]),
    Block('Step-down 5 V / 2 A (AP63205, 1,1 MHz)', 20, 110, 250, [U_BUCK, C_BST, L1, C_O1, C_O2]),
    Block('5 V für T-Display (über Schottky, keine Rückspeisung bei USB)', 280, 110, 120, [D_TD]),
    Block('LED 5 V', 280, 160, 120, [R_L5, D_L5]),
    Block('3,3 V Logik Trägerplatine (eigener LDO, getrennt vom T-Display)', 280, 200, 120, [U_LDO, C_LI, C_LO]),
    Block('Power-Flags (ERC)', 20, 200, 200, PWR1),
], notes=[(20, 240, 'Verpolschutz: P-FET (AO4407A) in der Plusleitung, Gate über 1 k + 100 k an GND, 100 nF S–G (sanftes Einschalten), Z-Diode 12 V begrenzt U_GS.\n'
                    'PTC 2 A begrenzt den Gesamtstrom, SMBJ24A fängt Spitzen auf dem 15–18-V-Bus (VIN) ab.\n'
                    'D3 (B5819W): Anode +5V → Kathode +5V_TD. Speist das T-Display, sperrt Rückspeisung vom USB in die Trägerplatine.\n'
                    'Eigener LDO (AP2112K-3.3) für die Logik der Trägerplatine; die 3V3-Pins des T-Display bleiben offen.\n'
                    'AP63205: Bauteile nach Datenblatt Tab. 3 (5 V: L = 4,7 µH, C_IN = 10 µF, C_OUT = 2 × 22 µF, C_BST = 100 nF).')])

# ================================================================== Blatt 2: Endstufe
R_SH = R('0R1 1W', 'VIN', 'VM', R2512, 'C25466')
U_INA = Part(ref('U'), 'Amplifier_Current:INA180A1', 'INA180A1', {1: 'ISENSE_RAW', 2: 'GND', 3: 'VIN', 4: 'VM', 5: '+3V3'},
             'Package_TO_SOT_SMD:SOT-23-5', 'C122228')
C_INA = C('100n', '+3V3', 'GND')
R_IF = R('1k', 'ISENSE_RAW', 'I_SENSE')
C_IF = C('100n', 'I_SENSE', 'GND')

C_VM1 = Part(ref('C'), 'Device:C_Polarized', '47µ/35V', {1: 'VM', 2: 'GND'}, 'Capacitor_SMD:CP_Elec_6.3x5.7',
             'C165542', mpn='MVK35V47M6.3*6')
C_VM2 = C('10µ/50V', 'VM', 'GND', C1206, 'C13585')
C_VM3 = C('100n', 'VM', 'GND')
U_DRV = Part(ref('U'), 'traeger:DRV8874PWP', 'DRV8874PWPR',
             {1: 'DCC_EN', 2: 'DCC_PH', 3: 'DRV_nSLEEP', 4: 'DRV_nFAULT', 5: 'DRV_VREF', 6: 'DRV_IPROPI',
              7: 'DRV_IMODE', 8: 'OUT1', 9: 'GND', 10: 'OUT2', 11: 'VM', 12: 'DRV_VCP', 13: 'DRV_CPH',
              14: 'DRV_CPL', 15: 'GND', 16: 'GND', 17: 'GND'},
             'Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm', 'C1855818')
C_CP = C('22n', 'DRV_CPH', 'DRV_CPL')
C_VCP = C('100n', 'DRV_VCP', 'VM')
R_IMODE = R('20k', 'DRV_IMODE', 'GND', note='IMODE Stufe 2: Cycle-by-Cycle, Auto-Retry')
R_VR1 = R('10k', '+3V3', 'DRV_VREF')
R_VR2 = R('33k', 'DRV_VREF', 'GND')
C_VR = C('100n', 'DRV_VREF', 'GND')
R_IP = R('5k6', 'DRV_IPROPI', 'IPROPI_POT', note='begrenzt ITRIP auf max. ca. 1,0 A (Relais HFD4: Nennstrom 1 A)')
U_POT = Part(ref('U'), 'Potentiometer_Digital:MCP4017-xxxxLT', 'MCP4017T-503E', {1: '+3V3', 2: 'GND', 3: 'I2C_SCL',
                                                                                4: 'I2C_SDA', 5: 'GND', 6: 'IPROPI_POT'},
             'Package_TO_SOT_SMD:SOT-363_SC-70-6', 'C478095')
C_POT = C('100n', '+3V3', 'GND')
R_SLP = R('100k', 'DRV_nSLEEP', 'GND')
R_EN = R('100k', 'DCC_EN', 'GND')
R_FLT = R('10k', '+3V3', 'DRV_nFAULT')

R_RC = R('10R', 'OUT1', 'TRK_A', R1206, 'C17903')
D_RC1 = Part(ref('D'), 'Diode:SS34', 'SS34', {2: 'OUT1', 1: 'RC_M1'}, SMA, 'C8678')
D_RC2 = Part(ref('D'), 'Diode:SS34', 'SS34', {2: 'RC_M1', 1: 'TRK_A'}, SMA, 'C8678')
D_RC3 = Part(ref('D'), 'Diode:SS34', 'SS34', {2: 'TRK_A', 1: 'RC_M2'}, SMA, 'C8678')
D_RC4 = Part(ref('D'), 'Diode:SS34', 'SS34', {2: 'RC_M2', 1: 'OUT1'}, SMA, 'C8678')
D_TVS2 = Part(ref('D'), 'Device:D_TVS', 'SMBJ24CA', {1: 'TRK_A', 2: 'OUT2'}, SMB, 'C78416')

K_REL = Part(ref('K'), 'traeger:HFD4-SR', 'HFD4/5-SR', {1: '+5V', 8: 'REL_DRV', 3: 'TRK_A', 2: 'PROG_A', 4: 'ROLL_A',
                                                    6: 'OUT2', 7: 'PROG_B', 5: 'ROLL_B'},
             'traeger:Relay_DPDT_Hongfa_HFD4-SR', 'C64399',
             note='abgefallen: Programmiergleis (NC 2/7), angezogen: Rollen (NO 4/5)')
Q_REL = Part(ref('Q'), 'Transistor_FET:AO3400A', 'AO3400A', {1: 'REL_G', 2: 'GND', 3: 'REL_DRV'}, SOT23, 'C20917')
R_RG = R('100R', 'REL_ROLLEN', 'REL_G')
R_RGD = R('100k', 'REL_G', 'GND')
D_FW = Part(ref('D'), 'Diode:1N4148W', '1N4148W', {1: '+5V', 2: 'REL_DRV'}, SOD123, 'C81598')
J_ROLL = Part(ref('J'), 'Connector:Screw_Terminal_01x02', 'ROLLEN', {1: 'ROLL_A', 2: 'ROLL_B'},
              'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm', 'C474881',
              mpn='KF301-5.0-2P', note='THT')
J_PROG = Part(ref('J'), 'Connector:Screw_Terminal_01x02', 'PROG', {1: 'PROG_A', 2: 'PROG_B'},
              'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm', 'C474881',
              mpn='KF301-5.0-2P', note='THT')
PWR2 = [Part('#FLG05', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'VM'}, in_bom=False)]

blatt_endstufe = Sheet('Endstufe', 'endstufe.kicad_sch', 3, [
    Block('Strommessung High-Side (0,1 Ω, INA180A1 = 2 V/A → GPIO1)', 20, 30, 190, [R_SH, U_INA, C_INA, R_IF, C_IF]),
    Block('DCC-Endstufe DRV8874 (PH/EN-Modus)', 220, 30, 190, [U_DRV, C_CP, C_VCP, C_VM1, C_VM2, C_VM3]),
    Block('Stromgrenze ITRIP = VREF / (R_IPROPI · 450 µA/A)', 20, 100, 190, [R_VR1, R_VR2, C_VR, R_IP, U_POT, C_POT, R_IMODE]),
    Block('Steuerleitungen', 220, 120, 190, [R_SLP, R_EN, R_FLT]),
    Block('RailCom-Messwiderstand (10 Ω ∥ 2 × 2 Schottky) und Gleis-TVS', 20, 165, 190,
          [R_RC, D_RC1, D_RC2, D_RC3, D_RC4, D_TVS2]),
    Block('Umschaltung Rollenprüfstand / Programmiergleis', 220, 165, 190, [K_REL, Q_REL, R_RG, R_RGD, D_FW, J_ROLL, J_PROG]),
    Block('', 20, 235, 60, PWR2),
], notes=[(90, 240, 'Stromgrenze: VREF = 3,3 V · 33k/43k = 2,53 V; R_IPROPI = 5,6 k + MCP4017 (0…50 k, Rheostat W–B).\n'
                    '  Poti 0 → max. ca. 0,99 A (Relais HFD4: Nennstrom 1 A), Einschaltwert 3Fh → ca. 185 mA, Prog.-Gleis 250 mA → Code 43 (≈ 17 k).\n'
                    'IMODE = 20 k: Cycle-by-Cycle-Begrenzung, nFAULT meldet ITRIP sofort; Überstrom > 6 A mit Auto-Retry.\n'
                    'EN = 0 (bei nSLEEP = 1): Bremse, beide Low-Side-FETs an = RailCom-Cutout.\n'
                    'Shunt auf der High-Side, weil GND/PGND am DRV8874 max. ±0,3 V auseinander liegen dürfen.\n'
                    'Relais nur bei abgeschalteter Endstufe umschalten (Firmware).')])

# ================================================================== Blatt 3: RailCom
def rc_div(src, node, rtop):
    return [R('47k', src, node), R(rtop, node, '+3V3'),
            Part(ref('D'), 'Diode:BAT54S', 'BAT54S', {1: 'GND', 2: '+3V3', 3: node}, SOT23, 'C47546')]


RC_A0 = rc_div('OUT1', 'RC_A0', '220k')
RC_A1 = rc_div('OUT1', 'RC_A1', '180k')
RC_B0 = rc_div('TRK_A', 'RC_B0', '220k')
RC_B1 = rc_div('TRK_A', 'RC_B1', '180k')
U_CMP1 = Part(ref('U'), 'Comparator:LMV331', 'LMV331', {1: 'RC_B1', 2: 'GND', 3: 'RC_A0', 4: 'RC_RX', 5: '+3V3'},
              'Package_TO_SOT_SMD:SOT-23-5', 'C34731')
U_CMP2 = Part(ref('U'), 'Comparator:LMV331', 'LMV331', {1: 'RC_A1', 2: 'GND', 3: 'RC_B0', 4: 'RC_RX', 5: '+3V3'},
              'Package_TO_SOT_SMD:SOT-23-5', 'C34731')
C_CMP1 = C('100n', '+3V3', 'GND')
C_CMP2 = C('100n', '+3V3', 'GND')
R_RCPU = R('2k2', '+3V3', 'RC_RX')

blatt_railcom = Sheet('RailCom', 'railcom.kicad_sch', 4, [
    Block('Teiler + Klemmung Seite DRV (OUT1)', 20, 30, 180, RC_A0 + RC_A1),
    Block('Teiler + Klemmung Seite Gleis (TRK_A)', 210, 30, 180, RC_B0 + RC_B1),
    Block('Fenster-Komparator (Open-Collector, wired-OR) → UART1 RX (GPIO10)', 20, 110, 370,
          [U_CMP1, U_CMP2, C_CMP1, C_CMP2, R_RCPU]),
], notes=[(20, 175, 'Messprinzip: Im Cutout schließt der DRV8874 das Gleis über die Low-Side-FETs kurz (OUT1 ≈ OUT2 ≈ 0 V).\n'
                    'Der RailCom-Strom des Decoders (0-Bit: ca. 30 mA) fließt durch 10 Ω zwischen OUT1 und TRK_A (bis 0,3 V).\n'
                    'Im Fahrbetrieb übernehmen die Schottky-Dioden den Strom (ca. 0,9 V Abfall).\n'
                    'Teiler 47k/220k: U = 0,82 · U_Gleis + 0,58 V; Teiler 47k/180k: + 0,68 V → Schwelle ≈ 0,10 V / 0,81 / 10 Ω ≈ 12 mA.\n'
                    'U5: Strom OUT1 → TRK_A; U6: Strom TRK_A → OUT1 (Lage des Decoders beliebig).\n'
                    'Ausgang LOW = Strom = 0-Bit (UART-Startbit). Außerhalb des Cutouts ignoriert die Firmware RC_RX.\n'
                    'BAT54S klemmen die Komparatoreingänge auf 0…3,3 V (im Fahrbetrieb liegen bis 18 V am Teiler).')])

# ================================================================== Blatt 4: Steuerung
U_TD = Part(ref('U'), 'traeger:T-Display-S3', 'LilyGO T-Display S3',
            {1: None, 2: 'GND', 3: 'GND', 4: None, 5: 'ENC_A', 6: 'ENC_B', 7: 'UPDI_TX', 8: 'UPDI_3V3',
             9: 'I2C_SDA', 10: 'I2C_SCL', 11: 'GND', 12: 'GND',
             13: '+5V_TD', 14: 'GND', 15: None, 16: None, 17: 'DCC_PH', 18: 'DCC_EN', 19: 'DRV_nFAULT',
             20: 'RC_RX', 21: 'GPIO3', 22: 'ENC_SW', 23: 'I_SENSE', 24: None},
            'traeger:T-Display-S3_Buchsenleisten', '', mpn='2 × Buchsenleiste 1×12, RM 2,54', note='THT')
R_SCL = R('4k7', '+3V3', 'I2C_SCL')
R_SDA = R('4k7', '+3V3', 'I2C_SDA')
J_QW = Part(ref('J'), 'Connector_Generic:Conn_01x04', 'Qwiic', {1: 'GND', 2: '+3V3', 3: 'I2C_SDA', 4: 'I2C_SCL'},
            'Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', 'C160404')

U_EXP = Part(ref('U'), 'Interface_Expansion:TCA9555PWR', 'TCA9555PWR',
             {1: None, 2: 'GND', 3: 'GND', 21: 'GND', 22: 'I2C_SCL', 23: 'I2C_SDA', 24: '+3V3', 12: 'GND',
              4: 'DRV_nSLEEP', 5: 'REL_ROLLEN', 6: 'LED_GLEIS', 7: 'LED_FEHLER', 8: 'VTGT_EN_N',
              9: None, 10: None, 11: None,
              13: 'TLED1_O', 14: 'TLED2_O', 15: 'TLED3_O', 16: 'TLED4_O', 17: 'EXP_P14', 18: 'EXP_P15',
              19: 'EXP_P16', 20: 'EXP_P17'},
             'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm', 'C465732')
C_EXP = C('100n', '+3V3', 'GND')
J_RES = Part(ref('J'), 'Connector_Generic:Conn_01x05', 'Reserve P14–P17', {1: 'EXP_P14', 2: 'EXP_P15', 3: 'EXP_P16',
                                                                         4: 'EXP_P17', 5: 'GND'},
             'Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical', '', dnp=True, in_bom=False, note='THT, unbestückt')

R_LG = R('470R', 'LED_GLEIS', 'LEDG_A')
D_LG = LED('gelb Gleis', 'LEDG_A', 'GND', 'C2296')
R_LF = R('680R', '+3V3', 'LEDF_A')
D_LF = LED('rot Fehler', 'LEDF_A', 'LEDF_K', 'C84256')
D_OR = Part(ref('D'), 'Diode:BAT54A', 'BAT54A', {3: 'LEDF_K', 1: 'DRV_nFAULT', 2: 'LED_FEHLER'}, SOT23, 'C130910')

ENC = []
for sig, num in (('ENC_A', 1), ('ENC_B', 3), ('ENC_SW', 4)):
    ENC += [R('10k', '+3V3', sig + '_R'), R('1k', sig + '_R', sig), C('10n', sig, 'GND')]
J_ENC = Part(ref('J'), 'Connector_Generic:Conn_01x05', 'Encoder', {1: 'ENC_A_R', 2: 'GND', 3: 'ENC_B_R', 4: 'ENC_SW_R',
                                                                   5: '+3V3'},
             'Connector_JST:JST_PH_B5B-PH-K_1x05_P2.00mm_Vertical', 'C157993', mpn='B5B-PH-K-S', note='THT')

R_UTX = R('4k7', 'UPDI_TX', 'UPDI_3V3')
JP_UPDI = Part(ref('JP'), 'Jumper:SolderJumper_2_Bridged', 'UPDI direkt', {1: 'UPDI_3V3', 2: 'UPDI_T'},
               'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm', '', in_bom=False,
               note='für 5-V-Ziele auftrennen und Pegelwandler bestücken')
Q_LS = Part(ref('Q'), 'Transistor_FET:BSS138', 'BSS138', {1: '+3V3', 2: 'UPDI_3V3', 3: 'UPDI_T'}, SOT23, 'C52895',
            dnp=True)
R_LS1 = R('4k7', '+3V3', 'UPDI_3V3', dnp=True)
R_LS2 = R('4k7', 'VCC_TGT', 'UPDI_T', dnp=True)
Q_VT = Part(ref('Q'), 'Transistor_FET:AO3401A', 'AO3401A', {1: 'VTGT_EN_N', 2: '+3V3', 3: 'VTGT_SW'}, SOT23, 'C15127')
R_VTG = R('100k', '+3V3', 'VTGT_EN_N')
R_VTS = R('10R', 'VTGT_SW', 'VCC_TGT', lcsc='C22859')
J_UPDI = Part(ref('J'), 'Connector_Generic:Conn_01x03', 'UPDI', {1: 'UPDI_T', 2: 'GND', 3: 'VCC_TGT'},
              'Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal', 'C157929', mpn='S3B-PH-K-S', note='THT')

TL = [R('270R', f'TLED{i}_O', f'TL{i}') for i in range(1, 5)]
J_FL = Part(ref('J'), 'Connector_Generic:Conn_01x10', 'Flash-Halterung',
            {1: 'PROG_A', 2: 'PROG_B', 3: 'UPDI_T', 4: 'GND', 5: 'VCC_TGT', 6: 'TL1', 7: 'TL2', 8: 'TL3', 9: 'TL4',
             10: 'GND'},
            'Connector_JST:JST_XH_S10B-XH-A-1_1x10_P2.50mm_Horizontal', 'C491718', mpn='S10B-XH-A-1', note='THT')

TPS = [TPt('GPIO3'), TPt('GND'), TPt('+3V3'), TPt('+5V'), TPt('VM'), TPt('I_SENSE'), TPt('DRV_IPROPI'),
       TPt('DRV_VREF'), TPt('DCC_PH'), TPt('DCC_EN'), TPt('RC_RX'), TPt('UPDI_T')]

blatt_steuerung = Sheet('Steuerung', 'steuerung.kicad_sch', 5, [
    Block('T-Display S3 (ESP32-S3) auf 2 × 12 Buchsenleisten', 20, 30, 140, [U_TD]),
    Block('I2C (SCL = GPIO43, SDA = GPIO44) und Qwiic', 170, 30, 90, [R_SCL, R_SDA, J_QW]),
    Block('I2C-Expander TCA9555 (0x20)', 270, 30, 140, [U_EXP, C_EXP, J_RES]),
    Block('Status-LEDs (rot: nFAULT oder Expander, ODER über BAT54A)', 170, 100, 120, [R_LG, D_LG, R_LF, D_LF, D_OR]),
    Block('Drehencoder (im Deckel), Pull-up + RC-Entprellung', 20, 125, 140, ENC + [J_ENC]),
    Block('UPDI (SerialUPDI: TX über 4,7 k), Pegelwandler-Footprint unbestückt, Zielspannung schaltbar', 170, 150, 240,
          [R_UTX, JP_UPDI, Q_LS, R_LS1, R_LS2, Q_VT, R_VTG, R_VTS, J_UPDI]),
    Block('Flash-Halterung (JST-XH 10) mit Test-LEDs', 20, 205, 150, TL + [J_FL]),
    Block('Testpunkte', 20, 255, 270, TPS),
], notes=[(330, 130, 'Expander-Belegung:\nP00 nSLEEP DRV8874 (Pull-down → aus)\nP01 Relais (1 = Rollen)\n'
                     'P02 LED gelb\nP03 LED rot (LOW = an, entkoppelt über BAT54A)\nP04 Zielspannung 3,3 V (LOW = ein)\n'
                     'P05–P07 frei\nP10–P13 Test-LEDs 1–4\nP14–P17 Reserve (J, unbestückt)'),
          (330, 178, 'GPIO3 = Strapping-Pin: nur Testpunkt.\nGPIO15 (LCD-Power) intern, Firmware setzt HIGH.')])

BLAETTER = [blatt_versorgung, blatt_endstufe, blatt_railcom, blatt_steuerung]

H = [Part(f'H{i}', 'Mechanical:MountingHole', 'M3', {}, 'MountingHole:MountingHole_3.2mm_M3', '', in_bom=False)
     for i in range(1, 5)]
ROOT_BLOCKS = [Block('Montagelöcher M3', 30, 100, 120, H)]
ROOT_NOTES = [(30, 140,
               'Trägerplatine für LilyGO T-Display S3 – Lok-Teststand / Programmierpult\n'
               'Eingang 15–18 V DC · DCC-Endstufe DRV8874 · RailCom-Detektor · UPDI · Encoder · Qwiic\n'
               'Pinbelegung: teststand/docs/prototyp_tdisplay_s3.md · Konzept: hardware/traeger_tdisplay/README.md\n'
               'Schaltplan wird aus tools/schaltung.py erzeugt (python gen.py) – Änderungen dort vornehmen.\n'
               'THT-Teile (Klemmen, DC-Buchse, JST, Buchsenleisten) werden selbst gelötet, nicht in der JLCPCB-BOM.')]
