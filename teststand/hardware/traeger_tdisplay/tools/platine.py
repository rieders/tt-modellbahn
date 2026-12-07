"""Legt die Platine der Trägerplatine an (Kontur, Befestigung, Grobplatzierung).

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

PROJEKT = 'traeger_tdisplay'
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
ANT_AB = 53.0 + 1.0         # Antennen-Ausschnitt ab 54 mm von der USB-Kante (Pad Pin 12 endet bei 52,8)
HEADER_H = 8.5              # Buchsenleiste HX PM2.54-1x12P ZC (Standard 8,5 mm)
TD_UNTEN = 3.5              # Bauteile auf der T-Display-Rückseite
MAX_H_UNTER_TD = HEADER_H - TD_UNTEN - 1.5   # 3,5 mm mit 1,5 mm Luft

# ------------------------------------------------------------------ Platzierung
# ref: (x, y, Drehung in Grad)
P1_X = TD_USB_X + 24.00                 # Pin 1 beider Leisten
P1_Y = TD_MITTE_Y - 22.86 / 2           # Reihe P1 (hinten), P2 vorn
PLATZ = {
    # --- Eingang: links hinten (DC-Buchse + Klemme an der Rückwand) ---------------------
    'J1': (13.0, 0.0, 0),       # DC-Buchse, Öffnung zur Rückwand
    'J2': (30.5, 4.5, 180),     # Schraubklemme Eingang, Kabel zur Rückwand
    'Q1': (38.5, 5.0, 0),       # Verpolschutz
    'R1': (31.0, 11.0, 90), 'D1': (35.5, 11.0, 0), 'C1': (39.5, 11.0, 90), 'R2': (31.0, 14.5, 0),
    'F1': (36.0, 15.5, 0),      # PTC
    'D2': (36.0, 20.5, 0),      # TVS VIN
    # --- Step-down: ganz links, kompakte Schleife VIN–C2–GND, weit weg von RailCom -------
    'U1': (10.0, 27.0, 0), 'C4': (10.0, 23.8, 0), 'C2': (10.0, 30.2, 0), 'C3': (10.0, 32.6, 0),
    'L1': (17.5, 27.0, 0), 'C5': (24.5, 24.5, 0), 'C6': (24.5, 29.0, 0),
    # --- Strommessung: Shunt zwischen VIN und VM, INA180 direkt daneben (Kelvin) -----------
    'R4': (47.0, 9.5, 0),
    'U3': (46.0, 14.5, 0), 'C9': (42.15, 14.5, 270), 'R5': (46.0, 18.0, 0), 'C10': (42.5, 18.5, 90),
    'C11': (47.5, 3.5, 0),      # Elko VM (Körper innerhalb der Platinenkante)
    # --- DRV8874 (gedreht: OUT1 unten rechts, OUT2/VM oben rechts, Steuerung unten) --------
    'U4': (57.0, 17.0, 90),
    'C12': (54.5, 8.8, 0), 'C13': (58.5, 9.0, 0), 'C14': (54.9, 11.8, 180), 'C15': (57.9, 11.8, 0),   # C14 gedreht: CPH/CPL ohne Kreuzung; C15: VM-Pin senkrecht zwischen den Pads
    'R6': (52.0, 23.0, 90), 'R7': (55.0, 23.5, 90), 'R8': (57.0, 23.5, 90), 'C16': (59.0, 23.5, 90),
    'R9': (52.0, 27.0, 90), 'U5': (52.5, 30.5, 0), 'C17': (55.5, 30.5, 90),
    'R10': (58.0, 27.5, 0), 'R11': (58.0, 29.5, 0), 'R12': (58.0, 31.5, 0),
    # --- RailCom-Messwiderstand (10 Ω ∥ SS34) direkt an OUT1, Gleis-TVS -------------------
    'R13': (62.5, 17.0, 90),
    'D5': (67.5, 11.2, 0), 'D6': (67.5, 14.9, 0), 'D7': (67.5, 18.6, 180), 'D8': (67.5, 22.3, 180),
    'D9': (71.0, 27.0, 0),
    # --- Relais + Gleisklemmen rechts hinten ------------------------------------------
    'K1': (79.0, 17.0, 90),
    'Q2': (87.5, 15.0, 0), 'R14': (87.5, 18.5, 0), 'R15': (91.0, 15.0, 90), 'D10': (87.5, 11.0, 0),
    'J3': (72.0, 4.5, 180),     # ROLLEN, Kabel zur Rückwand
    'J4': (85.0, 4.5, 180),     # PROG, Kabel zur Rückwand
    # --- RailCom-Auswertung rechts Mitte (≈ 50 mm vom Step-down) -------------------------
    'R16': (65.0, 30.0, 0), 'R17': (65.0, 32.0, 0), 'D11': (69.5, 31.0, 0),
    'R18': (65.0, 35.5, 0), 'R19': (65.0, 37.5, 0), 'D12': (69.5, 36.5, 0),
    'U6': (75.0, 31.0, 0), 'U7': (75.0, 36.5, 0), 'C18': (77.5, 28.5, 0), 'C19': (75.0, 39.5, 0),
    'D13': (80.5, 31.0, 0), 'R20': (84.5, 30.0, 0), 'R21': (84.5, 32.0, 0),
    'D14': (80.5, 36.5, 0), 'R22': (84.5, 35.5, 0), 'R23': (84.5, 37.5, 0),
    'R24': (70.0, 40.5, 0),
    # --- T-Display und Logik darunter (nur flache Teile) ---------------------------------
    'U8': (P1_X, P1_Y, 270),
    'D3': (19.5, 49.5, 0),
    'U2': (20.5, 55.0, 0), 'C7': (16.8, 55.0, 90), 'C8': (24.2, 55.0, 90),
    'U9': (34.0, 58.5, 90), 'C20': (34.0, 53.0, 0),
    'R25': (28.0, 54.0, 0), 'R26': (28.0, 56.0, 0),
    'D17': (42.0, 52.0, 0),
    'R29': (40.0, 61.0, 0), 'R30': (40.0, 63.0, 0), 'C21': (40.0, 65.0, 0),
    'R31': (44.0, 61.0, 0), 'R32': (44.0, 63.0, 0), 'C22': (44.0, 65.0, 0),
    'R33': (48.0, 61.0, 0), 'R34': (48.0, 63.0, 0), 'C23': (48.0, 65.0, 0),
    'R35': (16.5, 64.5, 0), 'JP1': (20.5, 64.5, 0), 'Q3': (25.0, 64.5, 0), 'R36': (29.5, 64.5, 0),
    # --- vorn rechts: Status-LEDs in einer Reihe, Bedien-Steckverbinder ----------------
    'D4': (68.0, 69.0, 0), 'R3': (68.0, 66.5, 0),       # grün 5 V
    'D15': (73.0, 69.0, 0), 'R27': (73.0, 66.5, 0),     # gelb Gleis
    'D16': (78.0, 69.0, 0), 'R28': (78.0, 66.5, 0),     # rot Fehler
    'J7': (77.5, 49.5, 0),      # Encoder KY-040 (Kabel zum Deckel), ≥ 10 mm von der Antenne
    'J6': (75.5, 57.0, 90),     # Reserve P14–P17 / Taster F0, F1 (Litzen direkt), ≥ 10 mm von der Antenne
    'J5': (86.5, 68.0, 180),    # Qwiic
    # --- rechter Rand: Flash-Halterung + UPDI, Öffnung nach außen -----------------------
    'J9': (92.5, 48.0, 90),
    'J8': (93.5, 60.0, 90),
    'R40': (86.0, 40.0, 0), 'R41': (86.0, 42.0, 0), 'R42': (86.0, 44.0, 0), 'R43': (86.0, 46.0, 0),
    'Q4': (69.0, 53.0, 0), 'R38': (69.0, 49.5, 0), 'R39': (69.0, 56.5, 0), 'R37': (72.5, 53.0, 90),
    # --- Testpunkte: Leiste zwischen Endstufe und T-Display ---------------------------
    **{f'TP{i}': (24.0 + (i - 1) * 3.4, 42.0, 0) for i in range(1, 13)},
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


def antennen_ausschnitt():
    """Rechteckiger Ausschnitt unter der T-Display-Antenne, zur Vorderkante offen."""
    x0 = TD_USB_X + ANT_AB
    x1 = TD_USB_X + TD_LAENGE + 2.0
    y0 = TD_MITTE_Y - TD_BREITE / 2 - 1.0
    return x0, x1, y0


def kontur(board):
    r = ECKE
    x0, x1, y0 = antennen_ausschnitt()
    # im Uhrzeigersinn ab links hinten (Bildschirm: y nach unten)
    linie(board, (r, 0), (B - r, 0))
    bogen(board, (B - r, r), (B - r, 0), 90)
    linie(board, (B, r), (B, T - r))
    bogen(board, (B - r, T - r), (B, T - r), 90)
    linie(board, (B - r, T), (x1, T))
    linie(board, (x1, T), (x1, y0))         # Ausschnitt
    linie(board, (x1, y0), (x0, y0))
    linie(board, (x0, y0), (x0, T))
    linie(board, (x0, T), (r, T))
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
    text(board, 20, T - 2.2, f'T-Display: Bauteile darunter max. {MAX_H_UNTER_TD:.1f} mm '
                             f'(Buchsenleiste {HEADER_H} mm, Rückseite T-Display {TD_UNTEN} mm)', h=0.9)
    text(board, 12, 39.5, 'Step-down (Schaltknoten)', h=0.9)
    text(board, 76, 40.0, 'RailCom-Auswertung', h=0.9)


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
        if t['nicht_bom']:
            fp.SetExcludedFromBOM(True)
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
    hoch = ('CP_Elec', 'L_Sunlord', 'Relay', 'TerminalBlock', 'JST_XH', 'JST_PH', 'PinHeader', 'DC-005', 'JST_SH')
    rahmen = board.GetBoardEdgesBoundingBox()
    boxen = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref == 'U8':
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
    for n in ('OUT1', 'OUT2', 'TRK_A', 'VM', 'VIN', 'SW5', 'RC_RX', 'I_SENSE', 'ISENSE_RAW', 'PROG_A', 'PROG_B'):
        print(f'Luftlinie {n:11} {ll.get(n, 0):6.1f} mm')
    print(f'Luftlinien gesamt: {sum(ll.values()):.0f} mm')
    print('gespeichert:', PCB)


if __name__ == '__main__':
    main()
