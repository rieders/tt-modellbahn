"""Legt die Platine des Lokpuffers an (Kontur, Platzierung, Trennlinien).

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\platine.py [--neu]

- Bauteile und Netze kommen aus der Schaltplan-Netzliste (kicad-cli); jeder Footprint bekommt den Symbolpfad.
- Ohne --neu bleibt eine vorhandene .kicad_pcb unangetastet.
- Koordinaten in mm ab der linken oberen Platinenecke (KiCad: y nach unten).
- Oben: Lötpads VS/GND, Drossel, vier Polymer-Tantal-Kondensatoren in Längsrichtung (Pluspol links).
  Unten: Begrenzungsstufe (R1, Q1, D1, D2, R2, C1) unter Drossel und erstem Kondensator.
  Zwischen den Kondensatoren Trennlinien: dort darf kein Bauteil (auch unten) die Linie kreuzen.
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

PROJEKT = 'lokpuffer'
OUT = os.path.normpath(os.path.join(HIER, '..'))
PCB = os.path.join(OUT, PROJEKT + '.kicad_pcb')

# ------------------------------------------------------------------ Maße
DICKE = 0.8
ECKE = 0.5
OX, OY = 100.0, 100.0
B = 6.5                     # Breite: Kondensator 4,3 mm + Ränder
X_C = 14.0                  # Mitte erster Kondensator (C2)
TEIL_C = 9.8                # Abstand der Kondensatoren (Pads 8,66 mm + 1,14 mm Trennfuge)
N_C = 4
L = round(X_C + (N_C - 1) * TEIL_C + 4.6 + 0.5, 2)     # 48,5 mm
TRENN = [X_C + (i + 0.5) * TEIL_C for i in range(N_C - 1)]   # Trennlinien zwischen den Kondensatoren
STEGE = (X_C + TEIL_C, X_C + 3 * TEIL_C)      # Panel-Stege mittig unter C3 und C5 (dort nur Leiterbahnen)
STEG_B = 2.0
STEG_SPERRE = 0.4
YM = B / 2

# ref: (x, y, Drehung)
OBEN = {
    'J1': (2.35, 1.6, 0), 'J2': (2.35, 4.9, 0),          # Litzen: VS (+) oben, GND (–) unten
    'L1': (6.65, YM, 0),
    **{f'C{i + 2}': (X_C + i * TEIL_C, YM, 0) for i in range(N_C)},
}
UNTEN = {                                                # Unterseite (gespiegelt), y wie von oben gesehen
    'D1': (4.2, 1.3, 0), 'D2': (9.85, 1.3, 0), 'R2': (14.45, 1.3, 0),
    'R1': (6.0, 4.5, 0), 'Q1': (12.85, 4.7, 0), 'C1': (16.45, 4.55, 90),
}
PLATZ = {**OBEN, **UNTEN}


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
    pfad = (os.path.join(OUT, 'lib', 'lokpuffer.pretty') if lib == 'lokpuffer'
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


def gestrichelt(board, x, layer, strich=0.5, luecke=0.35):
    y = 0.2
    while y < B - 0.2:
        linie(board, (x, y), (x, min(y + strich, B - 0.2)), layer, 0.12)
        y += strich + luecke


def beschriftung(board):
    """Polarität neben den Lötpads, Trennlinien oben und unten, Typ unten."""
    text(board, 0.6, 1.6, '+')
    text(board, 0.6, 4.9, '–')
    for i, x in enumerate(TRENN):
        gestrichelt(board, x, pcbnew.F_SilkS)
        gestrichelt(board, x, pcbnew.B_SilkS)
        text(board, x - 1.3, YM, f'{i + 1}×', pcbnew.B_SilkS, spiegeln=True)
    text(board, X_C + TEIL_C, 1.4, 'Lokpuffer A', pcbnew.B_SilkS, spiegeln=True)
    text(board, X_C + TEIL_C, 5.1, 'nur VS / GND', pcbnew.B_SilkS, spiegeln=True)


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
        unten = ref in UNTEN
        if ref in PLATZ:
            x, y, rot = PLATZ[ref]
        else:
            fehlt.append(ref)
            x, y, rot = L + 3 + (ablage % 5) * 4, (ablage // 5) * 4, 0
            ablage += 1
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        if unten:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        # keine Referenzen auf dem Bestückungsdruck: kein Platz (Lageplan: docs/layout_*.png, docs/aufbau.md)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)

    pcbnew.SaveBoard(PCB, board)
    return fehlt


# ------------------------------------------------------------------ Prüfungen
def pruefe(board):
    """Courtyard-Überlappungen (je Seite), Teile außerhalb der Platine, Teile über einer Trennlinie."""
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
        for t in TRENN:
            if x0 < t < x1:
                meldungen.append(f'TRENN {ref} reicht an die Trennlinie x = {t:.2f} ({x0:.2f}…{x1:.2f})')
    refs = sorted(boxen)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            (ba, fa), (bb, fb) = boxen[a], boxen[b]
            if fa != fb:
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
