"""GND-Stitching für Layout Rev A (nach tools/nacharbeit.py), KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\gnd_naehen.py [platine.kicad_pcb] [--nur-pruefen]

Die GND-Flächen beider Lagen werden von Leiterbahnen in Inseln zerteilt. KiCad entfernt Inseln ohne jede
Verbindung schon beim Füllen (Inselmodus „immer“). Übrig bleiben Inseln, die nur über ein einzelnes Pad oder
eine dünne Leitung am Rest hängen. Das Skript

1. ermittelt die Inseln je Lage und ihre Verbindungen über GND-Vias und THT-Pads („Flächenverbund“),
2. bindet jede Insel ≥ MIN_INSEL mm², die nicht im Hauptverbund hängt, mit Vias an die Fläche der anderen
   Lage an (ab 10 mm² mit zwei Vias, soweit Platz ist),
3. setzt zusätzlich ein lockeres Raster (Abstand RASTER mm zum nächsten GND-Via), wo beide Lagen Fläche haben,
4. füllt neu und meldet Inseln < 10 mm² ohne Anbindung (Soll: keine) sowie Inseln außerhalb des Verbunds.

Ein Via kommt nur dorthin, wo die Fläche auf beiden Lagen den ganzen Via-Ring plus Abstand trägt. Dazu
kommen 0,5 mm Abstand zu Courtyards von SMD-Bauteilen (unter Steckern und Relais sind Vias erlaubt) und Abstand zu allen Bohrungen, und keine Sperrfläche für Vias
darf dort liegen. Wiederholter Aufruf setzt nur, was noch fehlt.
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import route  # noqa: E402

VIA_D, VIA_BOHR = 0.6, 0.3
RAND = 0.35            # Fläche muss den Via-Ring um so viel überragen (Zonenabstand 0,3 + Reserve)
BOHR_ABSTAND = 0.5     # Bohrung zu Bohrung (Kante–Kante)
COURTYARD = 0.5        # Abstand zu Courtyards von SMD-Bauteilen
RASTER = 7.0           # Mindestabstand Raster-Via ↔ nächstes GND-Via
SUCHRASTER = 0.5       # Kandidatenraster
MIN_INSEL = 2.0        # kleinere Inseln tragen kein Via
KLEIN = 10.0           # Inseln darunter brauchen eine Anbindung (Pad/Via/Leitung)

mm, um = pcbnew.FromMM, pcbnew.ToMM
LAGEN = (pcbnew.F_Cu, pcbnew.B_Cu)


def gnd_zonen(board):
    return [z for z in route.zonen(board) if not z.GetIsRuleArea() and z.GetNetname() == 'GND']


def inseln(board):
    """Liste (lage, SHAPE_POLY_SET, Fläche mm²) aller gefüllten GND-Inseln."""
    erg = []
    for z in gnd_zonen(board):
        for lage in LAGEN:
            if not z.IsOnLayer(lage):
                continue
            fp = z.GetFilledPolysList(lage)
            for i in range(fp.OutlineCount()):
                p = pcbnew.SHAPE_POLY_SET()
                p.AddOutline(fp.Outline(i))
                for h in range(fp.HoleCount(i)):
                    p.AddHole(fp.Hole(i, h))
                erg.append((lage, p, p.Area() / 1e12))
    return erg


def tragflaeche(board):
    """Je Lage die Füllung, um Via-Radius + RAND geschrumpft: Mittelpunkte darin tragen ein Via."""
    erg = {}
    for lage in LAGEN:
        s = pcbnew.SHAPE_POLY_SET()
        for z in gnd_zonen(board):
            if z.IsOnLayer(lage):
                s.Append(z.GetFilledPolysList(lage))
        s.Simplify()
        s.Deflate(mm(VIA_D / 2 + RAND), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
        erg[lage] = s
    return erg


def sperren(board):
    """Courtyards (aufgeweitet) und Sperrflächen für Vias."""
    s = []
    for fp in board.GetFootprints():
        if all(pd.GetDrillSize().x > 0 for pd in fp.Pads()):
            continue        # reine THT-Teile (Stecker, Relais): Vias unter dem Gehäuse sind unkritisch
        for lage in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            c = fp.GetCourtyard(lage)
            if c.OutlineCount():
                c = c.CloneDropTriangulation() if hasattr(c, 'CloneDropTriangulation') else c
                c.Inflate(mm(COURTYARD), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
                s.append(c)
    for z in route.zonen(board):
        if z.GetIsRuleArea() and z.GetDoNotAllowVias():
            s.append(z.Outline())
    return s


def bohrungen(board):
    """(x, y, Radius) aller Bohrungen in nm."""
    b = []
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            p = t.GetPosition()
            b.append((p.x, p.y, t.GetDrillValue() / 2))
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            d = pd.GetDrillSize()
            if d.x > 0:
                p = pd.GetPosition()
                b.append((p.x, p.y, max(d.x, d.y) / 2))
    return b


def verbund(board, ins):
    """Union-Find über GND-Vias und GND-THT-Pads; liefert (Gruppe je Insel, Via-Zahl je Insel)."""
    par = list(range(len(ins)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    vias = [0] * len(ins)
    # (Position, Fangradius): Vias sind voll angebunden, THT-Pads über Wärmefallen-Stege (Spalt 0,4 mm)
    punkte = [(t.GetPosition(), t.GetWidth(pcbnew.F_Cu) // 2 + mm(0.1)) for t in board.GetTracks()
              if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() == 'GND' and pd.GetDrillSize().x > 0:
                g = pd.GetSize(pcbnew.F_Cu)
                punkte.append((pd.GetPosition(), max(g.x, g.y) // 2 + mm(0.5)))
    for p, r in punkte:
        treffer = [k for k, (l, poly, a) in enumerate(ins) if poly.Collide(p, r)]
        for k in treffer:
            vias[k] += 1
        for a, b in zip(treffer, treffer[1:]):
            par[f(a)] = f(b)
    return [f(k) for k in range(len(ins))], vias


def kandidaten(board):
    trag, sp, bo = tragflaeche(board), sperren(board), bohrungen(board)
    r = board.GetBoardEdgesBoundingBox()
    erg = []
    y = r.GetTop()
    while y < r.GetBottom():
        x = r.GetLeft()
        while x < r.GetRight():
            p = pcbnew.VECTOR2I(int(x), int(y))
            if all(trag[l].Contains(p) for l in LAGEN) and not any(s.Contains(p) for s in sp) and \
                    all(math.hypot(p.x - bx, p.y - by) >= br + mm(VIA_BOHR / 2 + BOHR_ABSTAND) for bx, by, br in bo):
                erg.append(p)
            x += mm(SUCHRASTER)
        y += mm(SUCHRASTER)
    return erg


def via_setzen(board, p):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(p)
    v.SetWidth(mm(VIA_D))
    v.SetDrill(mm(VIA_BOHR))
    v.SetNet(board.FindNet('GND'))
    board.Add(v)


def abstand(p, q):
    return math.hypot(p.x - q.x, p.y - q.y)


def naehen(board):
    neu = []
    kand = kandidaten(board)
    print(f'Kandidaten für Vias: {len(kand)}')

    def frei(p, gesetzt, min_mm):
        return all(abstand(p, q) >= mm(min_mm) for q in gesetzt)

    # 1. Inseln an den Hauptverbund
    for runde in range(20):
        ins = inseln(board)
        gruppe, nvia = verbund(board, ins)
        flaeche = {}
        for k, g in enumerate(gruppe):
            flaeche[g] = flaeche.get(g, 0) + ins[k][2]
        haupt = max(flaeche, key=flaeche.get)
        offen = sorted((k for k in range(len(ins)) if gruppe[k] != haupt and ins[k][2] >= MIN_INSEL),
                       key=lambda k: -ins[k][2])
        if not offen:
            break
        gesetzt_runde = 0
        for k in offen:
            lage, poly, a = ins[k]
            andere = [j for j in range(len(ins)) if gruppe[j] == haupt and ins[j][0] != lage]
            passend = [p for p in kand if poly.Contains(p) and any(ins[j][1].Contains(p) for j in andere)
                       and frei(p, neu, 2.0)]
            if not passend:
                continue
            # möglichst mittig in der Insel: nächster Kandidat zur Mitte des Hüllrechtecks
            mitte = poly.BBox().GetCenter()
            passend.sort(key=lambda p: abstand(p, mitte))
            wahl = [passend[0]]
            if a >= KLEIN:
                weiter = [p for p in passend if abstand(p, wahl[0]) >= mm(3.0)]
                if weiter:
                    wahl.append(max(weiter, key=lambda p: abstand(p, wahl[0])))
            for p in wahl:
                via_setzen(board, p)
                neu.append(p)
                gesetzt_runde += 1
            break                                   # Verbund neu berechnen
        if not gesetzt_runde:
            break
        pcbnew.ZONE_FILLER(board).Fill(route.zonen(board))
        kand = kandidaten(board)
    n_inseln = len(neu)
    # 2. Raster
    gnd_vias = [t.GetPosition() for t in board.GetTracks()
                if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
    for p in kand:
        if frei(p, gnd_vias, RASTER):
            via_setzen(board, p)
            gnd_vias.append(p)
            neu.append(p)
    print(f'Stitching-Vias: {n_inseln} für Inseln, {len(neu) - n_inseln} im Raster')
    pcbnew.ZONE_FILLER(board).Fill(route.zonen(board))
    return neu


def bericht(board):
    ins = inseln(board)
    gruppe, nvia = verbund(board, ins)
    flaeche = {}
    for k, g in enumerate(gruppe):
        flaeche[g] = flaeche.get(g, 0) + ins[k][2]
    haupt = max(flaeche, key=flaeche.get)
    # Anbindung kleiner Inseln: GND-Pad, GND-Via oder GND-Leiterbahn berührt die Insel
    anker = []
    for t in board.GetTracks():
        if t.GetNetname() != 'GND':
            continue
        if t.GetClass() == 'PCB_VIA':
            anker.append((None, t.GetPosition(), t.GetWidth(pcbnew.F_Cu) // 2))
        else:
            a, e = t.GetStart(), t.GetEnd()
            for q in range(9):
                anker.append((t.GetLayer(), pcbnew.VECTOR2I(int(a.x + (e.x - a.x) * q / 8),
                                                            int(a.y + (e.y - a.y) * q / 8)), t.GetWidth() // 2))
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() == 'GND':
                for l in LAGEN:
                    if pd.IsOnLayer(l):
                        anker.append((l, pd.GetPosition(), max(pd.GetSize(l).x, pd.GetSize(l).y) // 2))
    ausserhalb, klein_frei = [], []
    for k, (l, p, a) in enumerate(ins):
        c = p.BBox().GetCenter()
        ort = f"{'F' if l == pcbnew.F_Cu else 'B'}.Cu {a:6.1f} mm² bei ({um(c.x) - 100:5.1f}, {um(c.y) - 100:5.1f})"
        if gruppe[k] != haupt:
            ausserhalb.append(ort)
        if a < KLEIN and not any((al is None or al == l) and p.Collide(ap, ar) for al, ap, ar in anker):
            klein_frei.append(ort)
    print(f'GND-Inseln: {len(ins)}, im Flächenverbund (über Vias/THT): {len(ins) - len(ausserhalb)}')
    for o in ausserhalb:
        print('  außerhalb des Verbunds (nur über Pad/Leitung angebunden):', o)
    print(f'Inseln < {KLEIN:g} mm² ohne Anbindung: {len(klein_frei)}')
    for o in klein_frei:
        print('  ', o)
    n = sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')
    print(f'Vias gesamt: {n}')
    return ausserhalb, klein_frei


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    datei = args[0] if args else route.BOARD
    board = pcbnew.LoadBoard(datei)
    for z in gnd_zonen(board):
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(board).Fill(route.zonen(board))
    if '--nur-pruefen' not in sys.argv:
        naehen(board)
        board.Save(datei)
        print('gespeichert:', datei)
    bericht(board)


if __name__ == '__main__':
    main()
