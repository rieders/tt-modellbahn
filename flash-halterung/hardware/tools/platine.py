"""Legt die Adapterplatine an: Kontur, Platzierung, Leiterbahnen (fest vorgegeben) und GND-Flächen.

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\platine.py [--neu]

Koordinaten in mm in der DRAUFSICHT, Ursprung linke VORDERE Ecke, y nach hinten (wie die Halterung in OpenSCAD).
Pogo-Pins und Passstifte kommen aus ../../../wagendecoder/hardware/wagendecoder_mass.scad: Der Decoder liegt mit den
Testpads nach unten über dem Adapter, beide werden von oben gesehen – x und y gelten unverändert.
Schreibt ../adapter_mass.scad (Kontur, Löcher, LEDs, Bauteilquader) für die Halterung.
"""
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
from sexpr import find, findall, parse  # noqa: E402

PROJEKT = 'flash_adapter'
OUT = os.path.normpath(os.path.join(HIER, '..'))
PCB = os.path.join(OUT, PROJEKT + '.kicad_pcb')
MASS_WD = os.path.normpath(os.path.join(OUT, '..', '..', 'wagendecoder', 'hardware', 'wagendecoder_mass.scad'))
MASS = os.path.join(OUT, 'adapter_mass.scad')

L, B, DICKE, ECKE = 55.0, 34.8, 1.6, 1.0
OX, OY = 100.0, 100.0
DEC = (2.5, 16.7)           # Lage der Decoderecke (links vorn) auf dem Adapter
LED_Y = 5.5
XH_Y = 29.5                 # Pinreihe der XH-Buchse; Öffnung 7,6 mm dahinter = Außenwand der Halterung
ZAPFEN = [(3.0, 3.7), (52.0, 3.7), (3.0, 31.0), (52.0, 31.0)]
# größte Höhe über der Platine: XH liegend 7 mm (wie Gehäuse Rev M), Widerstand liegend 2,8 mm
HOEHE = {'J': 7.0, 'R': 2.8}


def scad_wert(name):
    txt = re.sub(r'//.*', '', open(MASS_WD, encoding='utf-8').read())
    m = re.search(rf'^\s*{name}\s*=\s*(.+?);', txt, re.M | re.S)
    if not m:
        raise SystemExit(f'{name} fehlt in {MASS_WD}')
    return eval(m.group(1).replace('true', 'True').replace('false', 'False'))   # nur Zahlen/Listen


if not scad_wert('pads_unten'):
    raise SystemExit('pads_unten = false: Adapter ist nur für Testpads auf der Unterseite ausgelegt')
POGO = [(DEC[0] + x, DEC[1] + y) for x, y in scad_wert('pads_gleis') + scad_wert('pads_updi')]
PASS = [(DEC[0] + x, DEC[1] + y) for x, y, _ in scad_wert('passloecher')]
LED_X = [L / 2 + (i - 1.5) * 10 for i in range(4)]
X1 = L / 2 + 11.25          # Pin 1 der XH-Buchse (rechts, Öffnung nach hinten)
PIN = {n: X1 - 2.5 * (n - 1) for n in range(1, 11)}
R_OBEN, R_UNTEN = 16.45, 8.83

# ref: (x, y, Drehung) – Bezugspunkt des Footprints (Pin 1)
PLATZ = {'J1': (X1, XH_Y, 180)}
PLATZ.update({f'P{i + 1}': (*p, 0) for i, p in enumerate(POGO)})
PLATZ.update({f'S{i + 1}': (*p, 0) for i, p in enumerate(PASS)})
PLATZ.update({f'H{i + 1}': (*p, 0) for i, p in enumerate(ZAPFEN)})
for i, x in enumerate(LED_X):
    PLATZ[f'D{i + 1}'] = (x - 1.27, LED_Y, 0)                # Pin 1 = Kathode links
    PLATZ[f'R{i + 1}'] = (x + 1.27, R_OBEN, 270)             # Pin 1 hinten, Pin 2 vorn an der Anode


def mm(x, y):
    return pcbnew.VECTOR2I_MM(OX + x, OY + B - y)


def netzliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJEKT + '_pcb.net')
    subprocess.run([kicad_cli(), 'sch', 'export', 'netlist', '-o', tmp, os.path.join(OUT, PROJEKT + '.kicad_sch')],
                   check=True, capture_output=True)
    root = parse(open(tmp, encoding='utf-8').read())[0]
    teile = {}
    for c in findall(find(root, 'components'), 'comp'):
        props = {find(p, 'name')[1] for p in findall(c, 'property')}
        felder = {find(f, 'name')[1]: f[-1] for f in findall(find(c, 'fields') or ['fields'], 'field')}
        teile[find(c, 'ref')[1]] = dict(
            value=find(c, 'value')[1], fp=find(c, 'footprint')[1],
            pfad=find(find(c, 'sheetpath'), 'tstamps')[1] + find(c, 'tstamps')[1],
            nicht_bom='exclude_from_bom' in props,
            felder={k: v if isinstance(v, str) else '' for k, v in felder.items() if k in ('LCSC', 'MPN', 'Description')})
    netze = {}
    for n in findall(find(root, 'nets'), 'net'):
        for node in findall(n, 'node'):
            netze[(find(node, 'ref')[1], find(node, 'pin')[1])] = find(n, 'name')[1].lstrip('/')
    return teile, netze


def lade_fp(fpid):
    lib, name = fpid.split(':', 1)
    pfad = (os.path.join(OUT, 'lib', 'flash.pretty') if lib == 'flash'
            else os.path.join(kicad_share(), 'footprints', lib + '.pretty'))
    fp = pcbnew.FootprintLoad(pfad, name)
    if fp is None:
        raise SystemExit(f'Footprint {fpid} nicht gefunden')
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def form(board, art, a, b, lage=pcbnew.Edge_Cuts, w=0.1, mitte=None):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(art)
    if mitte:
        s.SetCenter(mm(*mitte))
    s.SetStart(mm(*a))
    if mitte:
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
    else:
        s.SetEnd(mm(*b))
    s.SetLayer(lage)
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)


def kontur(board):
    r = ECKE
    for a, b in (((r, B), (L - r, B)), ((L, B - r), (L, r)), ((L - r, 0), (r, 0)), ((0, r), (0, B - r))):
        form(board, pcbnew.SHAPE_T_SEGMENT, a, b)
    # Bögen im Uhrzeigersinn (KiCad: y nach unten)
    for start, m in (((L - r, B), (L - r, B - r)), ((L, r), (L - r, r)), ((r, 0), (r, r)), ((0, B - r), (r, B - r))):
        form(board, pcbnew.SHAPE_T_ARC, start, None, mitte=m)


def text(board, x, y, t, h=1.0, lage=pcbnew.F_SilkS, winkel=0):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t)
    s.SetPosition(mm(x, y))
    s.SetLayer(lage)
    s.SetTextSize(pcbnew.VECTOR2I_MM(h, h))
    s.SetTextThickness(pcbnew.FromMM(max(0.13, h * 0.15)))
    s.SetTextAngleDegrees(winkel)
    s.SetMirrored(lage == pcbnew.B_SilkS)
    board.Add(s)


def beschriftung(board):
    (ax, y), (bx, _), (ux, _), (gx, _), (vx, _) = POGO
    text(board, ax, y - 2.0, 'A')
    text(board, bx, y - 2.0, 'B')
    for x, t in ((ux, 'U'), (gx, 'G'), (vx, 'V')):
        text(board, x, y - 1.75, t, 0.9)
    for i, x in enumerate(LED_X):
        text(board, x - 1.0, 2.0, f'D{i + 1}')
        text(board, x + 3.6, 12.6, f'R{i + 1} 470', 0.9, winkel=90)
    text(board, PIN[1] + 4.6, XH_Y, '1')
    text(board, PIN[10] - 4.6, XH_Y, '10')
    u = pcbnew.B_SilkS
    text(board, L / 2, 24.6, 'J1: 1 Gleis A  2 Gleis B  3 UPDI  4 GND  5 VCC', 1.0, u)
    text(board, L / 2, 22.8, '6-9 LED 1-4  10 GND', 1.0, u)
    text(board, L / 2, 12.6, 'Flash-Adapter Wagendecoder Rev 1', 1.2, u)
    text(board, L / 2, 2.0, 'Pogo P75: hier loeten', 1.0, u)
    for (x, yy), t in zip(POGO, ('A', 'B', 'U', 'G', 'V')):
        text(board, x, yy - 1.85, t, 0.9, u)


# ------------------------------------------------------------------ Leiterbahnen
F, U = pcbnew.F_Cu, pcbnew.B_Cu
PY = POGO[0][1]
BAHNEN = [      # Netz, Breite, Lage, Punkte
    ('GLEIS_A', 1.0, F, [(PIN[1], XH_Y), (PIN[1], 22.9), (POGO[0][0], 22.9), POGO[0]]),
    ('GLEIS_B', 1.0, U, [(PIN[2], XH_Y), (PIN[2], 25.9), (POGO[1][0], 25.9), POGO[1]]),
    ('UPDI', 0.3, F, [(PIN[3], XH_Y), (PIN[3], 24.4), (POGO[2][0], 24.4)]),
    ('UPDI', 0.3, U, [(POGO[2][0], 24.4), POGO[2]]),
    ('VCC', 0.5, F, [(PIN[5], XH_Y), (PIN[5], 25.9), (POGO[4][0], 25.9)]),
    ('VCC', 0.5, U, [(POGO[4][0], 25.9), POGO[4]]),
    ('L2', 0.3, U, [(PIN[7], XH_Y), (LED_X[1] + 1.27, R_OBEN)]),
]
VIAS = [('UPDI', (POGO[2][0], 24.4)), ('VCC', (POGO[4][0], 25.9))]
for _i, _y in ((1, 18.5), (3, 17.7), (4, 19.3)):       # L1, L3, L4: Pin → unten → Via → oben quer → Widerstand
    _x, _r = PIN[5 + _i], LED_X[_i - 1] + 1.27
    BAHNEN += [(f'L{_i}', 0.3, U, [(_x, XH_Y), (_x, _y)]), (f'L{_i}', 0.3, F, [(_x, _y), (_r, _y), (_r, R_OBEN)])]
    VIAS.append((f'L{_i}', (_x, _y)))
for _i, _x in enumerate(LED_X, 1):
    BAHNEN.append((f'LA{_i}', 0.3, F, [(_x + 1.27, R_UNTEN), (_x + 1.27, LED_Y)]))
# GND-Vias: verbinden die Flächen oben und unten
GND_VIAS = [(1.5, 10), (1.5, 24), (53.5, 10), (53.5, 25), (27.5, 21.0), (40, 20.8), (47, 14), (8.5, 12), (20, 2), (45, 2)]


def leiterbahnen(board):
    def via(netz, p):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(mm(*p))
        v.SetWidth(pcbnew.FromMM(0.7))
        v.SetDrill(pcbnew.FromMM(0.35))
        v.SetNet(board.FindNet(netz))
        board.Add(v)
    for netz, w, lage, pts in BAHNEN:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(mm(*a))
            t.SetEnd(mm(*b))
            t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer(lage)
            t.SetNet(board.FindNet(netz))
            board.Add(t)
    for netz, p in VIAS + [('GND', p) for p in GND_VIAS]:
        via(netz, p)
    for lage in (F, U):
        z = pcbnew.ZONE(board)
        z.SetLayer(lage)
        z.SetNet(board.FindNet('GND'))
        z.SetZoneName('GND_' + ('oben' if lage == F else 'unten'))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        for setze, wert in ((z.SetMinThickness, 0.25), (z.SetThermalReliefGap, 0.3),
                            (z.SetThermalReliefSpokeWidth, 0.5), (z.SetLocalClearance, 0.3)):
            setze(pcbnew.FromMM(wert))
        o = z.Outline()
        o.NewOutline()
        for x, y in ((0, 0), (L, 0), (L, B), (0, B)):
            o.Append(mm(x, y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def baue():
    teile, netze = netzliste()
    board = pcbnew.BOARD()
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(DICKE))
    board.SetCopperLayerCount(2)
    netinfo = {}
    for name in sorted(set(netze.values())):
        netinfo[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(netinfo[name])
    kontur(board)
    beschriftung(board)
    for ref, t in sorted(teile.items()):
        fp = lade_fp(t['fp'])
        fp.SetReference(ref)
        fp.SetValue(t['value'])
        fp.SetPath(pcbnew.KIID_PATH(t['pfad']))
        fp.SetExcludedFromBOM(t['nicht_bom'])
        for k, v in t['felder'].items():
            if v or fp.HasField(k):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)
        board.Add(fp)
        for pad in fp.Pads():
            name = netze.get((ref, pad.GetNumber()))
            if name:
                pad.SetNet(netinfo[name])
        x, y, rot = PLATZ[ref]
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
    leiterbahnen(board)
    pcbnew.SaveBoard(PCB, board)


def mass_schreiben(board):
    """Maße für die Halterung aus der gespeicherten Platine."""
    def pos(p):
        return pcbnew.ToMM(p.x) - OX, B - (pcbnew.ToMM(p.y) - OY)
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    quader = []
    for ref, f in sorted(fps.items()):
        if ref[0] in HOEHE:
            # Umriss aus der Fab-Lage (ohne Courtyard-Zugabe)
            bbs = [g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab and g.GetClass() != 'PCB_TEXT']
            x = [pos(p) for b in bbs for p in (b.GetOrigin(), b.GetEnd())]
            x0, x1, y0, y1 = min(p[0] for p in x), max(p[0] for p in x), min(p[1] for p in x), max(p[1] for p in x)
            quader.append(f'    [{x0:.3f}, {y0:.3f}, {x1 - x0:.3f}, {y1 - y0:.3f}, {HOEHE[ref[0]]}, "{ref}"],')

    def liste(name, refs, was):
        return f'{name} = [' + ', '.join('[%.3f, %.3f]' % pos(fps[r].GetPosition()) for r in refs) + f'];   // {was}'
    leds = [tuple(sum(pos(p.GetPosition())[k] for p in fps[f'D{i}'].Pads()) / 2 for k in (0, 1)) for i in range(1, 5)]
    # Lötseite: Mitte aller Lötstellen (Freiraum für die Bodenplatte)
    loet = [(*pos(p.GetPosition()), pcbnew.ToMM(max(p.GetSize().x, p.GetSize().y)))
            for f in fps.values() for p in f.Pads() if p.GetNumber()]
    zeilen = ['// Erzeugt von flash-halterung/hardware/tools/platine.py – nicht von Hand ändern.',
              '// Koordinaten: Draufsicht, Ursprung linke vordere Platinenecke, y nach hinten. Einheiten mm.',
              f'adapter_l = {L};', f'adapter_b = {B};', f'adapter_d = {DICKE};',
              f'adapter_dec = [{DEC[0]}, {DEC[1]}];   // Lage der Decoderecke auf dem Adapter',
              liste('adapter_pogo', [f'P{i}' for i in range(1, 6)], 'Gleis A, Gleis B, UPDI, GND, VCC'),
              liste('adapter_zapfen', [f'H{i}' for i in range(1, 5)], 'Löcher Ø 2,7 für die Zapfen der Bodenplatte'),
              'adapter_led = [' + ', '.join('[%.3f, %.3f]' % p for p in leds) + '];   // Mitte der LEDs',
              '// Bauteile oben: [x, y, l, b, h, "Ref"]', 'adapter_teile = [', *quader, '];',
              '// Lötstellen unten: [x, y, Ø]', 'adapter_loet = [',
              *(f'    [{x:.3f}, {y:.3f}, {d:.2f}],' for x, y, d in sorted(loet)), '];']
    with open(MASS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(zeilen) + '\n')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if os.path.exists(PCB) and '--neu' not in sys.argv:
        raise SystemExit(f'{os.path.basename(PCB)} existiert schon – mit --neu überschreiben.')
    baue()
    mass_schreiben(pcbnew.LoadBoard(PCB))
    print('gespeichert:', PCB)


if __name__ == '__main__':
    main()
