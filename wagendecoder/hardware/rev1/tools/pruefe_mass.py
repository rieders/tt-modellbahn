"""Abgleich Layout ↔ wagendecoder_mass.scad und Export der echten Bauteilquader für die Flash-Halterung.

Aufruf (aus dem Projektordner, mit dem Python von KiCad 10):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\pruefe_mass.py

Prüft:
  - Platinenmaße, Passlöcher und Testpads (Lage, Unterseite) gegen ../wagendecoder_mass.scad
  - Lötpads für Litzen (Lage und Größe, Oberseite) gegen loetpads
  - alle bestückten Teile innerhalb von bauteile_gegenseite (x, y und Höhe)
Schreibt ../wagendecoder_bauteile.scad (erzeugt, nicht von Hand ändern):
  bauteile_ist = [[x, y, l, b, h, "Ref"], …] – Courtyard-Quader in SCAD-Koordinaten (y von unten),
  Höhe = größte Bauhöhe laut Datenblatt (Tabelle HOEHE).
"""
import os
import re
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from platine import B, L, OX, OY, PASSLOECHER, TESTPADS  # noqa: E402

PCB = os.path.join(PROJ, 'wagendecoder.kicad_pcb')
MASS = os.path.normpath(os.path.join(PROJ, '..', 'wagendecoder_mass.scad'))
AUS = os.path.normpath(os.path.join(PROJ, '..', 'wagendecoder_bauteile.scad'))

# größte Bauhöhe in mm (Datenblatt, max.)
HOEHE = {
    'SOT-89-3': 1.60,                 # HT7533-1
    'SOT-23': 1.25,                   # AO3400A
    'SOT-363_SC-70-6': 1.10,          # NX3008NBKS
    'D_SOD-323': 1.10,                # B5819WS
    'VQFN-20-1EP_3x3mm_P0.4mm_EP1.7x1.7mm': 1.00,
    'R_0805_2012Metric': 0.65,
    'R_0402_1005Metric': 0.40,
    'C_0402_1005Metric': 0.55,        # 10 µF 0402 bis 0,55
}
TOL = 0.01


def scad_wert(text, name):
    m = re.search(rf'^\s*{name}\s*=\s*(.+?);', text, re.M | re.S)
    if not m:
        raise SystemExit(f'{name} fehlt in {MASS}')
    return eval(m.group(1).replace('true', 'True').replace('false', 'False'))   # nur Zahlen/Listen


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    txt = re.sub(r'//.*', '', open(MASS, encoding='utf-8').read())
    fehler = []

    def soll(a, b, was):
        if abs(a - b) > TOL:
            fehler.append(f'{was}: Layout {a:.2f}, mass.scad {b:.2f}')

    soll(L, scad_wert(txt, 'platine_l'), 'platine_l')
    soll(B, scad_wert(txt, 'platine_b'), 'platine_b')
    board = pcbnew.LoadBoard(PCB)
    soll(pcbnew.ToMM(board.GetDesignSettings().GetBoardThickness()), scad_wert(txt, 'platine_d'), 'platine_d')
    fps = {f.GetReference(): f for f in board.GetFootprints()}

    def lage(ref):
        p = fps[ref].GetPosition()
        return pcbnew.ToMM(p.x) - OX, B - (pcbnew.ToMM(p.y) - OY)      # SCAD: y von unten

    # Passlöcher
    for (ref, _), (x, y, d) in zip(sorted(PASSLOECHER.items()), scad_wert(txt, 'passloecher')):
        lx, ly = lage(ref)
        soll(lx, x, f'{ref} x'), soll(ly, y, f'{ref} y')
        bohr = [pcbnew.ToMM(p.GetDrillSize().x) for p in fps[ref].Pads()]
        soll(bohr[0], d, f'{ref} Ø')
    # Testpads: pads_gleis = Gleis A, Gleis B; pads_updi = UPDI, GND, VCC
    if not scad_wert(txt, 'pads_unten'):
        fehler.append('pads_unten muss true sein (Testpads liegen auf B.Cu)')
    for ref, (x, y) in zip(('TP1', 'TP2', 'TP3', 'TP4', 'TP5'),
                           scad_wert(txt, 'pads_gleis') + scad_wert(txt, 'pads_updi')):
        lx, ly = lage(ref)
        soll(lx, x, f'{ref} x'), soll(ly, y, f'{ref} y')
        if not fps[ref].IsFlipped():
            fehler.append(f'{ref} liegt nicht auf der Unterseite')
    netz = {ref: fps[ref].Pads()[0].GetNetname() for ref in ('TP1', 'TP2', 'TP3', 'TP4', 'TP5')}
    if netz != {'TP1': 'GLEIS_A', 'TP2': 'GLEIS_B', 'TP3': 'UPDI', 'TP4': 'GND', 'TP5': '+3V3'}:
        fehler.append(f'Testpad-Netze: {netz}')

    # Lötpads (Reihenfolge egal)
    ist = sorted((*(round(v, 2) for v in lage(r)), *(round(pcbnew.ToMM(v), 2) for v in f.Pads()[0].GetSize()))
                 for r, f in fps.items() if r.startswith('J') and not f.IsFlipped())
    if ist != sorted(tuple(float(v) for v in p) for p in scad_wert(txt, 'loetpads')):
        fehler.append(f'loetpads: Layout {ist}')

    # Bauteilquader
    zonen = scad_wert(txt, 'bauteile_gegenseite')
    quader = []
    for ref, f in sorted(fps.items()):
        if ref.startswith(('J', 'TP', 'H')) or f.IsFlipped():
            continue
        name = f.GetFPID().GetLibItemName().wx_str()
        if name not in HOEHE:
            fehler.append(f'{ref}: Bauhöhe für {name} fehlt in HOEHE')
            continue
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        x0, x1 = pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetRight()) - OX
        y0, y1 = B - (pcbnew.ToMM(bb.GetBottom()) - OY), B - (pcbnew.ToMM(bb.GetTop()) - OY)
        h = HOEHE[name]
        quader.append((x0, y0, x1 - x0, y1 - y0, h, ref))
        if not any(z[0] - TOL <= x0 and x1 <= z[0] + z[2] + TOL and z[1] - TOL <= y0 and y1 <= z[1] + z[3] + TOL
                   and h <= z[4] + TOL for z in zonen):
            fehler.append(f'{ref} ({x0:.2f}…{x1:.2f} / {y0:.2f}…{y1:.2f}, h {h}) außerhalb bauteile_gegenseite')

    with open(AUS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('// Erzeugt von wagendecoder/hardware/rev1/tools/pruefe_mass.py – nicht von Hand ändern.\n'
                '// Bauteile Oberseite als Quader (Courtyard, größte Bauhöhe): [x, y, l, b, h, "Ref"],\n'
                '// Koordinaten wie wagendecoder_mass.scad (Ursprung links unten, y nach oben).\n'
                'bauteile_ist = [\n')
        for x, y, l, b, h, ref in quader:
            f.write(f'    [{x:.3f}, {y:.3f}, {l:.3f}, {b:.3f}, {h:.2f}, "{ref}"],\n')
        f.write('];\n')
    hmax = max(q[4] for q in quader)
    print(f'{len(quader)} Bauteile, x {min(q[0] for q in quader):.2f}…{max(q[0] + q[2] for q in quader):.2f} mm, '
          f'größte Höhe {hmax} mm → {os.path.relpath(AUS, PROJ)}')
    for z in fehler:
        print('FEHLER', z)
    print('Maße ok' if not fehler else f'{len(fehler)} Abweichungen')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
