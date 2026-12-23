"""Eigene Footprints der Adapterplatine (Bibliothek lib/flash.pretty).

Klasse Fp aus wagendecoder/hardware/rev1/tools/footprints.py, reduziert. gen.py stuft die Bibliothek danach
per `kicad-cli fp upgrade` auf das KiCad-10-Format hoch.
"""
import os

from kicad_gen import uid

FONT = '(effects (font (size 1 1) (thickness 0.15)))'


class Fp:
    def __init__(self, name, descr, attr='through_hole exclude_from_pos_files'):
        self.name, self.descr, self.attr, self.items = name, descr, attr, []

    def _u(self, key):
        return f'(uuid "{uid("fp/" + self.name + "/" + key)}")'

    def kreis(self, layer, r, w):
        self.items.append(f'(fp_circle (center 0 0) (end {r} 0) (stroke (width {w}) (type solid)) (fill none) '
                          f'(layer "{layer}") {self._u(str(len(self.items)))})')

    def tht(self, d, bohrung):
        self.items.append(f'(pad "1" thru_hole circle (at 0 0) (size {d} {d}) (drill {bohrung}) '
                          f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) {self._u(str(len(self.items)))})')

    def npth(self, d):
        self.items.append(f'(pad "" np_thru_hole circle (at 0 0) (size {d} {d}) (drill {d}) '
                          f'(layers "*.Cu" "*.Mask") {self._u(str(len(self.items)))})')

    def write(self, ordner):
        felder = [f'(property "{n}" "{v}" (at 0 {y} 0) (layer "{lage}") {h}{self._u(n)} {FONT})' for n, v, y, lage, h in (
            ('Reference', 'REF**', -2.2, 'F.SilkS', ''), ('Value', self.name, 2.2, 'F.Fab', ''),
            ('Datasheet', '', 0, 'F.Fab', '(hide yes) '), ('Description', self.descr, 0, 'F.Fab', '(hide yes) '))]
        body = [f'(footprint "{self.name}" (version 20240108) (generator "flash_gen") (generator_version "1")',
                '(layer "F.Cu")', f'(descr "{self.descr}")', *felder, f'(attr {self.attr})', *self.items, ')']
        with open(os.path.join(ordner, self.name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n  '.join(body) + '\n')


def alle(ordner):
    os.makedirs(ordner, exist_ok=True)
    # Pogo-Pin P75-B1: Rohr Ø 1,05 mm (gemessen 2026-12-23). JLCPCB fertigt durchkontaktierte Löcher mit +0,13/−0,08 mm;
    # 1,20 mm ergibt also mindestens 1,12 mm. Restring: (1,9 − 1,2) / 2 = 0,35 mm.
    p = Fp('Pogo_P75', 'Pogo-Pin P75 (Rohr 1,05 mm) stehend eingeloetet, Bohrung 1,20 mm')
    p.tht(1.9, 1.2)
    # Stahlstift Ø 1,0 mm als Ersatz für die gedruckten Passstifte (optional)
    s = Fp('Stahlstift_D1.0', 'Loetauge fuer Stahlstift 1,0 mm (Passstift, optional), Bohrung 1,15 mm')
    s.tht(1.9, 1.15)
    h = Fp('Zapfenloch_D2.7', 'Loch fuer die Zapfen der Bodenplatte, NPTH 2,7 mm', 'exclude_from_pos_files exclude_from_bom')
    h.npth(2.7)
    for f, r in ((p, 1.2), (s, 1.2), (h, 1.6)):
        f.kreis('F.CrtYd', r, 0.05)
        f.kreis('B.CrtYd', r, 0.05)
        f.write(ordner)
