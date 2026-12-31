"""Eigene Footprints der Trägerplatine (Bibliothek lib/traeger.pretty).

Geschrieben im KiCad-8-Format; gen.py stuft die Bibliothek danach per
`kicad-cli fp upgrade` auf das KiCad-10-Format hoch.

Quellen:
- T-Display S3: LilyGO-Maße (Pin 1 24,00 mm ab USB-Kante, Raster 2,54, Reihen 22,86),
  am eigenen V1.2-Board nachgemessen (teststand/docs/prototyp_tdisplay_s3.md)
- HFD4/5-SR: Hongfa-Datenblatt, Lötbild Typ S (Pads 0,8 × 2,15, Reihen 6,35 mm,
  Spalten 3,2/2,2/2,2). Datenblatt zeigt die Unterseite, hier Draufsicht.
- DC-005C-20A: Datenblatt und EasyEDA-Footprint C84007. Das Lötbild ist mit „Copper-side view“ beschriftet, zeigt aber
  die Bestückungsseite (Front- und Seitenansicht, EasyEDA): NICHT spiegeln, Pad 3 liegt links.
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

    def poly(self, layer, punkte, w=0.1):
        pts = ' '.join(f'(xy {x:.3f} {y:.3f})' for x, y in punkte)
        self.items.append(f'(fp_poly (pts {pts}) (stroke (width {w}) (type solid)) (fill none) '
                          f'(layer "{layer}") {self._id()})')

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

    def smd(self, num, x, y, sx, sy):
        self.items.append(f'(pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {sx} {sy}) '
                          f'(layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15) {self._id()})')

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
        body = [f'(footprint "{self.name}" (version 20240108) (generator "traeger_gen") (generator_version "1")',
                '(layer "F.Cu")', f'(descr "{self.descr}")', f'(tags "{self.tags}")',
                *self.text_fields(ref_xy, val_xy), f'(attr {self.attr})',
                f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {_u(self.name, "fabref")} {FONT})',
                *self.items, ')']
        with open(os.path.join(ordner, self.name + '.kicad_mod'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n  '.join(body) + '\n')


# ------------------------------------------------------------------ T-Display S3
def tdisplay():
    """Ursprung = P1-1. Draufsicht auf die Displayseite, USB-C unten (+y), Pins 2…12 nach oben (−y).
    P1 (Pins 1–12) links bei x = 0, P2 (Pins 13–24) rechts bei x = 22,86."""
    f = Fp('T-Display-S3_Buchsenleisten',
           'LilyGO T-Display S3 auf 2 x 12 Buchsenleisten RM 2,54, Reihenabstand 22,86 mm; '
           'Pin 1 24,00 mm ab USB-Kante (nachgemessen V1.2); Antennen-Freiraum als Sperrfläche',
           'LilyGO T-Display S3 ESP32-S3 Buchsenleiste', 'through_hole')
    P, R = 2.54, 22.86
    usb = 24.00                      # USB-Platinenkante (y)
    ende = usb - 61.05               # Antennenende V1.2 (LilyGO-Modell 60,78)
    cx = R / 2
    for i in range(12):
        f.tht(str(1 + i), 0, -i * P, 1.7, 1.0, 'rect' if i == 0 else 'circle')
        f.tht(str(13 + i), R, -i * P, 1.7, 1.0, 'rect' if i == 0 else 'circle')
    # Buchsenleisten (Silk)
    for x in (0, R):
        f.rect('F.SilkS', x - 1.33, -11 * P - 1.33, x + 1.33, 1.33, 0.12)
    f.line('F.SilkS', -1.9, 1.9, -1.9, 0.0, 0.12)        # Pin-1-Marke
    f.line('F.SilkS', -1.9, 1.9, -0.6, 1.9, 0.12)
    # Platine, USB-Buchse, Löcher, Display (Fab und Zeichnung)
    for lay in ('F.Fab', 'Dwgs.User'):
        f.rect(lay, cx - 25.51 / 2, ende, cx + 25.51 / 2, usb)
        f.rect(lay, cx - 8.95 / 2, usb, cx + 8.95 / 2, usb + 3.5)
    for dx in (-10.01, 10.01):
        f.circle('F.Fab', cx + dx, usb - (60.78 - 3.12), 0.95)
    f.rect('F.Fab', cx - 22.70 / 2, usb - 54.90, cx + 22.70 / 2, usb - 12.18)
    f.text('F.Fab', cx, usb + 1.8, 'USB-C', 0.8)
    f.text('F.Fab', cx, usb - 57.5, 'Antenne', 0.8)
    # Courtyard nur um die Leisten (darunter dürfen flache SMD-Teile liegen)
    for x in (0, R):
        f.rect('F.CrtYd', x - 1.8, -11 * P - 1.8, x + 1.8, 1.8, 0.05)
    # Antennen-Freiraum: kein Kupfer ab 53 mm von der USB-Kante bis 2 mm über das Platinenende
    a = usb - 53.0
    f.keepout('Antenne_T-Display', [(cx - 14, a), (cx + 14, a), (cx + 14, ende - 2), (cx - 14, ende - 2)])
    # Rückseite an der USB-Kante: Akkustecker JST 1,25 und I2C-Buchse (4-pol.), evtl. höher als 3,5 mm.
    # Vorläufig keine Bauteile darunter (Leiterbahnen erlaubt), bis die Höhe nachgemessen ist.
    j = usb - 11.0
    f.keepout('JST-Stecker_T-Display', [(cx - 13.3, usb + 0.5), (cx + 13.3, usb + 0.5), (cx + 13.3, j), (cx - 13.3, j)],
              nur_bauteile=True)
    f.rect('F.Fab', cx - 12.5, usb - 6.5, cx + 12.5, usb)
    f.text('F.Fab', cx, usb - 3.2, 'JST (Rückseite T-Display)', 0.7)
    return f, (cx, usb + 5), (cx, -5 * P)


# ------------------------------------------------------------------ HFD4/5-SR
def hfd4():
    """Ursprung = Gehäusemitte. Pin 1 (Spule +) unten links, Pins 1–4 unten, 5–8 oben (8 über 1)."""
    f = Fp('Relay_DPDT_Hongfa_HFD4-SR',
           'Hongfa HFD4 DPDT-Signalrelais, SMD Typ S, 10 x 6,5 mm; Lötbild nach Datenblatt',
           'relay DPDT Hongfa HFD4 SMD', 'smd')
    xs = [-3.8, -0.6, 1.6, 3.8]
    for i, x in enumerate(xs):
        f.smd(str(1 + i), x, 3.175, 0.8, 2.15)
        f.smd(str(8 - i), x, -3.175, 0.8, 2.15)
    f.rect('F.Fab', -5.0, -3.25, 5.0, 3.25)
    f.line('F.Fab', -5.0, 2.25, -4.0, 3.25)
    f.line('F.SilkS', -5.12, -2.0, -5.12, 2.0)
    f.line('F.SilkS', 5.12, -2.0, 5.12, 2.0)
    f.line('F.SilkS', -5.12, 2.0, -4.5, 2.0)
    f.circle('F.SilkS', -4.6, 4.7, 0.15, 0.3)           # Pin-1-Punkt
    f.rect('F.CrtYd', -5.4, -4.55, 5.4, 4.55, 0.05)
    return f, (0, -5.6), (0, 5.8)


# ------------------------------------------------------------------ DC-005C
def dc005c():
    """Ursprung = Mitte der Steckeröffnung an der Vorderkante. Buchse zeigt nach −y (Platinenrand).
    Pin 1 = Mittelstift (+), Pin 2 = Hülse, Pin 3 = Schaltkontakt
    (Draufsicht, Öffnung oben: links der Achse)."""
    f = Fp('DC-005C', 'Hohlbuchse DC-005C-20A 5,5/2,1 mm, liegend THT; Lötbild nach Datenblatt',
           'DC jack barrel 5.5 2.1 DC-005', 'through_hole')
    f.tht('1', 0, 13.55, (2.6, 1.9), (1.6, 0.9), 'rect')
    f.tht('2', 0, 6.90, (2.6, 1.9), (1.6, 0.9), 'oval')
    f.tht('3', -4.70, 11.00, (1.9, 2.6), (0.9, 1.6), 'oval')
    f.rect('F.Fab', -4.5, 0, 4.5, 14.2)
    f.line('F.SilkS', -4.62, -0.12, 4.62, -0.12)
    f.line('F.SilkS', -4.62, -0.12, -4.62, 9.3)
    f.line('F.SilkS', -4.62, 14.32, 4.62, 14.32)
    f.line('F.SilkS', 4.62, -0.12, 4.62, 14.32)
    # Nur im Bereich von Pad 3 bis −6,15, sonst Überlappung mit dem Schraubenloch H1
    f.poly('F.CrtYd', [(-5.0, -0.5), (5.0, -0.5), (5.0, 14.7), (-6.15, 14.7), (-6.15, 9.2), (-5.0, 9.2)], 0.05)
    f.text('F.Fab', 0, 2.0, 'Stecker', 0.8)
    return f, (0, -1.6), (0, 16)


def alle(ordner):
    os.makedirs(ordner, exist_ok=True)
    for fn in (tdisplay, hfd4, dc005c):
        f, ref, val = fn()
        f.write(ordner, ref, val)
    return 3
