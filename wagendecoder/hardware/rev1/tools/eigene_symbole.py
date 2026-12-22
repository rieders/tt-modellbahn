"""Eigene Symbole (Bibliothek `wagen`): NX3008NBKS (Doppel-N-MOSFET, SOT-363) als ein Symbol."""
from sexpr import Sym as S

FONT = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
FONT_HIDE = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]], [S('hide'), S('yes')]]


def prop(name, val, x=0, y=0, hide=False):
    return [S('property'), name, val, [S('at'), x, y, 0], FONT_HIDE if hide else FONT]


def pin(etype, x, y, ang, name, num, length=2.54):
    return [S('pin'), S(etype), S('line'), [S('at'), x, y, ang], [S('length'), length],
            [S('name'), name, FONT], [S('number'), num, FONT]]


def rect(x0, y0, x1, y1):
    return [S('rectangle'), [S('start'), x0, y0], [S('end'), x1, y1],
            [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]],
            [S('fill'), [S('type'), S('background')]]]


def symbol(name, ref, value, fp, desc, body, pins):
    return [S('symbol'), name, [S('pin_names'), [S('offset'), 1.016]],
            [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            prop('Reference', ref, 0, 7.62), prop('Value', value, 0, -7.62),
            prop('Footprint', fp, hide=True), prop('Datasheet', '~', hide=True),
            prop('Description', desc, hide=True),
            [S('symbol'), f'{name}_0_1'] + body,
            [S('symbol'), f'{name}_1_1'] + pins]


def nx3008():
    """Nexperia NX3008NBKS: 1 S1, 2 G1, 3 D2, 4 S2, 5 G2, 6 D1."""
    pins = [pin('input', -7.62, 2.54, 0, 'G1', '2'), pin('input', -7.62, -2.54, 0, 'G2', '5'),
            pin('passive', 7.62, 2.54, 180, 'D1', '6'), pin('passive', 7.62, -2.54, 180, 'D2', '3'),
            pin('passive', -1.27, -7.62, 90, 'S1', '1'), pin('passive', 1.27, -7.62, 90, 'S2', '4')]
    return symbol('NX3008NBKS', 'Q', 'NX3008NBKS', 'Package_TO_SOT_SMD:SOT-363_SC-70-6',
                  'Doppel-N-MOSFET 30 V / 0,35 A, Vth 1,1 V (Nexperia NX3008NBKS)',
                  [rect(-5.08, 5.08, 5.08, -5.08)], pins)


def library():
    return {'wagen': {'NX3008NBKS': nx3008()}}


def library_file(lib):
    syms = {k: (v(lib) if callable(v) else v) for k, v in library()['wagen'].items()}
    return [S('kicad_symbol_lib'), [S('version'), 20231120], [S('generator'), 'kicad_symbol_editor'],
            [S('generator_version'), '8.0']] + list(syms.values())
