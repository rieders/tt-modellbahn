"""Prüft das geroutete Layout Rev M auf die Vorgaben (KiCad-Python).

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\pruefe_layout.py

1. Platine 100 × 72 mm, M3-Löcher an den Rev-A-Positionen (Pult-Dome weiterverwenden)
2. Leistungspfad: Leiterbahnen ≥ 1,5 mm (VIN_RAW, VIN_F, V_IN, V_MOT, GLEIS_A, GLEIS_B); Vias darin ≥ 0,6 mm Bohrung
3. Antennenbereich des T-Display kupferfrei (Leiterbahnen, Vias, Flächen, beide Lagen)
4. Schraubenköpfe: keine Leiterbahnen/Vias fremder Netze (GND erlaubt, die GND-Fläche liegt ohnehin dort) im Umkreis von 3,5 mm um M3-Löcher und 2,8 mm um die M2,5-Bohrungen
5. Nur THT: keine SMD-Bauteile außer der Lötbrücke JP1
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(os.path.dirname(HIER), 'traeger_module.kicad_pcb')
OX = OY = 100.0
MM = pcbnew.ToMM

LEISTUNG = ['VIN_RAW', 'VIN_F', 'V_IN', 'V_MOT', 'GLEIS_A', 'GLEIS_B']
BREITE = 1.5
LOECHER_REV_A = {'H1': (4.0, 4.0), 'H2': (96.0, 4.0), 'H3': (4.0, 41.5), 'H4': (96.0, 68.0)}
KOPF_M3, KOPF_M25 = 3.5, 2.8


def p(v):
    return MM(v.x) - OX, MM(v.y) - OY


def seg_dist(a, b, c):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(a[0] + t * dx - c[0], a[1] + t * dy - c[1])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else BOARD)
    spuren = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    erg = {}

    # 1 Maße und Löcher
    pr = []
    r = b.GetBoardEdgesBoundingBox()
    w, h = MM(r.GetWidth()), MM(r.GetHeight())
    if abs(w - 100.0) > 0.2 or abs(h - 72.0) > 0.2:
        pr.append(f'Platine {w:.2f} × {h:.2f} mm')
    for ref, soll in LOECHER_REV_A.items():
        ist = p(fps[ref].GetPosition())
        if math.dist(ist, soll) > 0.01:
            pr.append(f'{ref} bei {ist}, soll {soll}')
    erg[f'1 Platine {w:.1f} × {h:.1f} mm, Löcher wie Rev A'] = pr

    # 2 Leistungspfad
    pr, minb = [], {}
    for t in spuren:
        n = t.GetNetname()
        if n in LEISTUNG:
            bw = MM(t.GetWidth())
            minb[n] = min(minb.get(n, 99), bw)
            if bw + 1e-6 < BREITE:
                pr.append(f'{n} {bw:.2f} mm bei {tuple(round(v, 1) for v in p(t.GetStart()))}')
    lv = [v for v in vias if v.GetNetname() in LEISTUNG]
    for v in lv:
        if MM(v.GetDrillValue()) + 1e-6 < 0.6:
            pr.append(f'{v.GetNetname()}: Via mit {MM(v.GetDrillValue()):.2f} mm Bohrung')
    erg['2 Leistungspfad ≥ 1,5 mm'] = pr
    info_breite = ', '.join(f'{n} {minb[n]:.2f}' for n in LEISTUNG if n in minb)

    # 3 Antenne
    pr = []
    ant = [z for z in fps['U2'].Zones() if 'Antenne' in z.GetZoneName()]
    for z in ant:
        o = z.Outline()
        for t in spuren + vias:
            for q in ((t.GetStart(), t.GetEnd()) if t.GetClass() == 'PCB_TRACK' else (t.GetPosition(),)):
                if o.Contains(q):
                    pr.append(f'{t.GetNetname()} im Antennenbereich')
        for f in fps.values():
            for pad in f.Pads():
                if o.Contains(pad.GetPosition()):
                    pr.append(f'Pad {f.GetReference()}.{pad.GetNumber()} im Antennenbereich')
        for i in range(b.GetAreaCount()):
            zz = b.GetArea(i)
            if zz.GetIsRuleArea():
                continue
            for lage in (pcbnew.F_Cu, pcbnew.B_Cu):
                if zz.IsOnLayer(lage):
                    s = pcbnew.SHAPE_POLY_SET(zz.GetFilledPolysList(lage))
                    s.BooleanIntersection(o)
                    if s.Area() / 1e12 > 0.01:
                        pr.append(f'Fläche {zz.GetZoneName()} reicht {s.Area() / 1e12:.2f} mm² in den Antennenbereich')
    erg['3 Antennenbereich kupferfrei'] = pr if ant else ['Antennen-Sperrfläche nicht gefunden']

    # 4 Schraubenköpfe
    pr = []
    mitten = [(ref, p(fps[ref].GetPosition()), KOPF_M3) for ref in LOECHER_REV_A]
    ina = fps['A1']
    for pad in ina.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            mitten.append(('A1 M2,5', p(pad.GetPosition()), KOPF_M25))
    for name, c, rad in mitten:
        for t in spuren:
            if t.GetNetname() == 'GND':
                continue
            d = seg_dist(p(t.GetStart()), p(t.GetEnd()), c) - MM(t.GetWidth()) / 2
            if d < rad:
                pr.append(f'{name}: {t.GetNetname()} {d:.1f} mm von der Lochmitte')
        for v in vias:
            if v.GetNetname() == 'GND':
                continue
            d = math.dist(p(v.GetPosition()), c) - MM(v.GetWidth(pcbnew.F_Cu)) / 2
            if d < rad:
                pr.append(f'{name}: Via {v.GetNetname()} {d:.1f} mm von der Lochmitte')
    erg['4 Schraubenköpfe frei von Signal-/Leistungsnetzen'] = pr

    # 5 nur THT
    pr = [ref for ref, f in fps.items()
          if f.GetAttributes() & pcbnew.FP_SMD and ref != 'JP1']
    erg['5 nur THT (außer Lötbrücke JP1)'] = [f'SMD: {x}' for x in pr]

    fehler = 0
    for k, v in erg.items():
        print(f'{"ok    " if not v else "FEHLER"} {k}')
        for x in sorted(set(v))[:12]:
            print('         ', x)
        fehler += len(v)
    n_b = sum(1 for t in spuren if t.GetLayer() == pcbnew.B_Cu)
    print(f'Info: Mindestbreiten {info_breite} mm; Vias im Leistungspfad {len(lv)}; '
          f'{len(spuren)} Leiterbahnstücke, davon {n_b} auf B.Cu; {len(vias)} Vias')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
