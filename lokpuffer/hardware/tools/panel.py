"""Panel 6 × 1 (Rohplatinen, unbestückt): sechs Lokpuffer übereinander, Fräsgassen 2 mm, Mousebites, Randleisten.

Aufruf (aus dem Projektordner, mit dem Python von KiCad 10):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\panel.py

Ergebnis: panel/lokpuffer_panel.kicad_pcb (wird von fertigung.py --panel weiterverarbeitet).

Aufbau (y nach unten): Randleiste 5 mm · Gasse 2 mm · Platine 1 · Gasse · … · Platine 6 · Gasse · Randleiste 5 mm.
Stege: je Gasse zwei 2 mm breite Stege mittig unter C3 und C5 (dort liegt nur die Sammelschiene mit Abstand),
je drei Bohrungen Ø 0,5 mm (Abstand 0,75 mm) auf beiden Platinenkanten.
Unbestückt: keine Fiducials und Werkzeuglöcher nötig.
"""
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from kicad_pfad import kicad_share  # noqa: E402
from platine import B, L, OX, OY, STEG_B, STEGE  # noqa: E402

EINZEL = os.path.join(PROJ, 'lokpuffer.kicad_pcb')
ZIEL = os.path.join(PROJ, 'panel', 'lokpuffer_panel.kicad_pcb')

N = 6
GASSE = 2.0
RAND = 5.0
MB_D, MB_ABST = 0.5, 0.75     # Mousebites
MB_VERSATZ = 0.1              # Bohrungsmitte so weit in der Gasse (Bruchkante liegt dann knapp in der Gasse)
WZ_D = 2.0                    # Werkzeuglöcher
PITCH = B + GASSE
H = 2 * RAND + 2 * GASSE + N * B + (N - 1) * GASSE
Y0 = RAND + GASSE             # Oberkante Platine 1


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


def rechteck(ps, x0, y0, x1, y1):
    ps.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ps.Append(mm(x, y))


def material():
    """Fläche, die stehen bleibt: Randleisten, Platinen (Ecken gerundet), Stege."""
    ps = pcbnew.SHAPE_POLY_SET()
    rechteck(ps, 0, 0, L, RAND)
    rechteck(ps, 0, H - RAND, L, H)
    for i in range(N):
        y = Y0 + i * PITCH
        p = pcbnew.SHAPE_POLY_SET()
        rechteck(p, 0, y, L, y + B)
        ps.BooleanAdd(p)
    for i in range(N + 1):
        ya = RAND if i == 0 else Y0 + (i - 1) * PITCH + B
        for x in STEGE:
            p = pcbnew.SHAPE_POLY_SET()
            rechteck(p, x - STEG_B / 2, ya - 0.01, x + STEG_B / 2, ya + GASSE + 0.01)
            ps.BooleanAdd(p)
    ps.Simplify()
    return ps


def kanten(board, ps):
    for o in range(ps.OutlineCount()):
        for h in [-1] + list(range(ps.HoleCount(o))):        # -1 = Außenkontur
            pts = [pcbnew.VECTOR2I(ps.CVertex(i, o, h)) for i in range(ps.VertexCount(o, h))]
            n = len(pts)
            for k in range(n):
                s = pcbnew.PCB_SHAPE(board)
                s.SetShape(pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(pts[k])
                s.SetEnd(pts[(k + 1) % n])
                s.SetLayer(pcbnew.Edge_Cuts)
                s.SetWidth(pcbnew.FromMM(0.1))
                board.Add(s)


def npth(board, x, y, d, ref):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    pad = pcbnew.PAD(fp)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I_MM(d, d))
    pad.SetDrillSize(pcbnew.VECTOR2I_MM(d, d))
    pad.SetLayerSet(pad.UnplatedHoleMask())
    fp.Add(pad)
    fp.SetPosition(mm(x, y))
    board.Add(fp)


def fiducial(board, x, y, ref):
    fp = pcbnew.FootprintLoad(os.path.join(kicad_share(), 'footprints', 'Fiducial.pretty'), 'Fiducial_1mm_Mask2mm')
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM
                     | pcbnew.FP_BOARD_ONLY)
    fp.SetPosition(mm(x, y))
    board.Add(fp)


def text(board, x, y, t, h=1.2):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t)
    s.SetPosition(mm(x, y))
    s.SetLayer(pcbnew.F_SilkS)
    s.SetTextSize(pcbnew.VECTOR2I_MM(h, h))
    s.SetTextThickness(pcbnew.FromMM(0.18))
    board.Add(s)


def kopien(board):
    """Objekte der Einzelplatine sammeln (ohne Kontur). Platine 1 = Original, 2–6 = Duplikate; Referenzen _1 … _6."""
    zonen = [board.GetArea(i) for i in range(board.GetAreaCount())]   # Zones() liefert rohe Zeiger
    quelle = list(board.GetFootprints()) + list(board.GetTracks()) + zonen + list(board.GetDrawings())
    def ist_kontur(x):
        return x.GetClass() == 'PCB_SHAPE' and x.GetLayer() == pcbnew.Edge_Cuts
    # Kontur der Einzelplatine nicht löschen (Python hält noch Verweise → doppelte Freigabe),
    # sondern als Zeichnung auf Cmts.User ablegen; die Panelkontur entsteht in kanten().
    kontur = [x for x in quelle if ist_kontur(x)]
    quelle = [x for x in quelle if not ist_kontur(x)]
    for k in kontur:
        k.SetLayer(pcbnew.Cmts_User)
    return quelle


def vervielfaeltigen(board, quelle):
    """Erst nach dem Rahmen aufrufen: nach Duplicate() kennt die SWIG-Schnittstelle neue Objekte nicht mehr sauber."""
    neu = []
    for i in range(1, N):
        for x in quelle:
            try:
                d = x.Duplicate(False)           # KiCad 10: FOOTPRINT/ZONE/… mit addToParentGroup
            except TypeError:
                d = x.Duplicate()
            d = d.Cast() if type(d).__name__ == 'BOARD_ITEM' else d
            d.Move(pcbnew.VECTOR2I_MM(0, i * PITCH))
            board.Add(d)
            neu.append((i, d))
    for x in quelle:
        x.Move(pcbnew.VECTOR2I_MM(0, Y0))
    for i, d in neu:
        d.Move(pcbnew.VECTOR2I_MM(0, Y0))
    for x in quelle:
        if x.GetClass() == 'FOOTPRINT':
            x.SetReference(f'{x.GetReference()}_1')
    for i, d in neu:
        if d.GetClass() == 'FOOTPRINT':
            ref = d.GetReference()
            d.SetReference(f'{ref.rsplit("_", 1)[0] if ref.endswith("_1") else ref}_{i + 1}')


def mousebites(board):
    n = 0
    for i in range(N + 1):
        oben = RAND if i == 0 else Y0 + (i - 1) * PITCH + B          # Oberkante der Gasse
        unten = oben + GASSE                                          # Unterkante der Gasse
        for xm in STEGE:
            for k in (-1, 0, 1):
                x = xm + k * MB_ABST
                for y in (oben + MB_VERSATZ, unten - MB_VERSATZ):
                    npth(board, x, y, MB_D, f'MB{n}')
                    n += 1
    return n


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    board = pcbnew.LoadBoard(EINZEL)
    quelle = kopien(board)
    kanten(board, material())
    n_mb = mousebites(board)
    text(board, L / 2, RAND / 2, 'Lokpuffer Rev A  6×', 1.0)
    vervielfaeltigen(board, quelle)
    # Zonen neu füllen (Abstand zu den Mousebite-Bohrungen)
    zonen = [board.GetArea(i) for i in range(board.GetAreaCount())]
    board.BuildConnectivity()          # sonst gelten die kopierten Flächen als Inseln und fallen weg
    pcbnew.ZONE_FILLER(board).Fill(zonen)
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    pcbnew.SaveBoard(ZIEL, board)
    pro = os.path.join(PROJ, 'lokpuffer.kicad_pro')
    if os.path.isfile(pro):        # gleiche Regeln/Netzklassen für den DRC des Panels
        import shutil
        shutil.copy(pro, ZIEL.replace('.kicad_pcb', '.kicad_pro'))
    print(f'Panel {L:.0f} × {H:.0f} mm, {N} Platinen, {n_mb} Mousebite-Bohrungen → {os.path.relpath(ZIEL, PROJ)}')


if __name__ == '__main__':
    main()
