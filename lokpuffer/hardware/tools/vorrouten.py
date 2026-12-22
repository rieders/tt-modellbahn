"""Vorrouten für route.py: Sammelschienen VCAP/GND an den Kondensatoren, Sperrflächen an den Panel-Stegen.

Sammelschienen (Oberseite, 0,8 mm): VCAP an der oberen Kante (Pluspole links), GND an der unteren Kante
(Minuspole rechts), je mit Stich zum Pad. Die GND-Schiene reicht bis unter den Pluspol von C2 und hat dort
ein festes Via zur Unterseite (links der ersten Trennlinie). So bleibt nach dem Kürzen an einer Trennlinie jeder verbliebene
Kondensator angeschlossen (prüft route.py mit trennbar()).

Mousebites (Ø 0,5 mm, Mitte 0,1 mm vor der Kante) ragen 0,15 mm in die Platine; an den Stegen darf
deshalb bis 0,4 mm von der Kante kein Kupfer liegen (dauerhafte Regelbereiche).
"""
import pcbnew

from platine import B, L, N_C, OX, OY, STEG_B, STEG_SPERRE, STEGE, TRENN

NAME = 'Steg_Mousebites'
TEMP = 'Temp_keine_Vias'
SCHIENE_B = 0.8
Y_VCAP = 0.85                 # Mitte Schiene VCAP (Kante 0,45 mm vom Rand)
Y_GND = B - 0.85
Y_VIA_GND = B - 0.75          # festes GND-Via links der ersten Trennlinie (Unterseite: 0,25 mm zu Q1)


def _mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + y)


def _pad(board, ref, nr):
    f = next(f for f in board.GetFootprints() if f.GetReference() == ref)
    p = next(p for p in f.Pads() if p.GetNumber() == nr)
    return pcbnew.ToMM(p.GetPosition().x) - OX, pcbnew.ToMM(p.GetPosition().y) - OY, p.GetNet()


def _bahn(board, a, b, net):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(_mm(*a))
    t.SetEnd(_mm(*b))
    t.SetWidth(pcbnew.FromMM(SCHIENE_B))
    t.SetLayer(pcbnew.F_Cu)
    t.SetNet(net)
    t.SetLocked(True)
    board.Add(t)


def spuren(board):
    n = 0
    caps = [f'C{i + 2}' for i in range(N_C)]
    for nr, y in (('1', Y_VCAP), ('2', Y_GND)):
        punkte = [_pad(board, c, nr) for c in caps]
        net = punkte[0][2]
        x0 = punkte[0][0]
        if nr == '2':          # GND-Schiene unter C2 bis zum Pluspol verlängern, dort Via zur Unterseite
            x0 = _pad(board, caps[0], '1')[0]
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(_mm(x0, Y_VIA_GND))
            v.SetWidth(pcbnew.FromMM(0.8))
            v.SetDrill(pcbnew.FromMM(0.4))
            v.SetNet(net)
            v.SetLocked(True)
            board.Add(v)
            _bahn(board, (x0, y), (x0, Y_VIA_GND), net)
        _bahn(board, (x0, y), (punkte[-1][0], y), net)
        for x, yp, _ in punkte:
            _bahn(board, (x, y), (x, yp), net)
        n += 1 + len(punkte)
    return n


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
                o.Append(_mm(px, py))
            board.Add(z)
            n += 1
    return n


def temp_sperren(board):
    """Nicht benutzt (Freerouting kam damit schlecht zurecht): rechts der ersten Trennlinie keine Vias. Dann hängt jeder Kondensator nur über die
    Sammelschienen am Begrenzungsteil, und Kürzen trennt nichts ab."""
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetDoNotAllowZoneFills(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName(TEMP)
    o = z.Outline()
    o.NewOutline()
    x0 = TRENN[0] - 0.6
    for px, py in ((x0, -0.5), (L + 0.5, -0.5), (L + 0.5, B + 0.5), (x0, B + 0.5)):
        o.Append(_mm(px, py))
    board.Add(z)
    return 1


def temp_sperren_entfernen(board):
    weg = [board.GetArea(i) for i in range(board.GetAreaCount())]
    weg = [z for z in weg if z.GetZoneName() == TEMP]
    for z in weg:
        board.Remove(z)
    return len(weg)


def alle_sperren_entfernen(board):
    return 0
