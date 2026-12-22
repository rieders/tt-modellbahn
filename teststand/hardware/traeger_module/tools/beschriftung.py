"""Bestückungsdruck (F.Silkscreen) aufräumen, Layout Rev M, KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\beschriftung.py [platine.kicad_pcb]

1. Referenzen: Jede Referenz kommt an die nächste freie Stelle rund um ihr Bauteil (oben, unten, links,
   rechts, quer, mit wachsendem Abstand). Frei heißt: Abstand zu Pads, Vias, Bestückungsdruck anderer
   Bauteile, schon gesetzten Referenzen und Platinenrand. Schrift 0,8 mm hoch, Strich 0,15 mm (JLCPCB-
   Minimum und Mindesthöhe der Platinenregeln). Kleine Teile zuerst, weil sie die wenigsten Möglichkeiten
   haben. Findet sich keine Stelle, bleibt die Referenz nur in der Bestückungsliste (unsichtbar, Ausgabe als
   Hinweis).
Umrisse von Steckern, die bewusst über den Platinenrand ragen (J5, J6), bleiben wie in der
Bibliothek: der Hersteller schneidet den Druck am Rand ab (DRC-Warnung silk_edge_clearance, begründet).
2. Montagelöcher (H*) ohne Referenz.
3. Linien des Bauteildrucks, die auf Pads anderer Bauteile liegen, wandern auf F.Fab (nur Umrisse, keine
   Polaritätsmarken: Marken von Dioden, LEDs, Elko und Pin 1 bleiben, Prüfung am Ende).

Am Ende: Liste der Polaritäts-/Pin-1-Marken je Bauteil und ob sie frei liegen.
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import route  # noqa: E402

mm, um = pcbnew.FromMM, pcbnew.ToMM
HOEHE, STRICH = 0.8, 0.15
ABSTAND = 0.15          # Schrift ↔ Hindernis
RAND = 0.4              # Schrift ↔ Platinenrand
MASKE = 0.1             # Pads: Lötstopp-Öffnung größer als das Pad
POLARITAET = ('D', 'C1', 'C3', 'Q')       # Bauteile mit Polaritäts-/Pin-1-Marke


def box(b, rand=0.0):
    r = mm(rand)
    return (b.GetLeft() - r, b.GetTop() - r, b.GetRight() + r, b.GetBottom() + r)


def ueberlapp(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def seg_rechteck(p, q, halb, r):
    """True, wenn die Strecke p–q (halbe Breite halb) das Rechteck r berührt."""
    x0, y0, x1, y1 = r[0] - halb, r[1] - halb, r[2] + halb, r[3] + halb
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


class Hindernisse:
    def __init__(self):
        self.rechtecke = []     # (x0, y0, x1, y1)
        self.linien = []        # (p, q, halbe Breite)

    def frei(self, r):
        if any(ueberlapp(r, o) for o in self.rechtecke):
            return False
        return not any(seg_rechteck(p, q, h, r) for p, q, h in self.linien)


def silk_linien(fp):
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() in ('PCB_SHAPE', 'FP_SHAPE'):
            yield g


def ist_marke(fp, g):
    """Polaritäts-/Pin-1-Marke: Kreise, Polygone und kurze Linien (≤ 2 mm) polarer Bauteile."""
    ref = fp.GetReference()
    if not (ref.startswith(POLARITAET) or ref in POLARITAET):
        return False
    if g.GetShape() == pcbnew.SHAPE_T_RECT:
        return False                      # Umriss (z. B. Buchsenleisten U2)
    if g.GetShape() != pcbnew.SHAPE_T_SEGMENT:
        return True
    return g.GetLength() <= mm(2.0)


def linien_von_pads(board):
    """Umrisslinien, die Lötstopp-Öffnungen fremder Pads berühren, auf F.Fab."""
    pads = []
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.IsOnLayer(pcbnew.F_Cu):
                pads.append((fp.GetReference(), box(pd.GetBoundingBox(), MASKE)))
    verlegt = []
    for fp in board.GetFootprints():
        for g in list(silk_linien(fp)):
            if g.GetShape() != pcbnew.SHAPE_T_SEGMENT or ist_marke(fp, g):
                continue
            a, e = g.GetStart(), g.GetEnd()
            h = g.GetWidth() / 2
            if any(ref != fp.GetReference() and seg_rechteck((a.x, a.y), (e.x, e.y), h, r) for ref, r in pads):
                g.SetLayer(pcbnew.F_Fab)
                verlegt.append(fp.GetReference())
    return sorted(set(verlegt))


def hindernisse(board):
    h = Hindernisse()
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.IsOnLayer(pcbnew.F_Cu) or pd.GetDrillSize().x > 0:
                h.rechtecke.append(box(pd.GetBoundingBox(), MASKE + ABSTAND))
        for g in silk_linien(fp):
            if g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                a, e = g.GetStart(), g.GetEnd()
                h.linien.append(((a.x, a.y), (e.x, e.y), g.GetWidth() / 2 + mm(ABSTAND)))
            else:
                h.rechtecke.append(box(g.GetBoundingBox(), ABSTAND))
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            h.rechtecke.append(box(t.GetBoundingBox(), MASKE + ABSTAND))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            h.rechtecke.append(box(d.GetBoundingBox(), ABSTAND))
    return h


def platzieren(board):
    h = hindernisse(board)
    r = board.GetBoardEdgesBoundingBox()
    innen = (r.GetLeft() + mm(RAND), r.GetTop() + mm(RAND), r.GetRight() - mm(RAND), r.GetBottom() - mm(RAND))
    # Sperrbereich Antenne: kein Druck nötig, aber auch nicht verboten → keine Sonderregel
    # ohne Referenz: Montagelöcher; Testpunkte (Funktion steht im Druck, tools/funktionsdruck.py);
    # Module A1/A2/U1/U2 (Modulname steht im Footprint- bzw. Funktionsdruck)
    ohne_ref = ('H', 'TP', 'A1', 'A2', 'U1', 'U2')
    fps = [fp for fp in board.GetFootprints() if not fp.GetReference().startswith(ohne_ref)]
    for fp in board.GetFootprints():
        if fp.GetReference().startswith(ohne_ref):
            fp.Reference().SetVisible(False)
    # kleine Teile zuerst
    fps.sort(key=lambda fp: fp.GetBoundingBox(False).GetArea())
    ohne = []
    for fp in fps:
        ref = fp.Reference()
        ref.SetVisible(True)
        ref.SetKeepUpright(True)
        pb = fp.GetBoundingBox(False)
        cx, cy = pb.GetCenter().x, pb.GetCenter().y
        hw, hh = pb.GetWidth() / 2, pb.GetHeight() / 2
        gesetzt = False
        for hoehe in (HOEHE,):
            ref.SetTextSize(pcbnew.VECTOR2I(mm(hoehe), mm(hoehe)))
            ref.SetTextThickness(mm(STRICH))
            kandidaten = []
            for abst in (0.15, 0.4, 0.8, 1.3, 2.0, 2.8):
                for winkel in (0, 90):
                    ref.SetTextAngleDegrees(winkel)
                    ref.SetPosition(pcbnew.VECTOR2I(0, 0))
                    tb = ref.GetBoundingBox()
                    tw, th = tb.GetWidth() / 2, tb.GetHeight() / 2
                    d = mm(abst)
                    for versatz in (0, -0.6, 0.6, -1.2, 1.2, -1.8, 1.8, -2.4, 2.4):
                        v = mm(versatz)
                        for x, y in ((cx + v, cy - hh - d - th), (cx + v, cy + hh + d + th),
                                     (cx - hw - d - tw, cy + v), (cx + hw + d + tw, cy + v)):
                            kosten = abst * 2 + abs(versatz) + (0.3 if winkel else 0)
                            kandidaten.append((kosten, winkel, x, y))
            kandidaten.sort(key=lambda k: k[0])
            for _, winkel, x, y in kandidaten:
                ref.SetTextAngleDegrees(winkel)
                ref.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
                b = box(ref.GetBoundingBox())
                if b[0] < innen[0] or b[1] < innen[1] or b[2] > innen[2] or b[3] > innen[3]:
                    continue
                if h.frei(b):
                    h.rechtecke.append(box(ref.GetBoundingBox(), ABSTAND))
                    gesetzt = True
                    break
            if gesetzt:
                break
        if not gesetzt:
            ref.SetTextSize(pcbnew.VECTOR2I(mm(HOEHE), mm(HOEHE)))
            ref.SetTextThickness(mm(STRICH))
            ref.SetVisible(False)
            ohne.append(fp.GetReference())
    return ohne


def marken(board):
    """Polaritäts-/Pin-1-Marken: frei von Pads (Lötstopp) und innerhalb der Platine?"""
    pads = []
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.IsOnLayer(pcbnew.F_Cu):
                pads.append(box(pd.GetBoundingBox(), MASKE))
    erg = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if not (ref.startswith(POLARITAET) or ref in POLARITAET):
            continue
        n_gut = n = 0
        for g in silk_linien(fp):
            if not ist_marke(fp, g) and not (ref.startswith('D') and g.GetShape() == pcbnew.SHAPE_T_SEGMENT):
                continue
            n += 1
            if g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                a, e = g.GetStart(), g.GetEnd()
                frei = not any(seg_rechteck((a.x, a.y), (e.x, e.y), g.GetWidth() / 2, r) for r in pads)
            else:
                frei = not any(ueberlapp(box(g.GetBoundingBox()), r) for r in pads)
            n_gut += frei
        erg[ref] = (n_gut, n)
    return erg


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datei = sys.argv[1] if len(sys.argv) > 1 else route.BOARD
    board = pcbnew.LoadBoard(datei)
    print('Umrisslinien auf fremden Pads → F.Fab:', ', '.join(linien_von_pads(board)) or '–')
    ohne = platzieren(board)
    print('Referenzen ohne Platz (unsichtbar):', ', '.join(ohne) or '–')
    m = marken(board)
    schlecht = {k: v for k, v in m.items() if v[0] < v[1] or v[1] == 0}
    print(f'Polaritäts-/Pin-1-Marken: {len(m)} Bauteile, frei: {len(m) - len(schlecht)}')
    for k, (g, n) in sorted(schlecht.items()):
        print(f'  {k}: {g}/{n} Markenelemente frei')
    board.Save(datei)
    print('gespeichert:', datei)


if __name__ == '__main__':
    main()
