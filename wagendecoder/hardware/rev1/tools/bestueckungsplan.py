"""Bestückungsplan „so muss es in der JLCPCB-Vorschau aussehen“ → docs/bestueckungsplan.png.

Aufruf (aus dem Projektordner, System-Python mit matplotlib):
    python -I tools/bestueckungsplan.py

Zeigt Oberseite mit Pads, Gehäuseumriss und Bezeichner. Rot markiert:
  - Pin 1 jedes ICs/Transistors (Punkt + Beschriftung, z. B. „1 PA2“)
  - Kathode jeder Diode (Balken auf der Kathodenseite)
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
PCB = os.path.join(PROJ, 'wagendecoder.kicad_pcb')
KICAD_PY = os.environ.get('KICAD_PYTHON', r'C:\Program Files\KiCad\10.0\bin\python.exe')

AUSLESEN = r'''
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
def pt(v): return [round(mm(v.x) - 100, 3), round(mm(v.y) - 100, 3)]
out = []
for f in b.GetFootprints():
    if f.IsFlipped():
        continue
    pads = []
    for p in f.Pads():
        bb = p.GetBoundingBox()
        pads.append(dict(nr=p.GetNumber(), netz=p.GetNetname(), pos=pt(p.GetPosition()),
                         a=pt(bb.GetOrigin()), b=pt(bb.GetEnd())))
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    out.append(dict(ref=f.GetReference(), wert=f.GetValue(), pos=pt(f.GetPosition()), rot=f.GetOrientationDegrees(),
                    fp=f.GetFPID().GetLibItemName().wx_str(), a=pt(bb.GetOrigin()), b=pt(bb.GetEnd()), pads=pads))
json.dump(out, open(sys.argv[2], 'w'))
'''

PIN1_NAME = {'U2': 'PA2', 'U1': 'GND', 'Q1': 'G', 'Q2': 'S1', 'Q3': 'S1'}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        skript, js = os.path.join(tmp, 'a.py'), os.path.join(tmp, 'a.json')
        open(skript, 'w', encoding='utf-8').write(AUSLESEN)
        r = subprocess.run([KICAD_PY, '-I', skript, PCB, js], capture_output=True, text=True)
        if not os.path.isfile(js):
            raise SystemExit(r.stdout + r.stderr)
        teile = json.load(open(js))
    fig, ax = plt.subplots(figsize=(16, 4.2), dpi=200)
    ax.set_aspect('equal')
    ax.set_xlim(13.5, 46.5)
    ax.set_ylim(8.9, -0.9)
    ax.add_patch(Rectangle((0, 0), 50, 8, facecolor='#1f5a33', edgecolor='#d8c36a', lw=1.2))
    for t in teile:
        ref = t['ref']
        if ref.startswith(('J', 'H', 'TP')):
            continue
        (x0, y0), (x1, y1) = t['a'], t['b']
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor='#bbbbbb', lw=0.6, ls=':'))
        for p in t['pads']:
            (a0, b0), (a1, b1) = p['a'], p['b']
            ax.add_patch(Rectangle((a0, b0), a1 - a0, b1 - b0, facecolor='#d9b44a', edgecolor='none'))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(cx, cy, ref, ha='center', va='center', fontsize=7, color='white', fontweight='bold', zorder=6)
        p1 = next((p for p in t['pads'] if p['nr'] == '1'), None)
        if not p1 or not ref.startswith(('U', 'Q', 'D')):      # R/C ungepolt
            continue
        if ref.startswith('D'):
            # Kathode = Pad 1: Balken zwischen Pad 1 und Gehäusemitte
            (a0, b0), (a1, b1) = p1['a'], p1['b']
            px, py = p1['pos']
            k = 0.45
            mx, my = px + (t['pos'][0] - px) * k, py + (t['pos'][1] - py) * k
            if abs(t['pos'][1] - py) > abs(t['pos'][0] - px):     # senkrecht
                ax.add_patch(Rectangle((mx - 0.55, my - 0.09), 1.1, 0.18, color='red', zorder=7))
            else:
                ax.add_patch(Rectangle((mx - 0.09, my - 0.55), 0.18, 1.1, color='red', zorder=7))
            ax.text(px + 0.75, py, 'K', color='red', fontsize=7, va='center', fontweight='bold', zorder=7)
        else:
            px, py = p1['pos']
            ax.add_patch(Circle((px, py), 0.22, color='red', zorder=7))
            dy = -0.55 if py < 4 else 0.75
            ax.text(px, py + dy, f'1 {PIN1_NAME.get(ref, "")}', color='red', fontsize=6.5, ha='center',
                    fontweight='bold', zorder=8,
                    bbox=dict(facecolor='white', edgecolor='none', pad=0.5, alpha=0.85))
    ax.set_title('Wagendecoder Rev 1 – Bestückungsplan Oberseite (Soll-Lage für die JLCPCB-Vorschau)', fontsize=11)
    ax.text(0, -0.04, 'Draufsicht, Lötpads links (x < 15) nicht gezeigt. Roter Punkt = Pin 1, roter Balken + „K“ = Kathode '
            '(Ring auf dem Diodengehäuse). U1: breite Lasche (VIN) rechts.', fontsize=8, transform=ax.transAxes, va='top')
    ax.axis('off')
    ziel = os.path.join(PROJ, 'docs', 'bestueckungsplan.png')
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    fig.savefig(ziel, bbox_inches='tight', facecolor='white')
    print('Bild', os.path.relpath(ziel, PROJ))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
