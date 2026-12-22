"""Sperrflächen für route.py: an den Panel-Stegen keine Leiterbahnen und Vias an der Platinenkante.

Die Mousebite-Bohrungen (Ø 0,5 mm, Mitte 0,1 mm vor der Kante) ragen 0,15 mm in die Platine;
mit 0,2 mm Lochabstand braucht Kupfer dort ≥ 0,35 mm Abstand zur Kante. Die Sperrflächen bleiben
dauerhaft in der Platine (Regelbereiche, auch für spätere Handarbeit).
"""
import pcbnew

from platine import B, OX, OY, STEG_B, STEG_SPERRE, STEGE

NAME = 'Steg_Mousebites'


def zonen(board):
    return [board.GetArea(i) for i in range(board.GetAreaCount())]


def spuren(board):
    return 0


def sperren(board, nur_dauerhaft=False):
    n = 0
    for x in STEGE:
        for y0, y1 in ((0.0, STEG_SPERRE), (B - STEG_SPERRE, B)):
            z = pcbnew.ZONE(board)
            z.SetIsRuleArea(True)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            z.SetDoNotAllowZoneFills(False)
            ls = pcbnew.LSET()
            ls.AddLayer(pcbnew.F_Cu)
            ls.AddLayer(pcbnew.B_Cu)
            z.SetLayerSet(ls)
            z.SetZoneName(NAME)
            o = z.Outline()
            o.NewOutline()
            a, b = x - STEG_B / 2 - 0.2, x + STEG_B / 2 + 0.2
            for px, py in ((a, y0 - 0.1), (b, y0 - 0.1), (b, y1), (a, y1)) if y0 == 0 else \
                    ((a, y0), (b, y0), (b, y1 + 0.1), (a, y1 + 0.1)):
                o.Append(pcbnew.VECTOR2I_MM(OX + px, OY + py))
            board.Add(z)
            n += 1
    return n


def temp_sperren_entfernen(board):
    return 0


def alle_sperren_entfernen(board):
    return 0
