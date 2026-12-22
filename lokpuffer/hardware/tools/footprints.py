"""Eigene Footprints des Lokpuffers (Bibliothek lib/lokpuffer.pretty): Handlöt-Varianten.

Für Bauteile, zu denen KiCad keine HandSolder-Variante mitbringt, wird der Standard-Footprint
kopiert und jedes Pad nach außen verlängert (VERL mm). Die Lage der Bauteilanschlüsse bleibt gleich,
nur das Kupfer reicht weiter heraus – Platz für die Lötspitze.
Courtyard: neu als Rechteck um Pads und Gehäuse (+0,25 mm). Bestückungsdruck-Linien, die jetzt
ein Pad berühren würden, fallen weg.
"""
import os

from kicad_gen import uid
from kicad_pfad import kicad_share
from sexpr import Sym, dump, find, findall, parse

VERL = 0.4

# Name der Kopie: (Bibliothek, Standard-Footprint)
KOPIEN = {
    'D_SOD-123_Hand': ('Diode_SMD', 'D_SOD-123'),
    'L_Sunlord_SWPA4030S_Hand': ('Inductor_SMD', 'L_Sunlord_SWPA4030S'),
}


def _zahl(v):
    return Sym(f'{round(v, 4):g}')


def _pkt(node):
    return float(node[1]), float(node[2])


def verlaengern(quelle, name, d=VERL):
    root = parse(open(quelle, encoding='utf-8').read())[0]
    root[1] = name
    pads = []
    for p in findall(root, 'pad'):
        if str(p[2]) != 'smd':
            continue
        at, size = find(p, 'at'), find(p, 'size')
        x, y = _pkt(at)
        w, h = _pkt(size)
        if abs(x) >= abs(y):                     # Pads links/rechts → in x verlängern
            s = 1 if x > 0 else -1
            x, w = x + s * d / 2, w + d
        else:
            s = 1 if y > 0 else -1
            y, h = y + s * d / 2, h + d
        at[1], at[2] = _zahl(x), _zahl(y)
        size[1], size[2] = _zahl(w), _zahl(h)
        pads.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        u = find(p, 'uuid')
        if u:
            u[1] = uid(f'fp/{name}/pad/{p[1]}')

    def lage(n):
        la = find(n, 'layer')
        return la[1] if la else ''

    def beruehrt(n):
        pts = [_pkt(find(n, k)) for k in ('start', 'end') if find(n, k)]
        if len(pts) != 2:
            return False
        (x1, y1), (x2, y2) = pts
        for a0, b0, a1, b1 in pads:
            m = 0.2                                    # Abstand Druck ↔ Pad
            if max(x1, x2) >= a0 - m and min(x1, x2) <= a1 + m and max(y1, y2) >= b0 - m and min(y1, y2) <= b1 + m:
                return True
        return False

    # Gehäuse aus der Fab-Lage
    fab = [_pkt(find(n, k)) for n in root[1:] if isinstance(n, list) and lage(n) == 'F.Fab'
           for k in ('start', 'end') if find(n, k)]
    xs = [v for a0, _, a1, _ in pads for v in (a0, a1)] + [x for x, _ in fab]
    ys = [v for _, b0, _, b1 in pads for v in (b0, b1)] + [y for _, y in fab]
    x0, x1 = round(min(xs) - 0.25, 2), round(max(xs) + 0.25, 2)
    y0, y1 = round(min(ys) - 0.25, 2), round(max(ys) + 0.25, 2)

    neu = []
    for n in root:
        if isinstance(n, list) and n and n[0] in ('fp_line', 'fp_rect', 'fp_poly', 'fp_arc'):
            if lage(n) == 'F.CrtYd':
                continue
            if lage(n) == 'F.SilkS' and beruehrt(n):
                continue
        neu.append(n)
    neu.append([Sym('fp_rect'), [Sym('start'), _zahl(x0), _zahl(y0)], [Sym('end'), _zahl(x1), _zahl(y1)],
                [Sym('stroke'), [Sym('width'), Sym('0.05')], [Sym('type'), Sym('default')]],
                [Sym('fill'), Sym('no')], [Sym('layer'), 'F.CrtYd'], [Sym('uuid'), uid(f'fp/{name}/crtyd')]])
    for n in neu:
        if isinstance(n, list) and n and n[0] == 'descr':
            n[1] = str(n[1]) + f' – Pads für Handlötung um {d} mm verlängert (Lokpuffer)'
    return neu


def alle(ordner):
    os.makedirs(ordner, exist_ok=True)
    for name, (lib, quelle) in KOPIEN.items():
        fp = verlaengern(os.path.join(kicad_share(), 'footprints', lib + '.pretty', quelle + '.kicad_mod'), name)
        with open(os.path.join(ordner, name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(dump(fp) + '\n')
    return len(KOPIEN)
