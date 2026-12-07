"""Platzierungsvorschau als PNG (normales Python mit matplotlib).

    python tools/vorschau.py [ziel.png]

Liest die Geometrie, die platine.py exportiert (%TEMP%/traeger_tdisplay_vorschau.json).
Farben nach Schaltplanblatt, Luftlinien (Minimalspannbaum je Netz) ohne GND,
Leistungsnetze dick. Draufsicht, Hinterkante (Rückwand) oben.
"""
import json
import math
import os
import sys
import tempfile

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

FARBE = {'Versorgung': '#d62728', 'Endstufe': '#ff7f0e', 'RailCom': '#2ca02c', 'Steuerung': '#1f77b4',
         'Root': '#7f7f7f'}
LEISTUNG = {'VIN', 'VIN_RAW', 'VIN_PROT', 'VM', 'OUT1', 'OUT2', 'TRK_A', 'ROLL_A', 'ROLL_B', 'PROG_A', 'PROG_B',
            '+5V', 'SW5', 'RC_M1', 'RC_M2'}


def mst(pts):
    if len(pts) < 2:
        return []
    rest, baum, kanten = list(range(1, len(pts))), [0], []
    while rest:
        d, i, j = min((math.dist(pts[r], pts[b]), r, b) for r in rest for b in baum)
        kanten.append((pts[i], pts[j]))
        baum.append(i)
        rest.remove(i)
    return kanten


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(os.path.join(tempfile.gettempdir(), 'traeger_tdisplay_vorschau.json'), encoding='utf-8'))
    ziel = sys.argv[1] if len(sys.argv) > 1 else 'platzierung.png'
    fig, ax = plt.subplots(figsize=(16, 12.5), dpi=110)
    ax.set_facecolor('#1d3b2a')
    fig.patch.set_facecolor('white')

    for k in d['kanten']:
        xs, ys = zip(*k['pts'])
        if k['layer'] == 'edge':
            ax.plot(xs, ys, color='#e8d36a', lw=2.0, zorder=5)
    # T-Display-Umriss und Antennen-Sperrfläche
    td = d['td']
    ax.add_patch(Rectangle((td['x'], td['y'] - td['b'] / 2), td['l'], td['b'], fill=False, ec='white',
                           ls='--', lw=1.4, zorder=6))
    ax.add_patch(Rectangle((td['x'] - 3.5, td['y'] - 4.475), 3.5, 8.95, fill=False, ec='white', lw=1.0, zorder=6))
    ax.text(td['x'] + 2, td['y'] - td['b'] / 2 + 1.6,
            f"T-Display S3 (Umriss) – darunter max. {td['hmax']:.1f} mm Bauhöhe", color='white', fontsize=8, zorder=7)
    for z in d['zonen']:
        ax.add_patch(Polygon(z, closed=True, fc='#ffffff22', ec='#ff66ff', hatch='//', lw=0.8, zorder=2))

    netze = {}
    for fp in d['fps']:
        c = FARBE.get(fp['blatt'], '#999999')
        for poly in fp['court']:
            ax.add_patch(Polygon(poly, closed=True, fc=c + '30', ec=c, lw=0.9, zorder=3,
                                 ls=':' if fp['dnp'] else '-'))
        for p in fp['pads']:
            if p['poly']:
                ax.add_patch(Polygon(p['poly'], closed=True, fc='#c8a24a', ec='none', zorder=4))
            if p['net']:
                netze.setdefault(p['net'], []).append(tuple(p['pos']))
        if fp['ref'] != 'U8':
            bb = [q for poly in fp['court'] for q in poly] or [fp['pos']]
            cx = sum(q[0] for q in bb) / len(bb)
            cy = sum(q[1] for q in bb) / len(bb)
            ax.text(cx, cy, fp['ref'], color='white', fontsize=6.5, ha='center', va='center', zorder=9,
                    fontweight='bold')
    for n, pts in netze.items():
        if n == 'GND' or n.startswith('unconnected'):
            continue
        dick = n in LEISTUNG
        for a, b in mst(pts):
            ax.plot([a[0], b[0]], [a[1], b[1]], color='#ff4040' if dick else '#9ad0ff',
                    lw=1.6 if dick else 0.5, alpha=0.9 if dick else 0.6, zorder=8)
    for t in d['texte']:
        ax.text(*t['pos'], t['t'], color='#ffe08a', fontsize=7, ha='center', va='center', zorder=9)
    # Beschriftung Kanten
    ax.text(d['B'] / 2, -3.2, 'HINTEN – Rückwand: DC-Buchse, Klemmen IN / ROLLEN / PROG', ha='center', fontsize=10)
    ax.text(d['B'] / 2, d['T'] + 4.0, 'VORN (Bedienseite, schräge Front)', ha='center', fontsize=10)
    ax.text(-4.5, d['T'] / 2, 'links: USB-C', rotation=90, va='center', fontsize=10)
    ax.text(d['B'] + 3.0, d['T'] / 2, 'rechts: Flash-Halterung', rotation=270, va='center', fontsize=10)
    hand = [plt.Line2D([], [], color=c, lw=6, label=b) for b, c in FARBE.items() if b != 'Root']
    hand += [plt.Line2D([], [], color='#ff4040', lw=1.6, label='Luftlinie Leistung'),
             plt.Line2D([], [], color='#9ad0ff', lw=0.6, label='Luftlinie Signal (ohne GND)'),
             Rectangle((0, 0), 1, 1, fc='#ffffff22', ec='#ff66ff', hatch='//', label='Sperrflächen: Antenne (kein Kupfer), links JST-Stecker (keine Bauteile)')]
    ax.legend(handles=hand, loc='upper left', bbox_to_anchor=(1.04, 1.0), fontsize=9)
    ax.set_xlim(-7, d['B'] + 22)
    ax.set_ylim(d['T'] + 7, -6)
    ax.set_aspect('equal')
    ax.set_xticks(range(0, int(d['B']) + 1, 10))
    ax.set_yticks(range(0, int(d['T']) + 1, 10))
    ax.grid(color='#ffffff18', lw=0.5)
    ax.set_title('Trägerplatine T-Display S3 – Grobplatzierung Rev A (100 × 72 mm, Draufsicht)', fontsize=12)
    fig.savefig(ziel, bbox_inches='tight')
    print('Vorschau:', ziel)


if __name__ == '__main__':
    main()
