"""Eigene Footprints des Wagendecoders (Bibliothek lib/wagen.pretty).

Geschrieben im KiCad-8-Format; gen.py stuft die Bibliothek danach per
`kicad-cli fp upgrade` auf das KiCad-10-Format hoch.

"""
import os

from kicad_gen import uid

FONT = '(effects (font (size 1 1) (thickness 0.15)))'


def _u(fp, key):
    return f'(uuid "{uid("fp/" + fp + "/" + key)}")'


class Fp:
    def __init__(self, name, descr, tags, attr):
        self.name, self.descr, self.tags, self.attr = name, descr, tags, attr
        self.items = []
        self.n = 0

    def _id(self):
        self.n += 1
        return _u(self.name, str(self.n))

    def line(self, layer, x1, y1, x2, y2, w=0.12):
        self.items.append(f'(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
                          f'(stroke (width {w}) (type solid)) (layer "{layer}") {self._id()})')

    def rect(self, layer, x1, y1, x2, y2, w=0.1):
        self.items.append(f'(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
                          f'(stroke (width {w}) (type solid)) (fill none) (layer "{layer}") {self._id()})')

    def circle(self, layer, x, y, r, w=0.1):
        self.items.append(f'(fp_circle (center {x:.3f} {y:.3f}) (end {x + r:.3f} {y:.3f}) '
                          f'(stroke (width {w}) (type solid)) (fill none) (layer "{layer}") {self._id()})')

    def text(self, layer, x, y, txt, size=1.0):
        self.items.append(f'(fp_text user "{txt}" (at {x:.3f} {y:.3f} 0) (layer "{layer}") {self._id()} '
                          f'(effects (font (size {size} {size}) (thickness {size * 0.15:.3f}))))')

    def tht(self, num, x, y, size, drill, shape='circle'):
        sx, sy = size if isinstance(size, tuple) else (size, size)
        dr = f'(drill oval {drill[0]} {drill[1]})' if isinstance(drill, tuple) else f'(drill {drill})'
        self.items.append(f'(pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {sx} {sy}) {dr} '
                          f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) {self._id()})')

    def smd(self, num, x, y, sx, sy, lagen='"F.Cu" "F.Paste" "F.Mask"', form='roundrect'):
        rr = ' (roundrect_rratio 0.15)' if form == 'roundrect' else ''
        self.items.append(f'(pad "{num}" smd {form} (at {x:.3f} {y:.3f}) (size {sx} {sy}) '
                          f'(layers {lagen}){rr} {self._id()})')

    def npth(self, x, y, d):
        self.items.append(f'(pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {d} {d}) (drill {d}) '
                          f'(layers "*.Cu" "*.Mask") {self._id()})')

    def keepout(self, name, pts, nur_bauteile=False):
        """Sperrfläche: entweder kein Kupfer (Antenne) oder nur keine Bauteile (Leiterbahnen erlaubt)."""
        p = ' '.join(f'(xy {x:.3f} {y:.3f})' for x, y in pts)
        if nur_bauteile:
            lagen, regel = '"F.Cu"', ('(keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour allowed) '
                                      '(footprints not_allowed))')
        else:
            lagen, regel = '"F.Cu" "B.Cu"', ('(keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) '
                                             '(copperpour not_allowed) (footprints allowed))')
        self.items.append(
            f'(zone (net 0) (net_name "") (layers {lagen}) {self._id()} (name "{name}") (hatch edge 0.5) '
            '(connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) '
            f'{regel} (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) '
            f'(polygon (pts {p})))')

    def text_fields(self, ref_xy, val_xy):
        return [
            f'(property "Reference" "REF**" (at {ref_xy[0]:.3f} {ref_xy[1]:.3f} 0) (layer "F.SilkS") '
            f'{_u(self.name, "ref")} {FONT})',
            f'(property "Value" "{self.name}" (at {val_xy[0]:.3f} {val_xy[1]:.3f} 0) (layer "F.Fab") '
            f'{_u(self.name, "val")} {FONT})',
            f'(property "Footprint" "" (at 0 0 0) (layer "F.Fab") (hide yes) {_u(self.name, "fp")} {FONT})',
            f'(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) {_u(self.name, "ds")} {FONT})',
            f'(property "Description" "{self.descr}" (at 0 0 0) (layer "F.Fab") (hide yes) '
            f'{_u(self.name, "de")} {FONT})',
        ]

    def write(self, ordner, ref_xy, val_xy):
        body = [f'(footprint "{self.name}" (version 20240108) (generator "wagen_gen") (generator_version "1")',
                '(layer "F.Cu")', f'(descr "{self.descr}")', f'(tags "{self.tags}")',
                *self.text_fields(ref_xy, val_xy), f'(attr {self.attr})',
                f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {_u(self.name, "fabref")} {FONT})',
                *self.items, ')']
        with open(os.path.join(ordner, self.name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n  '.join(body) + '\n')


# ------------------------------------------------------------------ Wagendecoder
def testpad():
    """Testpad für Pogo-Pins (P75), Ø 1,5 mm, ohne Paste. platine.py legt es auf die Unterseite (Flip)."""
    f = Fp('Testpad_Unten_D1.5', 'Testpad D 1,5 mm (Pogo-Pin Flash-Halterung), ohne Lotpaste, Unterseite',
           'testpad pogo unterseite', 'smd exclude_from_pos_files exclude_from_bom')
    f.smd('1', 0, 0, 1.5, 1.5, '"F.Cu" "F.Mask"', 'circle')
    f.circle('F.CrtYd', 0, 0, 1.0, 0.05)
    f.circle('F.Fab', 0, 0, 0.75)
    return f, (0, -1.6), (0, 1.6)


def loetpad():
    """Lötpad oben für Litzen, 1,5 × 1,8 mm, ohne Paste (wird von Hand verzinnt)."""
    f = Fp('Loetpad_1.5x1.8', 'Lötpad Oberseite 1,5 x 1,8 mm für Litzen, ohne Lotpaste',
           'loetpad litze', 'smd exclude_from_pos_files exclude_from_bom')
    f.smd('1', 0, 0, 1.5, 1.8, '"F.Cu" "F.Mask"', 'rect')
    f.rect('F.CrtYd', -0.95, -1.1, 0.95, 1.1, 0.05)
    f.rect('F.Fab', -0.75, -0.9, 0.75, 0.9)
    return f, (0, -1.6), (0, 1.6)


def passloch():
    """Passloch für die Passstifte der Flash-Halterung, NPTH Ø 1,2 mm."""
    f = Fp('Passloch_1.2', 'Passloch NPTH 1,2 mm (Flash-Halterung)', 'passloch npth',
           'exclude_from_pos_files exclude_from_bom')
    f.npth(0, 0, 1.2)
    f.circle('F.CrtYd', 0, 0, 0.85, 0.05)
    f.circle('B.CrtYd', 0, 0, 0.85, 0.05)
    return f, (0, -1.6), (0, 1.6)


def alle(ordner):
    os.makedirs(ordner, exist_ok=True)
    for fn in (testpad, loetpad, passloch):
        f, ref, val = fn()
        f.write(ordner, ref, val)
    return 3
