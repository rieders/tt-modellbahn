"""Eigene Footprints der Trägerplatine (Bibliothek lib/traeger.pretty).

Geschrieben im KiCad-8-Format; gen.py stuft die Bibliothek danach per
`kicad-cli fp upgrade` auf das KiCad-10-Format hoch.

Quellen:
- T-Display S3: LilyGO-Maße (Pin 1 24,00 mm ab USB-Kante, Raster 2,54, Reihen 22,86),
  am eigenen V1.2-Board nachgemessen (teststand/docs/prototyp_tdisplay_s3.md)
- Pololu #4037: Maßzeichnung md41b (Reihen 12,70 mm, Pins 1,27 mm vom Rand), Pinout-Foto 0J11427
- Adafruit INA219 #904: Fab-Print / Eagle-Datei (1,0" x 0,8", Löcher 0,1" vom Rand, Leiste 0,1" vom Rand)
- LM2596-Modul: Lochbild 39,75 x 17,5 mm (Mittel aus D-SUN 39,50 x 17,15, GrabCAD 40,0 x 17,8, Messung 39,96 x 17,60)
- PFRA 160: Datenblatt FREI/ESKA (RM 5,1 mm, Körper max. 7,4 x 3,1 mm)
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


# ------------------------------------------------------------------ Pololu DRV8876 #4037
def pololu():
    """Ursprung = Pin 1 (VIN). Draufsicht, Ende VIN/VM hinten (−y): rechte Reihe 1–7 (VIN, GND, OUT1, OUT2,
    IMODE, FAULT, CS) bei x = 0, linke Reihe 8–14 (VM, GND, EN, PH, PMODE, SLEEP, VREF) bei x = −12,70."""
    f = Fp('Pololu_DRV8876_Carrier',
           'Pololu DRV8876 (QFN) Carrier #4037 auf 2 x 1x7 Buchsenleisten RM 2,54, Reihenabstand 12,70 mm; '
           'Pinlage nach Pinout-Foto (VM links, VIN rechts, Bauteilseite oben)',
           'Pololu DRV8876 4037 motor driver carrier', 'through_hole')
    P, R = 2.54, 12.70
    namen_r = ['VIN', 'GND', 'OUT1', 'OUT2', 'IMODE', 'FLT', 'CS']
    namen_l = ['VM', 'GND', 'EN', 'PH', 'PMODE', 'SLP', 'VREF']
    for i in range(7):
        f.tht(str(1 + i), 0, i * P, 1.7, 1.0, 'rect' if i == 0 else 'circle')
        f.tht(str(8 + i), -R, i * P, 1.7, 1.0, 'rect' if i == 0 else 'circle')
        f.text('F.Fab', -2.6, i * P, namen_r[i], 0.6)
        f.text('F.Fab', -R + 2.6, i * P, namen_l[i], 0.6)
    for x in (0, -R):
        f.rect('F.SilkS', x - 1.33, -1.33, x + 1.33, 6 * P + 1.33, 0.12)
        f.rect('F.CrtYd', x - 1.8, -1.8, x + 1.8, 6 * P + 1.8, 0.05)
    f.rect('F.Fab', -R - 1.27, -1.27, 1.27, 6 * P + 1.27)
    f.text('F.SilkS', -R / 2, -0.2, 'DRV8876', 0.8)
    return f, (-R / 2, -2.6), (-R / 2, 6 * P + 2.6)


# ------------------------------------------------------------------ Adafruit INA219 #904
def ina219():
    """Ursprung = Pin 1 (VIN/VCC). Leiste an der Vorderkante des Moduls, Pins 1–6 nach rechts (+x):
    VIN, GND, SCL, SDA, VIN−, VIN+. Modul 25,4 x 20,32 mm ragt nach hinten (−y). Zwei Bohrungen
    Ø 2,7 mm (M2,5-Abstandsbolzen) unter den hinteren Modullöchern."""
    f = Fp('Adafruit_INA219_904',
           'Adafruit INA219 #904 (STEMMA QT) auf 1x6 Buchsenleiste RM 2,54; 2 Bohrungen M2,5 für Abstandsbolzen '
           'unter den hinteren Modullöchern (Raster 20,32 mm)',
           'Adafruit INA219 904 current sensor', 'through_hole')
    P = 2.54
    namen = ['VCC', 'GND', 'SCL', 'SDA', 'VIN-', 'VIN+']
    for i in range(6):
        f.tht(str(1 + i), i * P, 0, 1.7, 1.0, 'rect' if i == 0 else 'circle')
        f.text('F.Fab', i * P, -2.4, namen[i], 0.5)
    x0, x1, y0, y1 = -6.35, 19.05, -17.78, 2.54          # Modulumriss
    f.rect('F.SilkS', -1.33, -1.33, 5 * P + 1.33, 1.33, 0.12)
    f.rect('F.CrtYd', -1.8, -1.8, 5 * P + 1.8, 1.8, 0.05)
    for lay in ('F.Fab', 'Dwgs.User'):
        f.rect(lay, x0, y0, x1, y1)
    for hx in (-3.81, 16.51):
        f.items.append(f'(pad "" np_thru_hole circle (at {hx:.3f} -15.240) (size 2.7 2.7) (drill 2.7) '
                       f'(layers "*.Cu" "*.Mask") {f._id()})')
        f.circle('F.SilkS', hx, -15.24, 2.6, 0.12)
        f.circle('F.CrtYd', hx, -15.24, 2.85, 0.05)
    f.circle('F.Fab', -3.81, 0, 1.25)
    f.circle('F.Fab', 16.51, 0, 1.25)
    f.text('F.Fab', 6.35, -8.0, 'INA219 (Modul 25,4 x 20,3)', 0.8)
    f.text('F.SilkS', 6.35, -4.2, 'INA219', 0.8)
    return f, (6.35, 2.8), (6.35, -10.0)


# ------------------------------------------------------------------ LM2596-Modul
def lm2596():
    """Ursprung = Mitte des Lochbilds 39,75 x 17,5 mm. IN links, OUT rechts, + hinten (−y).
    Pads 2,8 x 3,4 mm mit Langloch 1,4 x 2,2 mm in Querrichtung (y): ± 0,5 mm Spiel nach beiden Seiten für die
    größere Streuung des Lochabstands quer (17,15 … 17,8 mm). Längs (39,50 … 40,0 mm) gibt die Lochbreite
    1,4 mm bei Stift 0,64 mm (Diagonale 0,9 mm) je Loch ± 0,25 mm Spiel. Restring 0,7 / 0,6 mm."""
    f = Fp('LM2596_Modul',
           'LM2596-Step-down-Modul 43,2 x 21,1 mm, Lochbild 39,75 x 17,5 mm, Langlöcher 1,4 x 2,2 mm '
           '(± 0,5 mm quer, ± 0,25 mm längs), Pads 2,8 x 3,4 mm; Höhe 14 mm',
           'LM2596 DC-DC step down module', 'through_hole')
    dx, dy = 39.75 / 2, 17.5 / 2
    for num, x, y in (('1', -dx, -dy), ('2', -dx, dy), ('3', dx, -dy), ('4', dx, dy)):
        f.tht(num, x, y, (2.8, 3.4), (1.4, 2.2), 'oval')
    for lay in ('F.Fab', 'Dwgs.User'):
        f.rect(lay, -43.2 / 2, -21.1 / 2, 43.2 / 2, 21.1 / 2)
    f.rect('F.SilkS', -43.2 / 2 - 0.12, -21.1 / 2 - 0.12, 43.2 / 2 + 0.12, 21.1 / 2 + 0.12, 0.12)
    f.rect('F.CrtYd', -43.2 / 2 - 0.3, -21.1 / 2 - 0.3, 43.2 / 2 + 0.3, 21.1 / 2 + 0.3, 0.05)
    for t, x, y in (('IN+', -dx + 4.2, -dy), ('IN-', -dx + 4.2, dy), ('OUT+', dx - 4.6, -dy), ('OUT-', dx - 4.6, dy)):
        f.text('F.SilkS', x, y, t, 1.0)
    f.text('F.SilkS', 0, 0, 'LM2596 – vor dem Einstecken auf 5,2 V', 1.0)
    return f, (0, -21.1 / 2 - 1.6), (0, 21.1 / 2 + 1.6)


# ------------------------------------------------------------------ PTC radial
def ptc():
    """Ursprung = Pad 1. Rückstellende Sicherung radial, RM 5,08 (PFRA 160: RM 5,1, Körper 7,4 x 3,1)."""
    f = Fp('PTC_Radial_P5.08mm_W8.0mm', 'PTC rückstellend radial, RM 5,08 mm, Körper max. 8,0 x 3,2 mm (PFRA 160)',
           'PTC polyfuse radial PFRA', 'through_hole')
    f.tht('1', 0, 0, 1.8, 1.0, 'rect')
    f.tht('2', 5.08, 0, 1.8, 1.0)
    f.rect('F.Fab', 2.54 - 4.0, -1.6, 2.54 + 4.0, 1.6)
    f.rect('F.SilkS', 2.54 - 4.12, -1.72, 2.54 + 4.12, 1.72, 0.12)
    f.rect('F.CrtYd', 2.54 - 4.4, -2.0, 2.54 + 4.4, 2.0, 0.05)
    return f, (2.54, -2.8), (2.54, 2.8)


def alle(ordner):
    os.makedirs(ordner, exist_ok=True)
    fns = (tdisplay, dc005c, pololu, ina219, lm2596, ptc)
    for fn in fns:
        f, ref, val = fn()
        f.write(ordner, ref, val)
    return len(fns)
