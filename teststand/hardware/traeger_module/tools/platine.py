"""Legt die Platine der Trägerplatine Rev M (Module) an (Kontur, Befestigung, Grobplatzierung).

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools\\platine.py [--neu]

- Bauteile und Netze kommen aus der Schaltplan-Netzliste (kicad-cli), jeder Footprint
  bekommt den Symbolpfad, d. h. „Platine aus Schaltplan aktualisieren“ (F8) passt später.
- Ohne --neu bleibt eine vorhandene .kicad_pcb unangetastet (Schutz für Handarbeit am Layout).
- Platzierung: Tabelle PLATZ unten. Koordinaten in mm ab linker hinterer Ecke der Platine,
  x nach rechts, y nach vorn (zur Bedienerseite). Hinterkante y = 0 (Rückwand mit Buchsen).
"""
import math
import os
import subprocess
import sys
import tempfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
from sexpr import find, findall, parse  # noqa: E402

PROJEKT = 'traeger_module'
OUT = os.path.normpath(os.path.join(HIER, '..'))
PCB = os.path.join(OUT, PROJEKT + '.kicad_pcb')

# ------------------------------------------------------------------ Maße
B, T = 100.0, 72.0          # Platine Breite (x) × Tiefe (y)
ECKE = 2.0                  # Eckradius
OX, OY = 100.0, 100.0       # Lage auf dem Blatt
LOCH = 4.0                  # Abstand M3-Löcher vom Rand

# T-Display: USB-Kante 0,5 mm vor der linken Platinenkante, Mitte 13,5 mm vor der Vorderkante
TD_USB_X = 0.5
TD_MITTE_Y = T - 13.5
TD_LAENGE = 61.05
TD_BREITE = 25.51
HEADER_H = 8.5              # Buchsenleiste HX PM2.54-1x12P ZC (Standard 8,5 mm)
TD_UNTEN = 3.5              # Bauteile auf der T-Display-Rückseite
MAX_H_UNTER_TD = HEADER_H - TD_UNTEN - 1.5   # 3,5 mm mit 1,5 mm Luft

# ------------------------------------------------------------------ Platzierung
# ref: (x, y, Drehung in Grad)
P1_X = TD_USB_X + 24.00                 # Pin 1 beider Leisten
P1_Y = TD_MITTE_Y - 22.86 / 2           # Reihe P1 (hinten), P2 vorn
PLATZ = {
    # --- Eingang links hinten: DC-Buchse (Öffnung zur Rückwand), PTC, Verpolschutz -----------
    'J1': (13.5, 0.0, 0),
    'Q1': (22.5, 6.0, 0),       # IRF4905 stehend, Lasche nach hinten
    'D1': (30.62, 9.5, 180),    # Z 15 V: Kathode an Source (V_IN), Anode an Gate
    'F1': (22.0, 13.5, 0),
    'R1': (20.0, 17.5, 0),      # Gate → GND
    # --- INA219 (Leiste vorn, VIN+/VIN− rechts), Pololu rechts hinten, Gleisklemme -------------
    'A1': (40.0, 18.5, 0),
    'A2': (77.0, 3.0, 0),       # Pin 1 = VIN, VIN/VM-Ende hinten
    'J2': (88.0, 5.5, 180),     # Gleis, Kabel zur Rückwand
    'C3': (82.0, 17.0, 0),      # 470 µF an Pololu VIN
    'C4': (81.5, 24.0, 0),      # 100 nF an Pololu VIN
    'TP1': (80.0, 28.5, 0), 'TP2': (84.5, 28.5, 0),     # Lötösen Bananenbuchsen rot/schwarz
    # --- LM2596-Modul vor dem Leistungsteil, 5-V-Zweig rechts daneben -----------------------
    'U1': (31.0, 32.5, 0),
    'D3': (57.0, 36.0, 90),
    'C1': (55.5, 41.0, 0),
    'C2': (60.9, 24.5, 90),
    # --- T-Display vorn links (wie Rev A) ---------------------------------------------------
    'U2': (P1_X, P1_Y, 270),
    # --- vorn rechts: Kleinteile, Testpunkte, Bedien-Steckverbinder -------------------------
    'R3': (66.0, 47.0, 0), 'R4': (66.0, 50.5, 0), 'R5': (66.0, 54.0, 0), 'R6': (66.0, 57.5, 0),
    'C5': (79.5, 47.0, 0),
    # Gleisanzeige: Duo-LED links neben den Bananen-Lötösen (kurze Leistungswege), Lichtschacht im Deckel
    'R8': (66.0, 31.3, 0), 'D4': (68.0, 27.0, 0),
    'R7': (36.0, 60.5, 0), 'C6': (49.9, 64.0, 180),  # CS-Tiefpass unter dem T-Display, nah an GPIO1 (Pin 23)
    'JP1': (81.0, 54.0, 0),
    'R2': (86.0, 61.0, 90), 'D2': (85.5, 67.5, 0),      # Power-LED vorn rechts
    'J3': (72.0, 63.5, 90),     # I2C 1×4
    'J4': (72.0, 69.0, 90),     # KY-040 1×5
    'J5': (93.5, 61.0, 90),     # UPDI PH-3, Öffnung nach rechts
    'J6': (92.5, 50.0, 90),     # Flash-Halterung XH-10, Öffnung nach rechts
    **{f'TP{3 + i}': (65.5 + 4.5 * i, 36.5, 0) for i in range(5)},
    **{f'TP{8 + i}': (65.5 + 4.5 * i, 41.0, 0) for i in range(4)},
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
        blatt = find(find(c, 'sheetpath'), 'names')[1].strip('/') or 'Root'
        felder = {find(fl, 'name')[1]: fl[-1]
                  for fl in findall(find(c, 'fields') or ['fields'], 'field')}
        teile[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1],
                          pfad=sp + find(c, 'tstamps')[1], blatt=blatt, dnp='dnp' in props,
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
    pfad = (os.path.join(OUT, 'lib', 'traeger.pretty') if lib == 'traeger'
            else os.path.join(kicad_share(), 'footprints', lib + '.pretty'))
    fp = pcbnew.FootprintLoad(pfad, name)
    if fp is None:
        raise SystemExit(f'Footprint {fpid} nicht gefunden')
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


# ------------------------------------------------------------------ Kontur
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
    """Rechteck mit runden Ecken. Unter der Antenne nur kupferfrei (Sperrfläche im T-Display-Footprint)."""
    r = ECKE
    linie(board, (r, 0), (B - r, 0))
    bogen(board, (B - r, r), (B - r, 0), 90)
    linie(board, (B, r), (B, T - r))
    bogen(board, (B - r, T - r), (B, T - r), 90)
    linie(board, (B - r, T), (r, T))
    bogen(board, (r, T - r), (r, T), 90)
    linie(board, (0, T - r), (0, r))
    bogen(board, (r, r), (0, r), 90)


# ------------------------------------------------------------------ Hilfslinien (Dwgs.User)
def rechteck(board, a, b, layer):
    (xa, ya), (xb, yb) = a, b
    for p, q in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        linie(board, p, q, layer, 0.1)


def text(board, x, y, t, layer=pcbnew.Cmts_User, h=1.2):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t)
    s.SetPosition(mm(x, y))
    s.SetLayer(layer)
    s.SetTextSize(pcbnew.VECTOR2I_MM(h, h))
    s.SetTextThickness(pcbnew.FromMM(h * 0.15))
    board.Add(s)


def hilfen(board):
    td = ((TD_USB_X, TD_MITTE_Y - TD_BREITE / 2), (TD_USB_X + TD_LAENGE, TD_MITTE_Y + TD_BREITE / 2))
    rechteck(board, *td, pcbnew.Cmts_User)
    text(board, 3, 44.0, 'T-Display: Bauteile darunter max. 3,5 mm', h=0.9)
    text(board, 12, 22.4, 'LM2596-Modul (14 mm hoch)', h=0.9)


# ------------------------------------------------------------------ Aufbau
LOECHER = {'H1': (LOCH, LOCH), 'H2': (B - LOCH, LOCH), 'H3': (LOCH, 41.5), 'H4': (B - LOCH, T - LOCH)}


def baue():
    teile, netze = netzliste()
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(1.6))
    board.SetCopperLayerCount(2)

    netinfo = {}
    for name in sorted(set(netze.values())):
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netinfo[name] = n

    kontur(board)
    hilfen(board)

    fehlt, ablage = [], 0
    for ref in sorted(teile, key=lambda r: (r.rstrip('0123456789'), int('0' + r[len(r.rstrip('0123456789')):]))):
        t = teile[ref]
        fp = lade_fp(t['fp'])
        fp.SetReference(ref)
        fp.SetValue(t['value'])
        fp.SetPath(pcbnew.KIID_PATH(t['pfad']))
        if t['dnp']:
            fp.SetDNP(True)
        fp.SetExcludedFromBOM(bool(t['nicht_bom']))      # wie im Schaltplan (Lötösen stehen in der Stückliste)
        for k, v in t['felder'].items():         # Felder wie im Schaltplan (Abgleich im DRC)
            if v or fp.HasField(k):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)          # nicht auf den Bestückungsdruck
        board.Add(fp)
        for pad in fp.Pads():
            name = netze.get((ref, pad.GetNumber()))
            if name:
                pad.SetNet(netinfo[name])
        if ref in LOECHER:
            x, y, rot = *LOECHER[ref], 0
        elif ref in PLATZ:
            x, y, rot = PLATZ[ref]
        else:
            fehlt.append(ref)
            x, y, rot = B + 10 + (ablage % 5) * 8, (ablage // 5) * 8, 0
            ablage += 1
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)

    pcbnew.SaveBoard(PCB, board)
    return board, fehlt


# ------------------------------------------------------------------ Prüfungen
def pruefe(board):
    """Bauteilhöhe unter dem T-Display, Courtyard-Überlappungen, Teile außerhalb der Kontur."""
    meldungen = []
    xa, xb = OX + TD_USB_X, OX + TD_USB_X + TD_LAENGE
    ya, yb = OY + TD_MITTE_Y - TD_BREITE / 2, OY + TD_MITTE_Y + TD_BREITE / 2
    hoch = ('CP_Radial', 'C_Disc', 'TO-220', 'LED', 'TerminalBlock', 'JST_XH', 'JST_PH', 'PinHeader', 'DC-005', 'LM2596', 'TestPoint')
    rahmen = board.GetBoardEdgesBoundingBox()
    boxen = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref == 'U2':
            continue
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() \
            else fp.GetBoundingBox(False)
        boxen[ref] = bb
        cx, cy = pcbnew.ToMM(bb.Centre().x), pcbnew.ToMM(bb.Centre().y)
        unter = xa < cx < xb and ya < cy < yb
        name = fp.GetFPID().GetLibItemName().wx_str()
        if unter and any(h in name for h in hoch):
            meldungen.append(f'HÖHE  {ref} ({name}) liegt unter dem T-Display, zu hoch')
        if not rahmen.Contains(bb.Centre()):
            meldungen.append(f'LAGE  {ref} außerhalb der Platine')
    refs = sorted(boxen)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if boxen[a].Intersects(boxen[b]):
                ia, ib = boxen[a], boxen[b]
                ov = min(ia.GetRight(), ib.GetRight()) - max(ia.GetLeft(), ib.GetLeft())
                oh = min(ia.GetBottom(), ib.GetBottom()) - max(ia.GetTop(), ib.GetTop())
                if ov > pcbnew.FromMM(0.05) and oh > pcbnew.FromMM(0.05):
                    meldungen.append(f'ÜBERL {a} ↔ {b}')
    return meldungen


def luftlinien(board):
    """Summe der Luftlinien (Minimalspannbaum je Netz) für wichtige Netze, in mm."""
    pads = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n:
                pads.setdefault(n, []).append((pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)))
    erg = {}
    for n, pts in pads.items():
        rest, baum, laenge = pts[1:], [pts[0]], 0.0
        while rest:
            d, i = min((min(math.dist(r, b) for b in baum), i) for i, r in enumerate(rest))
            laenge += d
            baum.append(rest.pop(i))
        erg[n] = laenge
    return erg


def export_json(board, teile, ziel):
    """Geometrie für die Vorschau (tools/vorschau.py, läuft mit normalem Python + matplotlib)."""
    import json

    def pt(v):
        return [round(pcbnew.ToMM(v.x) - OX, 3), round(pcbnew.ToMM(v.y) - OY, 3)]

    fps = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        polys = []
        for i in range(cy.OutlineCount()):
            o = cy.Outline(i)
            polys.append([pt(o.CPoint(k)) for k in range(o.PointCount())])
        pads = []
        for p in fp.Pads():
            poly = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(poly, p.GetLayerSet().Seq()[0] if p.GetLayerSet().Seq() else pcbnew.F_Cu,
                                      0, pcbnew.FromMM(0.01), pcbnew.ERROR_INSIDE)
            o = poly.Outline(0) if poly.OutlineCount() else None
            pads.append(dict(net=p.GetNetname(), pos=pt(p.GetPosition()),
                             poly=[pt(o.CPoint(k)) for k in range(o.PointCount())] if o else []))
        fps.append(dict(ref=ref, wert=fp.GetValue(), pos=pt(fp.GetPosition()),
                        blatt=teile.get(ref, {}).get('blatt', 'Root'), court=polys, pads=pads,
                        dnp=bool(fp.IsDNP())))
    kanten = []
    for d in board.GetDrawings():
        if d.GetLayer() in (pcbnew.Edge_Cuts, pcbnew.Cmts_User) and isinstance(d, pcbnew.PCB_SHAPE):
            if d.GetShape() == pcbnew.SHAPE_T_ARC:
                pts = [pt(d.GetStart()), pt(d.GetArcMid()), pt(d.GetEnd())]
            else:
                pts = [pt(d.GetStart()), pt(d.GetEnd())]
            kanten.append(dict(layer='edge' if d.GetLayer() == pcbnew.Edge_Cuts else 'hilfe', pts=pts))
    texte = [dict(t=d.GetText(), pos=pt(d.GetPosition())) for d in board.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT)]
    zonen = []
    for z in board.Zones():
        o = z.Outline().Outline(0)
        zonen.append([pt(o.CPoint(k)) for k in range(o.PointCount())])
    for fp in board.GetFootprints():
        for z in fp.Zones():
            o = z.Outline().Outline(0)
            zonen.append([pt(o.CPoint(k)) for k in range(o.PointCount())])
    json.dump(dict(B=B, T=T, fps=fps, kanten=kanten, texte=texte, zonen=zonen,
                   td=dict(x=TD_USB_X, y=TD_MITTE_Y, l=TD_LAENGE, b=TD_BREITE, hmax=MAX_H_UNTER_TD)),
              open(ziel, 'w', encoding='utf-8'), indent=0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if os.path.exists(PCB) and '--neu' not in sys.argv:
        raise SystemExit(f'{os.path.basename(PCB)} existiert schon – mit --neu überschreiben (Handarbeit geht verloren).')
    board, fehlt = baue()
    board = pcbnew.LoadBoard(PCB)
    teile, _ = netzliste()
    export_json(board, teile, os.path.join(tempfile.gettempdir(), PROJEKT + '_vorschau.json'))
    if fehlt:
        print('NICHT PLATZIERT (neben der Platine abgelegt):', ' '.join(fehlt))
    for m in pruefe(board):
        print(m)
    ll = luftlinien(board)
    for n in ('VIN_RAW', 'VIN_F', 'V_IN', 'V_MOT', 'GLEIS_A', 'GLEIS_B', '+5V_TD', 'I_SENSE'):
        print(f'Luftlinie {n:11} {ll.get(n, 0):6.1f} mm')
    print(f'Luftlinien gesamt: {sum(ll.values()):.0f} mm')
    print('gespeichert:', PCB)


if __name__ == '__main__':
    main()
