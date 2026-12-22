"""Legt die Platine des Wagendecoders an (Kontur, Passlöcher, Testpads, Platzierung).

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\platine.py [--neu]

- Bauteile und Netze kommen aus der Schaltplan-Netzliste (kicad-cli); jeder Footprint bekommt den
  Symbolpfad, „Platine aus Schaltplan aktualisieren“ (F8) passt also später.
- Ohne --neu bleibt eine vorhandene .kicad_pcb unangetastet (Schutz für Handarbeit am Layout).
- Koordinaten in mm ab der linken OBEREN Platinenecke (KiCad: y nach unten).
  wagendecoder_mass.scad zählt y von unten: y_scad = B - y_kicad (alle Testpads liegen auf y = 4, also gleich).
- Maße von Passlöchern und Testpads müssen zu ../../wagendecoder_mass.scad passen (prüft pruefe_mass.py).
"""
import os
import subprocess
import sys
import tempfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
from sexpr import find, findall, parse  # noqa: E402

PROJEKT = 'wagendecoder'
OUT = os.path.normpath(os.path.join(HIER, '..'))
PCB = os.path.join(OUT, PROJEKT + '.kicad_pcb')

# ------------------------------------------------------------------ Maße
L, B = 50.0, 8.0            # Länge (x) × Breite (y)
DICKE = 0.8
ECKE = 0.5                  # Eckradius
OX, OY = 100.0, 100.0       # Lage auf dem Blatt
ZONE = (15.0, 43.0)         # Bauteilzone Oberseite (Flash-Halterung: Deckel drückt außerhalb)
MAX_H = 1.8                 # Bauteilhöhe in der Zone (wagendecoder_mass.scad: bauteile_gegenseite)
STEGE = (14.1, 44.5)        # Panel-Stege (Mousebites) an beiden Längskanten, Mitte x
STEG_B = 2.0                # Stegbreite
STEG_SPERRE = 0.4           # dort keine Leiterbahnen/Vias bis so weit von der Kante (Bohrung 0,15 + 0,2 Abstand)

# Passlöcher und Testpads (Unterseite) – gleiche Werte wie wagendecoder_mass.scad
PASSLOECHER = {'H1': (2.5, 4.0), 'H2': (47.5, 4.0)}
TESTPADS = {'TP1': (5.5, 4.0),      # Gleis A
            'TP3': (8.5, 4.0),      # UPDI
            'TP4': (11.04, 4.0),    # GND
            'TP5': (13.58, 4.0),    # VCC (+3V3)
            'TP2': (44.5, 4.0)}     # Gleis B

# ------------------------------------------------------------------ Platzierung Oberseite
# ref: (x, y, Drehung). Lötpads links: obere Reihe Versorgung, untere Reihe Ausgänge.
SP = (4.8, 7.3, 9.8, 12.3)
PLATZ = {
    # Lötpads (Litzen)
    'J1': (SP[0], 1.5, 0), 'J3': (SP[1], 1.5, 0), 'J4': (SP[2], 1.5, 0), 'J5': (SP[3], 1.5, 0),   # GlA VS GND V+
    'J9': (SP[0], 6.5, 0), 'J8': (SP[1], 6.5, 0), 'J7': (SP[2], 6.5, 0), 'J6': (SP[3], 6.5, 0),   # A4 A3 A2 A1
    'J2': (44.8, 4.0, 0),                                                                           # GlB
    # Ausgänge: 2 × NX3008NBKS, Gate-Pulldowns
    'Q2': (16.3, 2.0, 90), 'Q3': (16.3, 6.0, 90),
    'R9': (18.3, 1.05, 90), 'R10': (18.3, 3.0, 90), 'R11': (18.3, 5.0, 90), 'R12': (18.3, 6.95, 90),
    # MCU, UPDI-Widerstand, Abblockkondensator
    'U2': (21.45, 4.0, 90), 'R1': (21.45, 0.85, 0), 'C3': (21.45, 7.15, 0),
    # DCC-Teiler, ACK-Pulldown, Messteiler
    'R4': (24.15, 1.05, 90), 'R8': (24.15, 3.0, 90), 'R2': (24.15, 5.0, 90), 'R3': (24.15, 6.95, 90),
    # ACK-Last
    'Q1': (26.9, 2.0, 0), 'R6': (26.9, 5.0, 0), 'R7': (26.9, 7.0, 0),
    'R5': (29.4, 1.05, 90), 'C1': (29.4, 5.0, 90), 'C2': (29.4, 6.95, 90),
    # 3,3 V
    'U1': (33.0, 4.0, 0), 'D5': (36.6, 2.0, 90),
    # Gleichrichter
    'D1': (39.9, 2.0, 90), 'D2': (41.95, 2.0, 90), 'D3': (39.9, 6.0, 90), 'D4': (41.95, 6.0, 90),
}


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


# ------------------------------------------------------------------ Netzliste
def netzliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJEKT + '_pcb.net')
    subprocess.run([kicad_cli(), 'sch', 'export', 'netlist', '-o', tmp, os.path.join(OUT, PROJEKT + '.kicad_sch')],
                   check=True, capture_output=True)
    root = parse(open(tmp, encoding='utf-8').read())[0]
    teile = {}
    for c in findall(find(root, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        props = {find(p, 'name')[1]: (find(p, 'value') or [None, ''])[1] for p in findall(c, 'property')}
        sp = find(find(c, 'sheetpath'), 'tstamps')[1]
        felder = {find(fl, 'name')[1]: fl[-1]
                  for fl in findall(find(c, 'fields') or ['fields'], 'field')}
        teile[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1],
                          pfad=sp + find(c, 'tstamps')[1], dnp='dnp' in props,
                          nicht_bom='exclude_from_bom' in props,
                          felder={k: (v if isinstance(v, str) else '') for k, v in felder.items()
                                  if k in ('LCSC', 'MPN', 'Description')})
    netze = {}
    for n in findall(find(root, 'nets'), 'net'):
        name = find(n, 'name')[1].lstrip('/')
        for node in findall(n, 'node'):
            netze[(find(node, 'ref')[1], find(node, 'pin')[1])] = name
    return teile, netze


def lade_fp(fpid):
    lib, name = fpid.split(':', 1)
    pfad = (os.path.join(OUT, 'lib', 'wagen.pretty') if lib == 'wagen'
            else os.path.join(kicad_share(), 'footprints', lib + '.pretty'))
    fp = pcbnew.FootprintLoad(pfad, name)
    if fp is None:
        raise SystemExit(f'Footprint {fpid} nicht gefunden')
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


# ------------------------------------------------------------------ Kontur und Texte
def linie(board, a, b, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(mm(*a))
    s.SetEnd(mm(*b))
    s.SetLayer(layer)
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)


def bogen(board, mitte, start, winkel):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(mm(*mitte))
    s.SetStart(mm(*start))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(winkel, pcbnew.DEGREES_T))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(pcbnew.FromMM(0.1))
    board.Add(s)


def kontur(board):
    r = ECKE
    linie(board, (r, 0), (L - r, 0))
    bogen(board, (L - r, r), (L - r, 0), 90)
    linie(board, (L, r), (L, B - r))
    bogen(board, (L - r, B - r), (L, B - r), 90)
    linie(board, (L - r, B), (r, B))
    bogen(board, (r, B - r), (r, B), 90)
    linie(board, (0, B - r), (0, r))
    bogen(board, (r, r), (0, r), 90)


def text(board, x, y, t, layer=pcbnew.F_SilkS, h=0.8, spiegeln=False):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t)
    s.SetPosition(mm(x, y))
    s.SetLayer(layer)
    s.SetTextSize(pcbnew.VECTOR2I_MM(h, h))
    s.SetTextThickness(pcbnew.FromMM(0.13))
    s.SetMirrored(spiegeln)
    board.Add(s)


def zonenrahmen(board):
    """Bauteilzone als Hilfslinie (User.Drawings)."""
    x0, x1 = ZONE
    for a, b in (((x0, 0), (x0, B)), ((x1, 0), (x1, B))):
        linie(board, a, b, pcbnew.Dwgs_User, 0.05)


def beschriftung(board):
    """Lötpads oben beschriften (zwischen den beiden Reihen), Testpads unten."""
    for x, t in zip(SP, ('GlA', 'VS', 'GND', 'V+')):
        text(board, x, 3.25, t)
    for x, t in zip(SP, ('A4', 'A3', 'A2', 'A1')):
        text(board, x, 4.85, t)
    text(board, 44.8, 1.4, 'GlB')
    for ref, t in (('TP1', 'GlA'), ('TP3', 'UPDI'), ('TP4', 'GND'), ('TP5', 'VCC'), ('TP2', 'GlB')):
        x, y = TESTPADS[ref]
        text(board, x, 6.3 if ref != 'TP4' else 1.7, t, pcbnew.B_SilkS, spiegeln=True)
    text(board, 29.0, 4.0, 'Wagendecoder Rev 1', pcbnew.B_SilkS, 0.8, spiegeln=True)


# ------------------------------------------------------------------ Aufbau
def baue():
    teile, netze = netzliste()
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(DICKE))
    board.SetCopperLayerCount(2)

    netinfo = {}
    for name in sorted(set(netze.values())):
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netinfo[name] = n

    kontur(board)
    zonenrahmen(board)
    beschriftung(board)

    fehlt, ablage = [], 0
    for ref in sorted(teile, key=lambda r: (r.rstrip('0123456789'), int('0' + r[len(r.rstrip('0123456789')):]))):
        t = teile[ref]
        fp = lade_fp(t['fp'])
        fp.SetReference(ref)
        fp.SetValue(t['value'])
        fp.SetPath(pcbnew.KIID_PATH(t['pfad']))
        if t['nicht_bom']:
            fp.SetExcludedFromBOM(True)
        for k, v in t['felder'].items():
            if v or fp.HasField(k):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)
        board.Add(fp)
        for pad in fp.Pads():
            name = netze.get((ref, pad.GetNumber()))
            if name:
                pad.SetNet(netinfo[name])
        unten = ref in TESTPADS
        if ref in PASSLOECHER:
            x, y, rot = *PASSLOECHER[ref], 0
        elif unten:
            x, y, rot = *TESTPADS[ref], 0
        elif ref in PLATZ:
            x, y, rot = PLATZ[ref]
        else:
            fehlt.append(ref)
            x, y, rot = L + 3 + (ablage % 5) * 4, (ablage // 5) * 4, 0
            ablage += 1
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        if unten:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        # keine Referenzen auf dem Bestückungsdruck: bei 0402 nicht lesbar (Lageplan: docs/layout_oben.png)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)

    pcbnew.SaveBoard(PCB, board)
    return fehlt


# ------------------------------------------------------------------ Prüfungen
def pruefe(board):
    """Courtyard-Überlappungen, Teile außerhalb der Bauteilzone bzw. der Platine."""
    meldungen = []
    boxen = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        lage = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
        cy = fp.GetCourtyard(lage)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
        boxen[ref] = (bb, fp.IsFlipped())
        x0, x1 = pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetRight()) - OX
        y0, y1 = pcbnew.ToMM(bb.GetTop()) - OY, pcbnew.ToMM(bb.GetBottom()) - OY
        if x0 < -0.01 or x1 > L + 0.01 or y0 < -0.01 or y1 > B + 0.01:
            meldungen.append(f'RAND  {ref} Courtyard außerhalb der Platine ({x0:.2f}…{x1:.2f} / {y0:.2f}…{y1:.2f})')
        bestueckt = not ref.startswith(('J', 'TP', 'H'))
        if bestueckt and (x0 < ZONE[0] - 0.01 or x1 > ZONE[1] + 0.01):
            meldungen.append(f'ZONE  {ref} außerhalb der Bauteilzone {ZONE[0]}–{ZONE[1]} mm ({x0:.2f}…{x1:.2f})')
    refs = sorted(boxen)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            (ba, fa), (bb, fb) = boxen[a], boxen[b]
            if fa != fb and not (a.startswith('H') or b.startswith('H')):
                continue
            ov = min(ba.GetRight(), bb.GetRight()) - max(ba.GetLeft(), bb.GetLeft())
            oh = min(ba.GetBottom(), bb.GetBottom()) - max(ba.GetTop(), bb.GetTop())
            if ov > pcbnew.FromMM(0.02) and oh > pcbnew.FromMM(0.02):
                meldungen.append(f'ÜBERL {a} ↔ {b} ({pcbnew.ToMM(ov):.2f} × {pcbnew.ToMM(oh):.2f} mm)')
    return meldungen


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if os.path.exists(PCB) and '--neu' not in sys.argv:
        raise SystemExit(f'{os.path.basename(PCB)} existiert schon – mit --neu überschreiben (Handarbeit geht verloren).')
    fehlt = baue()
    board = pcbnew.LoadBoard(PCB)
    if fehlt:
        print('NICHT PLATZIERT (neben der Platine abgelegt):', ' '.join(fehlt))
    m = pruefe(board)
    for z in m:
        print(z)
    print(f'{len(board.GetFootprints())} Footprints, {len(m)} Meldungen – gespeichert: {PCB}')


if __name__ == '__main__':
    main()
