"""Eigene Symbole Rev M (Bibliothek `traeger`): T-Display S3, Pololu DRV8876, Adafruit INA219, LM2596-Modul."""
from sexpr import Sym as S

FONT = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
FONT_HIDE = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]], [S('hide'), S('yes')]]


def prop(name, val, x=0, y=0, hide=False):
    return [S('property'), name, val, [S('at'), x, y, 0], FONT_HIDE if hide else FONT]


def pin(etype, x, y, ang, name, num, length=2.54, hide=False, shape='line'):
    p = [S('pin'), S(etype), S(shape), [S('at'), x, y, ang], [S('length'), length]]
    if hide:
        p.append(S('hide'))
    p += [[S('name'), name, FONT], [S('number'), num, FONT]]
    return p


def rect(x0, y0, x1, y1):
    return [S('rectangle'), [S('start'), x0, y0], [S('end'), x1, y1],
            [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]],
            [S('fill'), [S('type'), S('background')]]]


def symbol(name, ref, value, fp, desc, body, pins, pin_names_offset=1.016):
    return [S('symbol'), name, [S('pin_names'), [S('offset'), pin_names_offset]],
            [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            prop('Reference', ref, 0, 0), prop('Value', value, 0, -2.54),
            prop('Footprint', fp, hide=True), prop('Datasheet', '~', hide=True),
            prop('Description', desc, hide=True),
            [S('symbol'), f'{name}_0_1'] + body,
            [S('symbol'), f'{name}_1_1'] + pins]


# ------------------------------------------------------------------ T-Display S3 (wie Rev A)
TD_P1 = ['3V3', 'GND', 'GND', 'NC', 'IO16', 'IO21', 'IO17', 'IO18', 'IO44', 'IO43', 'GND', 'GND']
TD_P2 = ['+5V', 'GND', 'NC', 'NC', 'IO13', 'IO12', 'IO11', 'IO10', 'IO3', 'IO2', 'IO1', '3V3']


def tdisplay():
    """P1 = Pins 1–12, P2 = Pins 13–24 (P2-1 = 13). Stiftleisten siehe docs/prototyp_tdisplay_s3.md."""
    pins = []
    for i, n in enumerate(TD_P1):
        t = 'power_out' if (n == '3V3') else ('passive' if n in ('GND', 'NC') else 'bidirectional')
        if n == 'NC':
            t = 'no_connect'
        pins.append(pin(t, -15.24, 13.97 - i * 2.54, 0, f'P1.{i + 1} {n}', str(i + 1)))
    for i, n in enumerate(TD_P2):
        t = {'+5V': 'power_in', '3V3': 'passive', 'GND': 'passive', 'NC': 'no_connect'}.get(n, 'bidirectional')
        pins.append(pin(t, 15.24, 13.97 - i * 2.54, 180, f'{n} P2.{i + 1}', str(i + 13)))
    return symbol('T-Display-S3', 'U', 'LilyGO T-Display S3',
                  'traeger:T-Display-S3_Buchsenleisten',
                  'LilyGO T-Display S3 (ESP32-S3, 1,9"-TFT), gesteckt auf 2 × 12-pol. Buchsenleisten',
                  [rect(-12.7, 16.51, 12.7, -16.51)], pins)


# ------------------------------------------------------------------ Module
def modul(name, ref, value, fp, desc, links, rechts):
    """Rechteck-Symbol für gesteckte Module: links/rechts = Liste (Nummer, Name)."""
    n = max(len(links), len(rechts))
    h = n * 2.54 / 2 + 1.27
    pins = []
    for i, (num, nm) in enumerate(links):
        pins.append(pin('passive', -12.7, round(h - 2.54 - i * 2.54, 3), 0, nm, num))
    for i, (num, nm) in enumerate(rechts):
        pins.append(pin('passive', 12.7, round(h - 2.54 - i * 2.54, 3), 180, nm, num))
    return symbol(name, ref, value, fp, desc, [rect(-10.16, h, 10.16, -h)], pins)


def pololu():
    """Pololu #4037, Draufsicht (Bauteilseite), Ende VIN/VM hinten: rechte Reihe 1–7 ab VIN,
    linke Reihe 8–14 ab VM (Pinout-Foto pololu.com, Bild 0J11427)."""
    return modul('Pololu_DRV8876', 'A', 'Pololu DRV8876 #4037', 'traeger:Pololu_DRV8876_Carrier',
                 'Pololu DRV8876 (QFN) Motortreiber-Träger #4037, gesteckt auf 2 × 1×7',
                 [('8', 'VM'), ('9', 'GND'), ('10', 'EN/IN1'), ('11', 'PH/IN2'), ('12', 'PMODE'),
                  ('13', '~{SLEEP}'), ('14', 'VREF')],
                 [('1', 'VIN'), ('2', 'GND'), ('3', 'OUT1'), ('4', 'OUT2'), ('5', 'IMODE'),
                  ('6', '~{FAULT}'), ('7', 'CS')])


def ina219():
    """Adafruit #904: Leiste von links (Bauteilseite, Leiste vorn) VIN, GND, SCL, SDA, VIN−, VIN+."""
    return modul('Adafruit_INA219', 'A', 'Adafruit INA219 #904', 'traeger:Adafruit_INA219_904',
                 'Adafruit INA219 Strommesser #904 (Shunt 0,1 Ohm, I2C 0x40), gesteckt auf 1×6',
                 [('1', 'VIN(3-5V)'), ('2', 'GND'), ('3', 'SCL'), ('4', 'SDA')],
                 [('6', 'VIN+'), ('5', 'VIN-')])


def lm2596():
    return modul('LM2596_Modul', 'U', 'LM2596-Modul', 'traeger:LM2596_Modul',
                 'Step-down-Modul LM2596 (43 x 21 mm), auf 4 Stiften eingelötet, Ausgang auf 5,2 V einstellen',
                 [('1', 'IN+'), ('2', 'IN-')], [('3', 'OUT+'), ('4', 'OUT-')])


def library():
    return {'traeger': {'T-Display-S3': tdisplay(), 'Pololu_DRV8876': pololu(), 'Adafruit_INA219': ina219(),
                        'LM2596_Modul': lm2596()}}


def library_file(lib):
    syms = {k: (v(lib) if callable(v) else v) for k, v in library()['traeger'].items()}
    return [S('kicad_symbol_lib'), [S('version'), 20231120], [S('generator'), 'kicad_symbol_editor'],
            [S('generator_version'), '8.0']] + list(syms.values())
