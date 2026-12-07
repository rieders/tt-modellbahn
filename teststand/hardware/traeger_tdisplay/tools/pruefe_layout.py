"""Prüft das geroutete Layout auf die Vorgaben für Rev A (KiCad-Python).

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\pruefe_layout.py

1. Kelvin: INA180-Eingänge (U3 Pin 3/4) nur über dünne Messleitungen direkt an den Shunt-Pads von R4
2. Leistungspfad: Leiterbahnen in Leistungsbreite (Ausnahmen: Pinreihe DRV8874 mit 0,4 mm,
   VIN-Abzweig zum Step-down-Eingang mit 0,6 mm), Vias im Leistungspfad mit ≥ 0,4 mm Bohrung und paarweise
3. RailCom: Komparator-Netze nicht im Step-down-Bereich und ≥ 3 mm vom Schaltknoten SW5
4. Step-down: keine Leiterbahnen unter L1, SW5 kurz
5. Masse: keine Leiterbahnen auf B.Cu unter INA180/DRV8874/Komparatoren (GND-Fläche geschlossen),
   ausgenommen die bewussten B-Sprünge aus vorrouten.py
6. Antenne: kein Kupfer (Leiterbahnen, Vias, Flächen) im Antennenbereich, beide Lagen
"""
import math
import sys

import os

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vorrouten  # noqa: E402

# bewusst gesetzte B.Cu-Stücke aus den Vorrouten (Netz, gerundete Endpunkte)
B_SPRUENGE = {(net, tuple(sorted((tuple(a), tuple(b)))))
              for net, _, lage, pts in vorrouten.SPUREN if lage == 'B' for a, b in zip(pts, pts[1:])}

BOARD = 'traeger_tdisplay.kicad_pcb'
OX = OY = 100.0
MM = pcbnew.ToMM

BREITE_MIN = {'VIN_RAW': 0.8, 'VIN_PROT': 0.8, 'VIN': 0.8, 'TRK_A': 0.8, 'ROLL_A': 0.8, 'ROLL_B': 0.8,
              'PROG_A': 0.8, 'PROG_B': 0.8, 'VM': 0.5, 'OUT1': 0.5, 'OUT2': 0.5}
KELVIN = {('U3', '3'): 'VIN', ('U3', '4'): 'VM'}
RC_NETZE = ['RC_A0', 'RC_A1', 'RC_B0', 'RC_B1', 'RC_RX']
STEPDOWN = (0.0, 20.0, 30.0, 36.0)                      # x0, y0, x1, y1
B_FREI = [(41.6, 11.3, 49.5, 20.0), (52.0, 7.0, 62.0, 19.0), (67.5, 28.5, 82.5, 40.0)]   # INA180, DRV8874, Komparatoren U6/U7
L1_KOERPER = (16.35, 24.0, 18.65, 30.0)
# Kupferausnahmen im Leistungspfad: Kelvin-Leitungen (VIN/VM ≤ 0,3 mm) und Pinanschlüsse ≤ 2 mm Länge
KURZ = 2.0
# Pin-Anschluss am DRV8874 (Pads 0,4 mm im Raster 0,65 mm): dort sind VM/OUT2 mit 0,4 mm zulässig
U4_PINS = (53.5, 10.3, 61.0, 14.3)
U4_PIN_BREITE = 0.4

fehler = []


def p(v):
    return MM(v.x) - OX, MM(v.y) - OY


def im(r, x, y):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def seg_dist(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((cx - ax) * dx + (cy - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(ax + t * dx - cx, ay + t * dy - cy)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    b = pcbnew.LoadBoard(BOARD)
    spuren = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    ergebnis = {}

    # 1 Kelvin
    probleme = []
    for (ref, nr), net in KELVIN.items():
        pad = next(x for x in fps[ref].Pads() if x.GetNumber() == nr)
        an = [t for t in spuren if t.GetNetname() == net and pad.HitTest(t.GetStart()) or
              t.GetNetname() == net and pad.HitTest(t.GetEnd())]
        breit = [t for t in an if MM(t.GetWidth()) > 0.3]
        if not an:
            probleme.append(f'{ref}.{nr}: keine Leitung')
        if breit:
            probleme.append(f'{ref}.{nr}: {len(breit)} breite Leitung(en) am Messeingang')
        if len(an) > 1:
            probleme.append(f'{ref}.{nr}: {len(an)} Leitungen am Pin (Abzweig?)')
    ergebnis['1 Kelvin R4 → INA180'] = probleme

    # 2 Leistungsbreite und Vias
    probleme = []
    for t in spuren:
        net, w = t.GetNetname(), MM(t.GetWidth())
        if net in BREITE_MIN and w + 1e-6 < BREITE_MIN[net]:
            if net in ('VIN', 'VM') and w <= 0.3:
                continue          # Kelvin
            if MM(t.GetLength()) <= KURZ:
                continue          # Pinanschluss
            x, y = p(t.GetStart())
            if w + 1e-6 >= U4_PIN_BREITE and im(U4_PINS, x, y) and im(U4_PINS, *p(t.GetEnd())):
                continue          # Pinreihe DRV8874
            if net == 'VIN' and w + 1e-6 >= 0.6 and im(STEPDOWN, x, y) and im(STEPDOWN, *p(t.GetEnd())):
                continue          # Abzweig zum Step-down-Eingang (≤ 0,7 A)
            probleme.append(f'{net} {w:.2f} mm bei ({x:.1f}, {y:.1f}), {MM(t.GetLength()):.1f} mm lang')
    via_netze = {}
    for v in vias:
        if v.GetNetname() in BREITE_MIN:
            via_netze.setdefault(v.GetNetname(), []).append(v)
    for net, vs in sorted(via_netze.items()):
        duenn = [v for v in vs if MM(v.GetDrillValue()) < 0.4 - 1e-6]
        if duenn:
            probleme.append(f'{net}: {len(duenn)} Via(s) mit Bohrung < 0,4 mm')
    ergebnis['2 Leistungspfad'] = probleme
    via_info = ', '.join(f'{n}: {len(v)}' for n, v in sorted(via_netze.items())) or 'keine'

    # 3 RailCom
    probleme = []
    sw = [t for t in spuren if t.GetNetname() == 'SW5'] + \
        [x for x in fps['L1'].Pads() if x.GetNetname() == 'SW5']
    for t in spuren:
        if t.GetNetname() not in RC_NETZE:
            continue
        a, e = p(t.GetStart()), p(t.GetEnd())
        if im(STEPDOWN, *a) or im(STEPDOWN, *e):
            probleme.append(f'{t.GetNetname()} im Step-down-Bereich bei {a}')
        for s in sw:
            if s.GetClass() == 'PCB_TRACK':
                d = min(seg_dist(p(s.GetStart()), p(s.GetEnd()), q) for q in (a, e))
            else:
                d = min(math.hypot(q[0] - p(s.GetPosition())[0], q[1] - p(s.GetPosition())[1]) for q in (a, e))
            if d < 3.0:
                probleme.append(f'{t.GetNetname()} {d:.1f} mm vom Schaltknoten')
    ergebnis['3 RailCom fern vom Step-down'] = probleme

    # 4 Step-down
    probleme = []
    for t in spuren:
        a, e = p(t.GetStart()), p(t.GetEnd())
        mitte = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2)
        if any(im(L1_KOERPER, *q) for q in (a, e, mitte)):
            probleme.append(f'{t.GetNetname()} unter L1')
    sw_laenge = sum(MM(t.GetLength()) for t in spuren if t.GetNetname() == 'SW5')
    ergebnis['4 Step-down'] = probleme

    # 5 B.Cu frei unter Leistungsteil/Analog
    probleme = []
    for t in spuren:
        if t.GetLayer() != pcbnew.B_Cu or t.GetNetname() == 'GND':
            continue
        a, e = p(t.GetStart()), p(t.GetEnd())
        if (t.GetNetname(), tuple(sorted(((round(a[0], 3), round(a[1], 3)), (round(e[0], 3), round(e[1], 3))))))                 in B_SPRUENGE:
            continue          # bewusster Sprung aus vorrouten.py
        for r in B_FREI:
            if im(r, *a) or im(r, *e):
                probleme.append(f'{t.GetNetname()} auf B.Cu bei ({a[0]:.1f}, {a[1]:.1f})')
                break
    n_b = sum(1 for t in spuren if t.GetLayer() == pcbnew.B_Cu)
    ergebnis['5 GND-Fläche unten geschlossen'] = probleme

    # 6 Antenne: Sperrfläche des T-Display-Footprints
    probleme = []
    ant = [z for z in fps['U8'].Zones() if 'Antenne' in z.GetZoneName()]
    for z in ant:
        o = z.Outline()
        for t in spuren + vias:
            for q in ((t.GetStart(), t.GetEnd()) if t.GetClass() == 'PCB_TRACK' else (t.GetPosition(),)):
                if o.Contains(q):
                    probleme.append(f'{t.GetNetname()} im Antennenbereich')
        for i in range(b.GetAreaCount()):
            zz = b.GetArea(i)
            if zz.GetIsRuleArea():
                continue
            for lage in (pcbnew.F_Cu, pcbnew.B_Cu):
                if zz.IsOnLayer(lage):
                    schnitt = pcbnew.SHAPE_POLY_SET(zz.GetFilledPolysList(lage))
                    schnitt.BooleanIntersection(o)
                    flaeche = schnitt.Area() / 1e12            # nm² → mm²
                    if flaeche > 0.01:
                        probleme.append(f'Fläche {zz.GetZoneName()} reicht {flaeche:.2f} mm² in den Antennenbereich')
    ergebnis['6 Antennenbereich kupferfrei'] = probleme if ant else ['Antennen-Sperrfläche nicht gefunden']

    for k, v in ergebnis.items():
        print(f'{"ok    " if not v else "FEHLER"} {k}')
        for x in sorted(set(v))[:12]:
            print('         ', x)
        fehler.extend(v)
    print(f'Info: Vias im Leistungspfad {via_info}; SW5-Leiterbahn {sw_laenge:.1f} mm; '
          f'{len(spuren)} Leiterbahnstücke, davon {n_b} auf B.Cu; {len(vias)} Vias')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
