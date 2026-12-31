"""Bestückungsplan zum Handlöten (Ober- und Unterseite) → docs/bestueckungsplan.png.

Aufruf (aus dem Projektordner, System-Python mit matplotlib):
    python -I tools/bestueckungsplan.py

Zeigt beide Seiten mit Pads, Gehäuseumriss, Bezeichner und Wert. Rot markiert:
  - Pluspol der Kondensatoren (+), Kathode der Dioden (Balken + K), Pin 1 des Transistors (Basis)
  - Unterseite gespiegelt, also so, wie man auf die umgedrehte Platine schaut
Die Lage wird aus der Platine gelesen (KiCad-Python), nicht von Hand eingetragen.
"""
import json
import os
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
PCB = os.path.join(PROJ, 'lokpuffer.kicad_pcb')
KICAD_PY = os.environ.get('KICAD_PYTHON', r'C:\Program Files\KiCad\10.0\bin\python.exe')

AUSLESEN = r'''
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
def pt(v): return [round(mm(v.x) - 100, 3), round(mm(v.y) - 100, 3)]
out = []
for f in b.GetFootprints():
    pads = []
    for p in f.Pads():
        bb = p.GetBoundingBox()
        pads.append(dict(nr=p.GetNumber(), netz=p.GetNetname(), pos=pt(p.GetPosition()),
                         a=pt(bb.GetOrigin()), b=pt(bb.GetEnd())))
    cy = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    out.append(dict(ref=f.GetReference(), wert=f.GetValue(), unten=f.IsFlipped(), pos=pt(f.GetPosition()), rot=f.GetOrientationDegrees(),
                    fp=f.GetFPID().GetLibItemName().wx_str(), a=pt(bb.GetOrigin()), b=pt(bb.GetEnd()), pads=pads))
json.dump(out, open(sys.argv[2], 'w'))
'''

PIN1_NAME = {'Q1': 'B'}
L, B = 48.5, 6.5


def seite(ax, teile, unten):
    ax.set_aspect('equal')
    if unten:
        ax.set_xlim(L + 0.6, -0.6)
    else:
        ax.set_xlim(-0.6, L + 0.6)
    ax.set_ylim(B + 0.9, -0.9)
    ax.add_patch(Rectangle((0, 0), L, B, facecolor='#1f5a33', edgecolor='#d8c36a', lw=1.2))
    for t in teile:
        if t['unten'] != unten:
            continue
        ref = t['ref']
        (x0, y0), (x1, y1) = t['a'], t['b']
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor='#bbbbbb', lw=0.6, ls=':'))
        for p in t['pads']:
            (a0, b0), (a1, b1) = p['a'], p['b']
            ax.add_patch(Rectangle((a0, b0), a1 - a0, b1 - b0, facecolor='#d9b44a', edgecolor='none'))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        txt = ref if ref.startswith('J') else f'{ref}\n{t["wert"]}'
        ax.text(cx, cy, txt, ha='center', va='center', fontsize=6.5, color='white', fontweight='bold', zorder=6,
                linespacing=0.95)
        p1 = next((p for p in t['pads'] if p['nr'] == '1'), None)
        if not p1 or ref.startswith(('J', 'R', 'L')) or ref == 'C1':
            continue
        px, py = p1['pos']
        if ref.startswith('C'):
            ax.text(px, py, '+', color='red', fontsize=13, ha='center', va='center', fontweight='bold', zorder=8)
        elif ref.startswith('D'):
            k = 0.45
            mx = px + (t['pos'][0] - px) * k
            ax.add_patch(Rectangle((mx - 0.09, py - 0.6), 0.18, 1.2, color='red', zorder=7))
            ax.text(px, py, 'K', color='red', fontsize=7, ha='center', va='center', fontweight='bold', zorder=8)
        else:
            ax.add_patch(Circle((px, py), 0.22, color='red', zorder=7))
            ax.text(px, py - 0.6 if py > 1 else py + 0.75, f'1 {PIN1_NAME.get(ref, "")}', color='red', fontsize=6.5,
                    ha='center', fontweight='bold', zorder=8,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.5, alpha=0.85))
    if not unten:      # R3 (Handlötung, nicht im Layout der Rev A): 0805 zwischen C2 (–) und C3 (+)
        c2 = next(p for t in teile if t['ref'] == 'C2' for p in t['pads'] if p['nr'] == '2')
        c3 = next(p for t in teile if t['ref'] == 'C3' for p in t['pads'] if p['nr'] == '1')
        assert c2['netz'] == 'GND' and c3['netz'] == 'VCAP'
        mx, my = (c2['b'][0] + c3['a'][0]) / 2, c2['pos'][1]
        ax.add_patch(Rectangle((mx - 1.0, my - 0.625), 2.0, 1.25, facecolor='#222', edgecolor='red', lw=1.2, zorder=10))
        ax.text(mx, my, 'R3\n10k', ha='center', va='center', fontsize=5.5, color='white', fontweight='bold', zorder=11,
                linespacing=0.95)
    for x in (18.9, 28.7, 38.5):
        ax.plot([x, x], [0, B], ls='--', color='#ddd', lw=0.8, zorder=9)
    ax.set_title('Oberseite' if not unten else 'Unterseite (gespiegelt: Platine umgedreht, Lötpads rechts)', fontsize=10)
    ax.axis('off')


def main():
    with tempfile.TemporaryDirectory() as tmp:
        skript, js = os.path.join(tmp, 'a.py'), os.path.join(tmp, 'a.json')
        open(skript, 'w', encoding='utf-8').write(AUSLESEN)
        r = subprocess.run([KICAD_PY, '-I', skript, PCB, js], capture_output=True, text=True)
        if not os.path.isfile(js):
            raise SystemExit(r.stdout + r.stderr)
        teile = json.load(open(js))
    fig, (ao, au) = plt.subplots(2, 1, figsize=(16, 5.6), dpi=200)
    seite(ao, teile, False)
    seite(au, teile, True)
    fig.suptitle('Lokpuffer Rev A – Bestückungsplan (rot: + Pluspol, K Kathode, 1 Basis Q1; gestrichelt: Trennlinien; R3 = Pflicht, von Hand)',
                 fontsize=11)
    ziel = os.path.join(PROJ, 'docs', 'bestueckungsplan.png')
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    fig.savefig(ziel, bbox_inches='tight', facecolor='white')
    print('Bild', os.path.relpath(ziel, PROJ))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
