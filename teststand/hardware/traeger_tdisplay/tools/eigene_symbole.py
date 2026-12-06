"""Eigene Symbole (Bibliothek `traeger`): DRV8874PWP, T-Display S3, AO4407A."""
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


def drv8874():
    L, R = -10.16, 10.16
    pins = [
        pin('input', L, 7.62, 0, 'EN/IN1', '1'),
        pin('input', L, 5.08, 0, 'PH/IN2', '2'),
        pin('input', L, 2.54, 0, '~{SLEEP}', '3'),
        pin('input', L, -2.54, 0, 'PMODE', '16'),
        pin('input', L, -5.08, 0, 'IMODE', '7'),
        pin('input', L, -7.62, 0, 'VREF', '5'),
        pin('power_in', R, 10.16, 180, 'VM', '11'),
        pin('passive', R, 7.62, 180, 'VCP', '12'),
        pin('passive', R, 5.08, 180, 'CPH', '13'),
        pin('passive', R, 2.54, 180, 'CPL', '14'),
        pin('output', R, -2.54, 180, 'OUT1', '8'),
        pin('output', R, -5.08, 180, 'OUT2', '10'),
        pin('open_collector', R, -7.62, 180, '~{FAULT}', '4'),
        pin('output', R, -10.16, 180, 'IPROPI', '6'),
        pin('power_in', -2.54, -15.24, 90, 'PGND', '9'),
        pin('power_in', 0, -15.24, 90, 'GND', '15'),
        pin('passive', 2.54, -15.24, 90, 'PAD', '17'),
    ]
    return symbol('DRV8874PWP', 'U', 'DRV8874PWPR',
                  'Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias',
                  'H-Brücke 37 V / 6 A mit IPROPI und ITRIP-Stromregelung (TI DRV8874)',
                  [rect(-7.62, 12.7, 7.62, -12.7)], pins)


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


def ao4407a():
    # Grafik angelehnt an Transistor_FET:TP0610T, Pins für SO-8: S = 1–3, G = 4, D = 5–8
    body = [
        [S('polyline'), [S('pts'), [S('xy'), 0.254, 0], [S('xy'), -2.54, 0]],
         [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 0.254, 1.905], [S('xy'), 0.254, -1.905]],
         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 0.762, -1.27], [S('xy'), 0.762, -2.286]],
         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 0.762, 0.508], [S('xy'), 0.762, -0.508]],
         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 0.762, 2.286], [S('xy'), 0.762, 1.27]],
         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 2.54, 2.54], [S('xy'), 2.54, 1.778], [S('xy'), 0.762, 1.778]],
         [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 2.54, -2.54], [S('xy'), 2.54, -1.778], [S('xy'), 0.762, -1.778]],
         [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 0.762, 0], [S('xy'), 2.54, 0], [S('xy'), 2.54, -1.778]],
         [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
        [S('polyline'), [S('pts'), [S('xy'), 2.286, 0], [S('xy'), 1.27, 0.381], [S('xy'), 1.27, -0.381], [S('xy'), 2.286, 0]],
         [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('fill'), [S('type'), S('outline')]]],
        [S('circle'), [S('center'), 1.651, 0], [S('radius'), 2.794],
         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('none')]]],
    ]
    pins = [pin('passive', -5.08, 0, 0, 'G', '4')]
    for i, n in enumerate(['1', '2', '3']):
        pins.append(pin('passive', 2.54, -5.08, 90, 'S', n, hide=i > 0))
    for i, n in enumerate(['5', '6', '7', '8']):
        pins.append(pin('passive', 2.54, 5.08, 270, 'D', n, hide=i > 0))
    s = symbol('AO4407A', 'Q', 'AO4407A', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
               'P-MOSFET 30 V / 12 A, SO-8 (S = 1–3, G = 4, D = 5–8)', body, pins)
    s[2] = [S('pin_names'), S('hide')]
    return s


HFD4_PINS = {'A1': '1', 'A2': '8', '11': '3', '12': '2', '14': '4', '21': '6', '22': '7', '24': '5'}


def hfd4(lib):
    """Hongfa HFD4/5-SR: Grafik von Relay:Omron_G6K-2 (KiCad 10), Pins nach Datenblatt 1–8:
    1/8 Spule, COM 3/6, NC 2/7, NO 4/5 (Ruhezustand: 3–2 und 6–7 geschlossen)."""
    def walk(n):
        out = []
        for x in n:
            if isinstance(x, list):
                if x and x[0] == 'pin':
                    x = [walk([y])[0] if isinstance(y, list) else y for y in x]
                    for y in x:
                        if isinstance(y, list) and y and y[0] in ('number', 'name') and y[1] in HFD4_PINS:
                            y[1] = HFD4_PINS[y[1]] if y[0] == 'number' else '~'
                    out.append(x)
                else:
                    out.append(walk(x))
            else:
                out.append(x)
        return out
    src = walk(lib.get('Relay:Omron_G6K-2'))
    out = [src[0], 'HFD4-SR']
    for x in src[2:]:
        if isinstance(x, list) and x and x[0] == 'symbol':
            x = [x[0], x[1].replace('Omron_G6K-2_', 'HFD4-SR_', 1)] + x[2:]
        if isinstance(x, list) and x and x[0] == 'property':
            if x[1] == 'Value':
                x = x[:2] + ['HFD4/5-SR'] + x[3:]
            elif x[1] == 'Footprint':
                x = x[:2] + ['traeger:Relay_DPDT_Hongfa_HFD4-SR'] + x[3:]
            elif x[1] == 'Description':
                x = x[:2] + ['Signalrelais DPDT 5 V, Hongfa HFD4/5-SR (Pins wie Datenblatt)'] + x[3:]
            elif x[1] == 'Datasheet':
                x = x[:2] + ['~'] + x[3:]
        out.append(x)
    return out


def library():
    return {'traeger': {'DRV8874PWP': drv8874(), 'T-Display-S3': tdisplay(), 'AO4407A': ao4407a(), 'HFD4-SR': hfd4}}


def library_file(lib):
    syms = {k: (v(lib) if callable(v) else v) for k, v in library()['traeger'].items()}
    return [S('kicad_symbol_lib'), [S('version'), 20231120], [S('generator'), 'kicad_symbol_editor'],
            [S('generator_version'), '8.0']] + list(syms.values())
