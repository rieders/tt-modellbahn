"""PNG-Vorschau des gerouteten Layouts (Ober- und Unterseite) nach docs/.

Aufruf (aus dem Projektordner, System-Python mit matplotlib):
    python -I tools/layout_bilder.py [--pcb andere.kicad_pcb] [--ziel ordner]

Schritt 1: KiCad-Python liest die Platine aus (Leiterbahnen, Vias, Pads, gefüllte Flächen, Sperrflächen).
Schritt 2: matplotlib zeichnet je Seite ein Bild. GND-Fläche hell, Leiterbahnen kräftig, Leistungsnetze
dunkelrot, Kelvin-/Messleitungen grün. Die Unterseite ist gespiegelt (Blick auf die umgedrehte Platine).
"""
import json
import os
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HIER)
PCB = os.path.join(PROJ, 'lokpuffer.kicad_pcb')
KICAD_PY = os.environ.get('KICAD_PYTHON', r'C:\Program Files\KiCad\10.0\bin\python.exe')
OX = OY = 100.0
B = 6.5
TRENN = [18.9, 28.7, 38.5]          # wie platine.py

LEISTUNG = {'VS', 'VS_L', 'Q_C', 'VCAP'}

AUSLESEN = r'''
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
OX = OY = 100.0
def pt(v): return [round(mm(v.x) - OX, 3), round(mm(v.y) - OY, 3)]
def polys(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        ringe = [[pt(o.CPoint(k)) for k in range(o.PointCount())]]
        for j in range(ps.HoleCount(i)):
            h = ps.Hole(i, j)
            ringe.append([pt(h.CPoint(k)) for k in range(h.PointCount())])
        out.append(ringe)
    return out
d = {'spuren': [], 'vias': [], 'pads': [], 'flaechen': {'F': [], 'B': []}, 'sperren': [], 'refs': [], 'kontur': []}
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        d['vias'].append([*pt(t.GetPosition()), round(mm(t.GetWidth(pcbnew.F_Cu)), 3), t.GetNetname()])
    else:
        d['spuren'].append([*pt(t.GetStart()), *pt(t.GetEnd()), round(mm(t.GetWidth()), 3),
                            'F' if t.GetLayer() == pcbnew.F_Cu else 'B', t.GetNetname()])
for i in range(b.GetAreaCount()):
    z = b.GetArea(i)
    if z.GetIsRuleArea():
        d['sperren'].append([z.GetZoneName(), polys(z.Outline())])
        continue
    for k, lage in (('F', pcbnew.F_Cu), ('B', pcbnew.B_Cu)):
        if z.IsOnLayer(lage):
            d['flaechen'][k] += polys(z.GetFilledPolysList(lage))
for f in b.GetFootprints():
    for z in f.Zones():
        d['sperren'].append([f.GetReference() + ':' + z.GetZoneName(), polys(z.Outline())])
    d['refs'].append([f.GetReference(), *pt(f.GetPosition()), 'B' if f.IsFlipped() else 'F'])
    for p in f.Pads():
        bb = p.GetBoundingBox()
        lagen = ''.join(k for k, l in (('F', pcbnew.F_Cu), ('B', pcbnew.B_Cu)) if p.IsOnLayer(l))
        rund = p.GetShape(pcbnew.F_Cu) in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL)
        d['pads'].append([*pt(bb.GetOrigin()), *pt(bb.GetEnd()), lagen, rund, p.GetDrillSize().x > 0,
                          p.GetNetname()])
ps = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(ps, False)
d['kontur'] = polys(ps)
json.dump(d, open(sys.argv[2], 'w'))
'''


def ringe_patch(ringe_liste, **kw):
    verts, codes = [], []
    for ringe in ringe_liste:
        for r in ringe:
            if len(r) < 3:
                continue
            verts += r + [r[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(r) - 1) + [Path.CLOSEPOLY]
    return PathPatch(Path(verts, codes), **kw) if verts else None


def bild(d, seite, ziel):
    xs = [p[0] for r in d['kontur'] for ring in r for p in ring]
    ys = [p[1] for r in d['kontur'] for ring in r for p in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    breit = x1 - x0 > 2 * (y1 - y0)
    fig, ax = plt.subplots(figsize=(16, 3.4) if breit else (9, 12), dpi=200)
    ax.set_aspect('equal')
    ax.set_xlim(x0 - 0.5, x1 + 0.5)
    ax.set_ylim(y1 + 0.5, y0 - 0.5)
    if seite == 'B':
        ax.set_xlim(x1 + 0.5, x0 - 0.5)
    p = ringe_patch(d['kontur'], facecolor='#1f3b2a', edgecolor='#d8c36a', lw=1.2)
    ax.add_patch(p)
    p = ringe_patch(d['flaechen'][seite], facecolor='#5f8f6b' if seite == 'F' else '#4f7aa8',
                    edgecolor='none', alpha=0.55)
    if p:
        ax.add_patch(p)
    for x0, y0, x1, y1, w, lage, net in d['spuren']:
        if lage != seite:
            continue
        if net in LEISTUNG:
            farbe = '#b0302c'
        elif net == 'GND':
            farbe = '#2c6e3f' if seite == 'F' else '#244f80'
        elif w <= 0.26 and net in ('VIN', 'VM'):
            farbe = '#3fd16b'
        else:
            farbe = '#e8a33a' if seite == 'F' else '#7fb2ff'
        ax.plot([x0, x1], [y0, y1], color=farbe, lw=w * 22, solid_capstyle='round', zorder=3)
    for x0, y0, x1, y1, lagen, rund, tht, net in d['pads']:
        if seite not in lagen:
            continue
        kw = dict(facecolor='#d9b44a', edgecolor='none', zorder=4)
        if rund and abs((x1 - x0) - (y1 - y0)) < 0.05:
            ax.add_patch(Circle(((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2, **kw))
        else:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))
        if tht:
            ax.add_patch(Circle(((x0 + x1) / 2, (y0 + y1) / 2), min(x1 - x0, y1 - y0) * 0.28,
                                facecolor='#111', zorder=5))
    for x, y, w, net in d['vias']:
        ax.add_patch(Circle((x, y), w / 2, facecolor='#c9c9c9', edgecolor='#555', lw=0.3, zorder=6))
        ax.add_patch(Circle((x, y), w / 4.5, facecolor='#111', zorder=7))
    for name, ringe in d['sperren']:
        for r in ringe:
            for rr in r:
                ax.add_patch(Polygon(rr, closed=True, fill=False, hatch='///', edgecolor='#d04fd0',
                                     lw=0.6, zorder=2))
    for ref, x, y, lage in d['refs']:
        if lage == seite and not ref.startswith(('TP', 'H')):
            ax.text(x, y, ref, fontsize=6, color='white', ha='center', va='center', zorder=8,
                    alpha=0.85)
    titel = 'Oberseite (F.Cu)' if seite == 'F' else 'Unterseite (B.Cu, gespiegelt)'
    ax.set_title(f'Lokpuffer Rev A – {titel}', fontsize=11)
    ax.text(0, -0.02, 'rot: VS, Ladeweg und VCAP · Fläche: GND · gestrichelt: Trennlinien (auf 1/2/3 Kondensatoren kürzen)',
            fontsize=7, transform=ax.transAxes, va='top')
    if breit:
        for x in TRENN:
            ax.plot([x, x], [0, B], ls='--', color='#ddd', lw=0.8, zorder=9)
    ax.axis('off')
    fig.savefig(ziel, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def main():
    pcb = sys.argv[sys.argv.index('--pcb') + 1] if '--pcb' in sys.argv else PCB
    ziel = sys.argv[sys.argv.index('--ziel') + 1] if '--ziel' in sys.argv else os.path.join(PROJ, 'docs')
    with tempfile.TemporaryDirectory() as tmp:
        skript, js = os.path.join(tmp, 'auslesen.py'), os.path.join(tmp, 'layout.json')
        open(skript, 'w', encoding='utf-8').write(AUSLESEN)
        r = subprocess.run([KICAD_PY, '-I', skript, pcb, js], capture_output=True, text=True)
        if not os.path.isfile(js):
            raise SystemExit(r.stdout + r.stderr)
        d = json.load(open(js))
    os.makedirs(ziel, exist_ok=True)
    praefix = 'panel_' if '--pcb' in sys.argv else 'layout_'
    for seite, name in (('F', praefix + 'oben.png'), ('B', praefix + 'unten.png')):
        bild(d, seite, os.path.join(ziel, name))
        print('Bild', name)


if __name__ == '__main__':
    main()
