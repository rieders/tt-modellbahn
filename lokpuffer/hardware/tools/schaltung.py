"""Schaltung des Lokpuffers für Döhler & Haass-Decoder – einzige Quelle für Bauteile und Netze.

Aufruf (aus diesem Ordner):  python gen.py
Konzept und Rechnung: ../../README.md

Anschluss am Decoder NUR an VS (+) und GND (–). Nie an Gleis- oder Motoranschlüsse.
"""
from kicad_gen import Block, Part, Sheet

# ------------------------------------------------------------------ Footprints
# Unbestückt bestellt, von Hand gelötet: Footprints mit verlängerten Pads. KiCad-HandSolder-Varianten,
# wo es sie gibt; SOD-123 und Drossel als eigene Kopien mit +0,4 mm je Pad (tools/footprints.py).
R0603 = 'Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder'
R2512 = 'Resistor_SMD:R_2512_6332Metric_Pad1.40x3.35mm_HandSolder'
C0603 = 'Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder'
C7343 = 'Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V_HandSolder'   # POSCAP TQC Größe D2: 7,3 × 4,3 × 1,9 mm
SOD123 = 'lokpuffer:D_SOD-123_Hand'
SOT23 = 'Package_TO_SOT_SMD:SOT-23_Handsoldering'
L4030 = 'lokpuffer:L_Sunlord_SWPA4030S_Hand'
PAD = 'TestPoint:TestPoint_Pad_2.0x2.0mm'                  # Lötpad für Litze, 2 × 2 mm

# ------------------------------------------------------------------ Gemeinsame Bauteile (Lokpuffer + Wagendecoder)
# Über die JLCPCB-Teile-API geprüft (pruefe.py --lcsc). Liste auch in ../../README.md und wagendecoder/README.md.
LCSC = {
    'POSCAP': 'C427756',     # Panasonic 20TQC100MD2, Polymer-Tantal 100 µF / 20 V, 7343-20 (Größe D2, 1,9 mm)
    'L22u': 'C83472',        # Sunlord SWPA4030S220MT, 22 µH, 1,3 A, 0,29 Ω, 4 × 4 × 3 mm
    'R100_2512': 'C35218',   # 100 Ω 1 W 2512, 1 %
    'BC817': 'C52801',       # Nexperia BC817-40,215, NPN 45 V / 500 mA
    'Z13': 'C173428',        # BZT52C13, 12,35–13,65 V, SOD-123 (VCAP max. ca. 13,5 V, 20-V-POSCAPs)
    'B5819W': 'C8598',       # Schottky 1 A / 40 V, SOD-123 (Basic, auch auf der Trägerplatine)
    '10k': 'C25804',         # 0603 (Basic)
    '100n': 'C14663',        # 0603 X7R 50 V (Basic)
}

_n = {}


def ref(prefix):
    _n[prefix] = _n.get(prefix, 0) + 1
    return f'{prefix}{_n[prefix]}'


def pad(net, wert):
    return Part(ref('J'), 'Connector:TestPoint', wert, {1: net}, PAD, in_bom=False)


def poscap(dnp=False):
    return Part(ref('C'), 'Device:C_Polarized', '100µ/20V', {1: 'VCAP', 2: 'GND'}, C7343, LCSC['POSCAP'],
                dnp=dnp, mpn='20TQC100MD2')


# ------------------------------------------------------------------ Anschluss
J_VS = pad('VS', 'VS (+) Decoder')
J_GND = pad('GND', 'GND (–) Decoder')

# ------------------------------------------------------------------ Entkopplung + Ladestrombegrenzung
L1 = Part(ref('L'), 'Device:L', '22µH', {1: 'VS', 2: 'VS_L'}, L4030, LCSC['L22u'], mpn='SWPA4030S220MT')
R_LADE = Part(ref('R'), 'Device:R', '100R 1W', {1: 'VS_L', 2: 'Q_C'}, R2512, LCSC['R100_2512'],
              note='Ladestrom max. ca. 160 mA')
D_ENT = Part(ref('D'), 'Device:D_Schottky', 'B5819W', {1: 'VS_L', 2: 'VCAP'}, SOD123, LCSC['B5819W'],
             note='Entladediode: Puffer → Decoder')

# ------------------------------------------------------------------ Spannungsbegrenzung (Emitterfolger)
Q1 = Part(ref('Q'), 'Transistor_BJT:BC817', 'BC817-40', {1: 'Q_B', 2: 'VCAP', 3: 'Q_C'}, SOT23, LCSC['BC817'])
R_B = Part(ref('R'), 'Device:R', '10k', {1: 'VS_L', 2: 'Q_B'}, R0603, LCSC['10k'])
D_Z = Part(ref('D'), 'Device:D_Zener', 'BZT52C13', {1: 'Q_B', 2: 'GND'}, SOD123, LCSC['Z13'])
C_B = Part(ref('C'), 'Device:C', '100n', {1: 'Q_B', 2: 'GND'}, C0603, LCSC['100n'])

# ------------------------------------------------------------------ Kondensatoren
C_PUF = [poscap() for _ in range(4)]           # Variante a: 4 Plätze, durch Trennlinien auf 3/2/1 kürzbar

blatt = Sheet('Puffer', 'puffer.kicad_sch', 2, [
    Block('Anschluss am Decoder (nur VS und GND)', 20, 40, 100, [J_VS, J_GND]),
    Block('Entkopplung und Ladestrombegrenzung', 130, 40, 150, [L1, R_LADE, D_ENT]),
    Block('Spannungsbegrenzung ca. 12,3 V (warm max. ca. 13,5 V)', 130, 110, 150, [Q1, R_B, D_Z, C_B]),
    Block('Pufferkondensatoren Polymer-Tantal 4 × 100 µF / 20 V (kürzbar)', 20, 175, 200, C_PUF),
    Block('Power-Flag (ERC)', 300, 40, 60, [Part('#FLG01', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'GND'}, in_bom=False)]),
], notes=[(20, 240,
           'Laden: VS → L1 → R1 (100 Ω) → Q1 (Emitterfolger) → VCAP. Q1 begrenzt VCAP auf U_Z − U_BE ≈ 12,3 V\n'
           '(D2 BZT52C13: 12,35–13,65 V → VCAP 11,7–13,1 V, warm bis ca. 13,5 V). Liegt VS darüber, sperrt D1: der Puffer liefert nichts\n'
           'zum ACK-Impuls oder in die Asymmetrie-Messung. Erst wenn VS unter VCAP − 0,4 V fällt, speist D1 den Decoder.\n'
           'L1 entkoppelt die Kondensatoren für schnelle Vorgänge (DCC-Flanken, Motor-PWM, ABC-Erkennung).\n'
           'Rev A, Variante a: 4 Kondensatorplätze, an den Trennlinien auf 3, 2 oder 1 Kondensator kürzbar.\n'
           'PFLICHT, von Hand nachlöten (Rev A ohne Platz dafür): R3 10 k von VCAP nach GND. Ohne R3 lädt der Sperrstrom\n'
           'von D1 die Kondensatoren über die Begrenzung hinaus. Einbau: docs/aufbau.md. Ab Rev B auf der Platine.')])

BLAETTER = [blatt]
ROOT_BLOCKS = []
ROOT_NOTES = [(30, 100,
               'Lokpuffer für Döhler & Haass-Decoder (Spur TT)\n'
               'Anschluss NUR an VS (+) und GND (–) des Decoders – nie an Gleis- oder Motoranschlüsse.\n'
               'Vorbild: D&H SP16A (Drossel, Ladestrombegrenzung mit Entladediode, Spannungsbegrenzung).\n'
               'Schaltplan wird aus tools/schaltung.py erzeugt (python gen.py) – Änderungen dort vornehmen.\n'
               'Bauteile gemeinsam mit dem Wagendecoder (eine JLCPCB-Bestellung).')]
