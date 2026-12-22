"""Sperrflächen für Freerouting, Layout Rev M (KiCad-Python, von route.py benutzt).

Rev M hat keine festen Vorrouten: Die Leistungsnetze bekommen ihre Breite (1,5 mm) über die Netzklasse
„Leistung“ (gen.py), Freerouting übernimmt sie aus der DSN-Datei.
Temporär (nur während Freerouting): 0,6-mm-Randstreifen, weil Freerouting den Kantenabstand nicht kennt,
und Quadrate um die Schraubenlöcher (Freiraum unter den Köpfen).
"""
import pcbnew

OX = OY = 100.0
TEMP_SPERRE = 'Freerouting_temp'
SPUREN = []          # (Netz, Breite, Lage, Punkte) – in Rev M keine

SPERREN = [
    (TEMP_SPERRE + '_Rand_hinten', ('F', 'B'), 0.0, 0.0, 100.0, 0.6, False),
    (TEMP_SPERRE + '_Rand_vorn', ('F', 'B'), 0.0, 71.4, 100.0, 72.0, False),
    (TEMP_SPERRE + '_Rand_links', ('F', 'B'), 0.0, 0.0, 0.6, 72.0, False),
    (TEMP_SPERRE + '_Rand_rechts', ('F', 'B'), 99.4, 0.0, 100.0, 72.0, False),
]
# Schraubenköpfe: keine Leiterbahnen/Vias im Quadrat um die Löcher (pruefe_layout.py Prüfung 4 verlangt
# Kreise r 3,5 mm bei M3 bzw. 2,8 mm bei den M2,5-Bohrungen des INA219; GND-Stitching kommt erst danach)
for _n, _x, _y, _r in (('H1', 4.0, 4.0, 3.7), ('H2', 96.0, 4.0, 3.7), ('H3', 4.0, 41.5, 3.7), ('H4', 96.0, 68.0, 3.7),
                       ('A1_M25_links', 36.19, 3.26, 3.0), ('A1_M25_rechts', 56.51, 3.26, 3.0)):
    SPERREN.append((TEMP_SPERRE + '_Kopf_' + _n, ('F', 'B'), _x - _r, max(0.0, _y - _r), _x + _r, _y + _r, False))


def zonen(board):
    return [board.GetArea(i) for i in range(board.GetAreaCount())]


def _p(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


def _lage(k):
    return pcbnew.F_Cu if k == 'F' else pcbnew.B_Cu


def spuren(board):
    return 0


def sperren(board, nur_dauerhaft=False):
    for name, lagen, x0, y0, x1, y1, dauerhaft in SPERREN:
        if nur_dauerhaft and not dauerhaft:
            continue
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetZoneName(name)
        ls = pcbnew.LSET()
        for k in lagen:
            ls.AddLayer(_lage(k))
        z.SetLayerSet(ls)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowZoneFills(False)
        o = z.Outline()
        o.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(_p(x, y))
        board.Add(z)


def temp_sperren_entfernen(board):
    for z in zonen(board):
        if z.GetIsRuleArea() and z.GetZoneName().startswith(TEMP_SPERRE):
            board.Remove(z)
