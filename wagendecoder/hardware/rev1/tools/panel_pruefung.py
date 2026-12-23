"""Prüft BOM und CPL des Panels gegen das Gerber-ZIP und zeichnet docs/panel_bestueckung_check.png.

Aufruf (aus dem Projektordner, System-Python mit matplotlib, nach fertigung.py --panel):
    python -I tools/panel_pruefung.py

Umriss und Decoderflächen kommen aus der Edge_Cuts-Datei im ZIP. Die Pads kommen aus der Panel-Platine;
jedes Pad muss an derselben Stelle auch in F_Cu im ZIP stehen. Damit ist der gemeinsame Nullpunkt belegt.
"""
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FERT = os.path.join(PROJ, 'fertigung')
PCB = os.path.join(PROJ, 'panel', 'wagendecoder_panel.kicad_pcb')
BILD = os.path.join(PROJ, 'docs', 'panel_bestueckung_check.png')
KICAD_PY = os.environ.get('KICAD_PYTHON', r'C:\Program Files\KiCad\10.0\bin\python.exe')
N = 6
TOL = 0.002          # mm

# Pinlage in Nulllage (0°) laut EasyEDA/LCSC-Bibliothek, die JLCPCB verwendet; mm, y nach oben, abgerufen 2026-12-23.
# Gedreht um den CPL-Winkel (gegen den Uhrzeigersinn) muss jeder Pin in Richtung seines Pads zeigen.
JLC_NULLLAGE = {
    'U1': ('C14289', {'1': (1.36, -1.50), '3': (1.36, 1.50)}),
    'U2': ('C507118', {'1': (-0.80, -1.41), '6': (1.41, -0.80), '11': (0.80, 1.41), '16': (-1.41, 0.80)}),
    'Q1': ('C20917', {'1': (1.00, -0.95), '2': (1.00, 0.95), '3': (-1.00, 0.0)}),
    'Q2': ('C396098', {'1': (0.90, -0.65), '3': (0.90, 0.65), '4': (-0.90, 0.65), '6': (-0.90, -0.65)}),
    'D': ('C64886', {'1': (-1.17, 0.0), '2': (1.17, 0.0)}),       # 1 = Kathode
}
JLC_NULLLAGE['Q3'] = JLC_NULLLAGE['Q2']

# Gerber-Koordinaten: y nach oben, also −y der Platine
AUSLESEN = r'''
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; out = {}
for f in b.GetFootprints():
    if f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES: continue
    pads = []
    for p in f.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu): continue
        bb = p.GetBoundingBox(); q = p.GetPosition()
        pads.append([p.GetNumber(), mm(q.x), -mm(q.y), mm(bb.GetLeft()), -mm(bb.GetBottom()), mm(bb.GetRight()), -mm(bb.GetTop())])
    if f.GetReference() in out: sys.exit('Bezeichner doppelt: ' + f.GetReference())
    out[f.GetReference()] = dict(rot=f.GetOrientationDegrees(), pads=pads)
json.dump(out, open(sys.argv[2], 'w'))
'''

fehler = []


def pruefe(ok, text):
    print(('ok     ' if ok else 'FEHLER ') + text)
    if not ok:
        fehler.append(text)


def lies(name):
    with open(os.path.join(FERT, name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def cpl(name):
    return [(z['Designator'], float(z['Mid X'][:-2]), float(z['Mid Y'][:-2]), float(z['Rotation']), z['Layer'])
            for z in lies(name)]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with zipfile.ZipFile(os.path.join(FERT, 'wagendecoder_panel_gerber.zip')) as z:
        kanten = z.read('wagendecoder_panel-Edge_Cuts.gm1').decode()
        kupfer = z.read('wagendecoder_panel-F_Cu.gtl').decode()
    for t in (kanten, kupfer):
        assert '%MOMM*%' in t and '%FSLAX46Y46*%' in t, 'unerwartetes Gerber-Format'

    # ---- Umriss
    linien, pos = [], None
    for x, y, d in re.findall(r'^X(-?\d+)Y(-?\d+)D0([12])\*', kanten, re.M):
        p = (int(x) / 1e6, int(y) / 1e6)
        if d == '1':
            linien.append((pos, p))
        pos = p
    xs = [p[0] for li in linien for p in li]
    ys = [p[1] for li in linien for p in li]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    waagrecht = sorted({a[1] for a, b in linien if abs(a[1] - b[1]) < 1e-6 and abs(a[0] - b[0]) > 5}, reverse=True)
    baender = [(waagrecht[i + 1], waagrecht[i]) for i in range(0, len(waagrecht), 2)]     # Leiste, 6 Platinen, Leiste
    print(f'Umriss im Gerber: x {x0:.2f} … {x1:.2f}, y {y0:.2f} … {y1:.2f} mm')
    pruefe(len(baender) == N + 2, f'Gerber-Umriss: 2 Randleisten und {len(baender) - 2} Decoder')
    decoder = baender[1:-1]

    # ---- Anzahl, Bezeichner, BOM
    panel, einzel = cpl('wagendecoder_panel_cpl_v4.csv'), cpl('wagendecoder_cpl_jlcpcb.csv')
    refs = [t[0] for t in panel]
    soll = {f'{t[0]}_{i}' for t in einzel for i in range(1, N + 1)}
    pruefe(len(panel) == N * len(einzel), f'Platzierungen: {len(panel)} = {N} × {len(einzel)}')
    pruefe(len(set(refs)) == len(refs) and set(refs) == soll, 'Bezeichner eindeutig und vollständig (…_1 bis …_6)')
    bom_p = {z['LCSC Part #']: z['Designator'].split(',') for z in lies('wagendecoder_panel_bom_v2.csv')}
    bom_e = {z['LCSC Part #']: z['Designator'].split(',') for z in lies('wagendecoder_bom_jlcpcb.csv')}
    pruefe(bom_p.keys() == bom_e.keys() and all(
        sorted(bom_p[k]) == sorted(f'{r}_{i}' for r in bom_e[k] for i in range(1, N + 1)) for k in bom_e),
        f'BOM: {len(bom_p)} Positionen, je das {N}-Fache der Einzelplatine')
    pruefe(all(int(z['Quantity']) == len(z['Designator'].split(',')) for z in lies('wagendecoder_panel_bom_v2.csv')),
           'BOM: Mengenspalte stimmt mit der Zahl der Bezeichner überein')
    pruefe(Counter(r for v in bom_p.values() for r in v) == Counter(refs), 'BOM und CPL enthalten dieselben Bezeichner')

    # ---- Pads der Panel-Platine gegen Gerber
    with tempfile.TemporaryDirectory() as tmp:
        skript, js = os.path.join(tmp, 'a.py'), os.path.join(tmp, 'a.json')
        with open(skript, 'w', encoding='utf-8') as f:
            f.write(AUSLESEN)
        r = subprocess.run([KICAD_PY, '-I', skript, PCB, js], capture_output=True, text=True)
        if not os.path.isfile(js):
            raise SystemExit(r.stdout + r.stderr)
        with open(js) as f:
            teile = json.load(f)
    blitze = {(round(int(x) / 1e6, 3), round(int(y) / 1e6, 3))
              for x, y in re.findall(r'^X(-?\d+)Y(-?\d+)D03\*', kupfer, re.M)}
    pads = [p for r in refs for p in teile[r]['pads']]
    fehlt = [p for p in pads if (round(p[1], 3), round(p[2], 3)) not in blitze]
    pruefe(not fehlt, f'{len(pads) - len(fehlt)} von {len(pads)} Pads liegen im Gerber F_Cu an derselben Stelle')

    # ---- Lage: Mitte und alle Pads im richtigen Decoder, Teil sitzt auf seinen Pads
    falsch, daneben = [], []
    for ref, x, y, rot, lage in panel:
        i = int(ref.rsplit('_', 1)[1])
        u, o = decoder[i - 1]
        pp = teile[ref]['pads']
        l, un, re_, ob = min(p[3] for p in pp), min(p[4] for p in pp), max(p[5] for p in pp), max(p[6] for p in pp)
        if not (lage == 'Top' and x0 < x < x1 and u < y < o and x0 < l and re_ < x1 and u < un and ob < o):
            falsch.append(ref)
        if not (l < x < re_ and un < y < ob):
            daneben.append(ref)
    pruefe(not falsch, f'alle Teile samt Pads im eigenen Decoderumriss, keines auf Randleiste oder Gasse {falsch}')
    pruefe(not daneben, f'jede CPL-Position liegt auf den Pads ihres Bauteils {daneben}')

    # ---- Drehung und Versatz gegenüber der Einzelplatine
    e = {t[0]: t for t in einzel}
    ok = True
    for ref, x, y, rot, _ in panel:
        r, i = ref.rsplit('_', 1)
        ok &= abs(x - e[r][1]) < TOL and abs(y - (e[r][2] - 7 - 10 * (int(i) - 1))) < TOL and rot == e[r][3]
    pruefe(ok, 'Drehungen wie Einzelplatine, Versatz 7 mm + 10 mm je Kopie')
    d = {t[0]: t for t in panel}
    for r in ('U1', 'U2'):
        p1 = [next((p[1] - d[f'{r}_{i}'][1], p[2] - d[f'{r}_{i}'][2]) for p in teile[f'{r}_{i}']['pads'] if p[0] == '1')
              for i in range(1, N + 1)]
        gleich = all(abs(a[0] - p1[0][0]) < TOL and abs(a[1] - p1[0][1]) < TOL for a in p1)
        k = (d[f'{r}_1'][3] - teile[f'{r}_1']['rot']) % 360
        pruefe(gleich, f'{r}: Pin 1 bei allen 6 Kopien {"links" if p1[0][0] < 0 else "rechts"} '
                       f'{"oben" if p1[0][1] > 0 else "unten"} ({p1[0][0]:+.2f}/{p1[0][1]:+.2f} mm), '
                       f'CPL {d[f"{r}_1"][3]:.0f}° (Korrektur +{k:.0f}°)')

    # ---- Drehung gegen die JLCPCB-Bibliothek
    verdreht, n = [], 0
    for ref, x, y, rot, _ in panel:
        r = ref.split('_')[0]
        lib = JLC_NULLLAGE.get(r) or JLC_NULLLAGE.get(r[0])
        if not lib:
            continue                      # Widerstände und Kondensatoren: ungepolt
        n += 1
        for pin, (px, py) in lib[1].items():
            q = next(p for p in teile[ref]['pads'] if p[0] == pin)
            soll_w = math.degrees(math.atan2(q[2] - y, q[1] - x))
            ist_w = math.degrees(math.atan2(py, px)) + rot
            if abs((ist_w - soll_w + 180) % 360 - 180) > 20:
                verdreht.append(ref)
                break
    pruefe(not verdreht, f'Drehung passt zur JLCPCB-Nulllage bei {n - len(verdreht)} von {n} gepolten Teilen {verdreht}')

    # ---- Lage der Pins: JLCPCB-Pins nach Drehung und Verschiebung gegen die Pads
    # Padmitten weichen je nach Bibliothek etwas ab (längere Pads); verglichen wird deshalb der Mittelwert über die Pins.
    groesste, schief = {}, []
    for ref, x, y, rot, _ in panel:
        r = ref.split('_')[0]
        lib = JLC_NULLLAGE.get(r) or JLC_NULLLAGE.get(r[0])
        if not lib:
            continue
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        ab = []
        for pin, (px, py) in lib[1].items():
            q = next(p for p in teile[ref]['pads'] if p[0] == pin)
            ab.append((x + px * c - py * s - q[1], y + px * s + py * c - q[2]))
        a = math.hypot(sum(v[0] for v in ab) / len(ab), sum(v[1] for v in ab) / len(ab))
        groesste[r] = max(groesste.get(r, 0), a)
        if a > 0.15:
            schief.append(ref)
    pruefe(not schief, 'JLCPCB-Pins liegen im Mittel höchstens 0,15 mm neben den Pads: '
           + ', '.join(f'{r} {a:.2f}' for r, a in sorted(groesste.items())) + f' {schief}')

    # ---- Bild
    fig, ax = plt.subplots(figsize=(15, 21), dpi=130)
    for a, b in linien:
        ax.plot([a[0], b[0]], [a[1], b[1]], color='black', lw=1.4)
    for u, o in (baender[0], baender[-1]):
        ax.add_patch(Rectangle((x0, u), x1 - x0, o - u, fc='#e4e4e4', ec='none', zorder=0))
        ax.text((x0 + x1) / 2, (u + o) / 2, 'Randleiste – hier darf kein Bauteil liegen', ha='center', va='center',
                fontsize=13, color='#666666')
    for i, (u, o) in enumerate(decoder, 1):
        ax.add_patch(Rectangle((x0, u), x1 - x0, o - u, fc='#eef6ee', ec='none', zorder=0))
        ax.text(x0 - 0.6, (u + o) / 2, f'Decoder {i}', rotation=90, ha='right', va='center', fontsize=12)
    for ref, x, y, rot, _ in panel:
        for p in teile[ref]['pads']:
            eins = p[0] == '1' and ref[0] in 'UQD'
            ax.add_patch(Rectangle((p[3], p[4]), p[5] - p[3], p[6] - p[4], fc='#d62728' if eins else '#d9b45b',
                                   ec='none', alpha=1 if eins else 0.75, zorder=2))
        ax.plot(x, y, '+', color='#1f3fbf', ms=7, mew=1.3, zorder=4)
        ax.annotate(ref, (x, y), xytext=(0, 3), textcoords='offset points', ha='center', va='bottom', fontsize=6.3,
                    zorder=5, bbox=dict(fc='white', ec='none', alpha=0.75, pad=0.3))
    ax.plot(x0, y0, 'o', color='#d62728', ms=9, zorder=6, clip_on=False)
    ax.annotate(f'untere linke Ecke X{x0:.0f} / Y{y0:.0f}', (x0, y0), xytext=(4, -16), textcoords='offset points',
                fontsize=11, color='#d62728')
    ax.set_xlim(x0 - 2.5, x1 + 1)
    ax.set_ylim(y0 - 2, y1 + 1)
    ax.set_aspect('equal')
    ax.set_xlabel('X in mm (Gerber-Koordinaten)')
    ax.set_ylabel('Y in mm (Gerber-Koordinaten)')
    ax.set_title(f'Wagendecoder-Panel: Gerber-Umriss und {len(panel)} CPL-Positionen (blau +)\n'
                 'gelb = Pads, rot = Pin 1 von U1, U2, Q1–Q3 und Kathode der Dioden', fontsize=14)
    fig.tight_layout()
    fig.savefig(BILD)
    print('Bild:', os.path.relpath(BILD, PROJ))
    if fehler:
        raise SystemExit(f'{len(fehler)} Prüfungen fehlgeschlagen')


if __name__ == '__main__':
    main()
