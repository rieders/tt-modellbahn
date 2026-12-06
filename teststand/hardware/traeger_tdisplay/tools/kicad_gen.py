"""Erzeugt KiCad-10-Schaltpläne aus einer Bauteil-/Netzliste in Python.

Geschrieben wird im älteren Dateiformat 20231120; gen.py stuft die Dateien danach
mit `kicad-cli sch upgrade` auf das aktuelle KiCad-10-Format hoch.

Jeder Pin bekommt einen kurzen Drahtstummel mit Netzlabel (global) bzw.
Versorgungssymbol. Dadurch ist die Verbindung eindeutig durch die
Netzliste in `schaltung.py` definiert; die Zeichnung bleibt übersichtlich
in Funktionsblöcken angeordnet.
"""
import math
import os
import uuid

from sexpr import Sym, dump, find, findall, parse

from kicad_pfad import kicad_share

KICAD_SHARE = kicad_share()
NS = uuid.UUID('6f1d2a52-4c39-4c1e-9d7a-7a2f3b0c5e11')
PROJECT = 'traeger_tdisplay'

POWER_NETS = {'GND': 'power:GND', '+3V3': 'power:+3V3', '+5V': 'power:+5V'}
STUB = 2.54


def uid(key):
    return str(uuid.uuid5(NS, key))


def S(x):
    return Sym(x)


def font(size=1.27, hide=False, justify=None, bold=False):
    eff = [S('effects'), [S('font'), [S('size'), size, size]] + ([[S('bold'), S('yes')]] if bold else [])]
    if justify:
        eff.append([S('justify')] + [S(j) for j in justify.split()])
    if hide:
        eff.append([S('hide'), S('yes')])
    return eff


# ---------------------------------------------------------------- Bibliothek
class Library:
    def __init__(self, custom=None):
        self.cache = {}
        self.custom = custom or {}

    def _lib(self, name):
        if name not in self.cache:
            path = os.path.join(KICAD_SHARE, 'symbols', name + '.kicad_sym')
            self.cache[name] = parse(open(path, encoding='utf-8').read())[0]
        return self.cache[name]

    def raw(self, lib, name):
        for s in findall(self._lib(lib), 'symbol'):
            if s[1] == name:
                return s
        raise KeyError(f'{lib}:{name}')

    def get(self, lib_id):
        """Symbol als eigenständige Definition (extends aufgelöst), Name = lib_id."""
        lib, name = lib_id.split(':', 1)
        if lib in self.custom:
            src = self.custom[lib][name]
            if callable(src):                   # aus einem Bibliothekssymbol abgeleitet
                src = src(self)
            sym = [list(x) if isinstance(x, list) else x for x in src]
            return rename(sym, name, lib_id)
        sym = self.raw(lib, name)
        ext = find(sym, 'extends')
        if ext:
            parent = self.raw(lib, ext[1])
            base = rename(parent, ext[1], lib_id, unit_name=name)
            props = {p[1]: p for p in findall(sym, 'property')}
            out = []
            for x in base:
                if isinstance(x, list) and x and x[0] == 'property' and x[1] in props:
                    out.append(props.pop(x[1]))
                else:
                    out.append(x)
            # restliche Properties des Kindes vor den Units einfügen
            idx = next(i for i, x in enumerate(out) if isinstance(x, list) and x and x[0] == 'symbol')
            out[idx:idx] = list(props.values())
            return out
        return rename(sym, name, lib_id)


def rename(sym, old, lib_id, unit_name=None):
    unit_name = unit_name or old
    out = [sym[0], lib_id]
    for x in sym[2:]:
        if isinstance(x, list) and x and x[0] == 'symbol':
            sub = list(x)
            sub[1] = sub[1].replace(old + '_', unit_name + '_', 1)
            out.append(sub)
        elif isinstance(x, list) and x and x[0] == 'extends':
            continue
        else:
            out.append(x)
    return out


def sym_pins(sym):
    """Pins (Nummer, Name, x, y, Winkel, Länge, Typ) der Einheit 1 / Stil 1."""
    pins = []
    for sub in findall(sym, 'symbol'):
        parts = sub[1].rsplit('_', 2)
        unit, style = int(parts[-2]), int(parts[-1])
        if style not in (0, 1) or unit not in (0, 1):
            continue
        for p in findall(sub, 'pin'):
            at = find(p, 'at')
            pins.append(dict(num=find(p, 'number')[1], name=find(p, 'name')[1],
                             x=float(at[1]), y=float(at[2]),
                             ang=int(float(at[3])) if len(at) > 3 else 0,
                             length=float(find(p, 'length')[1]), etype=str(p[1])))
    return pins


def sym_bbox(sym):
    xs, ys = [], []

    def walk(n):
        for x in n:
            if not isinstance(x, list) or not x:
                continue
            if x[0] in ('start', 'end', 'center', 'mid', 'xy') and len(x) >= 3:
                try:
                    xs.append(float(x[1])); ys.append(float(x[2]))
                except ValueError:
                    pass
            if x[0] == 'property':
                continue
            walk(x)
    for sub in findall(sym, 'symbol'):
        walk(sub)
    for p in sym_pins(sym):
        xs.append(p['x']); ys.append(p['y'])
    if not xs:
        return (-1.27, -1.27, 1.27, 1.27)
    return (min(xs), min(ys), max(xs), max(ys))


def rot(x, y, r):
    a = math.radians(r)
    return (round(x * math.cos(a) - y * math.sin(a), 4), round(x * math.sin(a) + y * math.cos(a), 4))


# ---------------------------------------------------------------- Bauteile
class Part:
    def __init__(self, ref, lib_id, value, nets, fp='', lcsc='', dnp=False,
                 in_bom=True, mpn='', note='', props=None):
        self.ref, self.lib_id, self.value = ref, lib_id, value
        self.nets = {str(k): v for k, v in nets.items()}
        self.fp, self.lcsc, self.dnp, self.in_bom = fp, lcsc, dnp, in_bom
        self.mpn, self.note = mpn, note
        self.props = props or {}
        self.x = self.y = 0.0
        self.rot = 0


class Block:
    def __init__(self, title, x, y, width, parts):
        self.title, self.x, self.y, self.width, self.parts = title, x, y, width, parts


def label_len(net):
    return 0 if net in POWER_NETS else len(net) * 1.05 + 3.0


class Sheet:
    def __init__(self, name, filename, page, blocks, paper='A3', notes=()):
        self.name, self.filename, self.page = name, filename, page
        self.blocks, self.paper, self.notes = blocks, paper, notes

    def parts(self):
        return [p for b in self.blocks for p in b.parts]


def grid(v, g=1.27):
    return round(round(v / g) * g, 4)


def layout_blocks(blocks, lib):
    """Blöcke anordnen; Blöcke, die sich horizontal überdecken, rutschen nach unten."""
    placed = []   # (x0, x1, y_unten)
    for b in blocks:
        for (x0, x1, yb) in placed:
            if b.x < x1 and x0 < b.x + b.width and b.y < yb:
                b.y = grid(yb + 5.08)
        bottom = layout_block(b, lib)
        placed.append((b.x, b.x + b.width, bottom))


def layout_block(block, lib):
    """Fließlayout: Bauteile nebeneinander, Umbruch bei Blockbreite."""
    x0, y = block.x, block.y + 7.62
    cx, row_h = x0, 0
    for p in block.parts:
        sym = lib.get(p.lib_id)
        bx0, by0, bx1, by1 = sym_bbox(sym)
        left, right, top, bot = -bx0, bx1, by1, -by0      # Ausdehnung um den Ursprung (Bildschirm: top = nach oben)
        for pin in sym_pins(sym):
            net = p.nets.get(pin['num'])
            ext = STUB + (label_len(net) if net else 0) + (3 if net in POWER_NETS else 0)
            d = (pin['ang'] + 180) % 360
            if d == 0:
                right = max(right, pin['x'] + ext)
            elif d == 180:
                left = max(left, -pin['x'] + ext)
            elif d == 90:
                top = max(top, pin['y'] + ext)
            else:
                bot = max(bot, -pin['y'] + ext)
        txt = max(len(p.ref), len(p.value)) * 1.1
        if (by1 - by0) > (bx1 - bx0) and (bx1 - bx0) < 4:     # schmal/hoch: Texte rechts daneben
            right = max(right, 2.54 + txt)
        else:                                                   # Texte oberhalb, zentriert
            top = max(top, by1 + 5.08)
            left = max(left, txt / 2)
            right = max(right, txt / 2)
        w = left + right + 5.08
        h = top + bot + 7.62
        if cx + w > x0 + block.width and cx > x0:
            cx = x0
            y += row_h
            row_h = 0
        p.x = grid(cx + left)
        p.y = grid(y + top + 3.81)
        cx += w
        row_h = max(row_h, h)
    return y + row_h


# ---------------------------------------------------------------- Ausgabe
class Writer:
    def __init__(self, lib, root_uuid, title, rev, date, company, comments):
        self.lib = lib
        self.root_uuid = root_uuid
        self.title, self.rev, self.date, self.company, self.comments = title, rev, date, company, comments
        self.pwr_count = 0

    def title_block(self, subtitle=''):
        tb = [S('title_block'), [S('title'), self.title + (f' – {subtitle}' if subtitle else '')],
              [S('date'), self.date], [S('rev'), self.rev], [S('company'), self.company]]
        for i, c in enumerate(self.comments, 1):
            tb.append([S('comment'), i, c])
        return tb

    def symbol_instance(self, lib_id, ref, value, x, y, r, key, path, fp='', lcsc='', dnp=False,
                        in_bom=True, on_board=True, extra=None, ref_pos=None, val_pos=None, hide_val=False,
                        hide_ref=False, pins=()):
        rp = ref_pos or (x, y - 2.54)
        vp = val_pos or (x, y + 2.54)
        node = [S('symbol'), [S('lib_id'), lib_id], [S('at'), x, y, r], [S('unit'), 1],
                [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if in_bom else 'no')],
                [S('on_board'), S('yes' if on_board else 'no')], [S('dnp'), S('yes' if dnp else 'no')],
                [S('uuid'), uid(key)],
                [S('property'), 'Reference', ref, [S('at'), rp[0], rp[1], 0], font(hide=hide_ref, justify=rp[2] if len(rp) > 2 else None)],
                [S('property'), 'Value', value, [S('at'), vp[0], vp[1], 0], font(hide=hide_val, justify=vp[2] if len(vp) > 2 else None)],
                [S('property'), 'Footprint', fp, [S('at'), x, y, 0], font(hide=True)],
                [S('property'), 'Datasheet', '~', [S('at'), x, y, 0], font(hide=True)],
                [S('property'), 'Description', '', [S('at'), x, y, 0], font(hide=True)]]
        if lcsc:
            node.append([S('property'), 'LCSC', lcsc, [S('at'), x, y, 0], font(hide=True)])
        for k, v in (extra or {}).items():
            node.append([S('property'), k, v, [S('at'), x, y, 0], font(hide=True)])
        for pn in pins:
            node.append([S('pin'), pn, [S('uuid'), uid(key + '/pin/' + pn)]])
        node.append([S('instances'), [S('project'), PROJECT, [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]])
        return node

    def sheet_file(self, sheet, sheet_uuid, lib_ids_extra=()):
        path = f'/{self.root_uuid}/{sheet_uuid}'
        items, used = [], set()
        layout_blocks(sheet.blocks, self.lib)
        for b in sheet.blocks:
            items.append([S('text'), b.title, [S('exclude_from_sim'), S('no')], [S('at'), b.x, b.y, 0],
                          font(2.0, justify='left bottom', bold=True), [S('uuid'), uid(f'{sheet.name}/title/{b.title}')]])
        for b in sheet.blocks:
            for p in b.parts:
                items += self.part_items(p, sheet, path, used)
        for i, (x, y, txt) in enumerate(sheet.notes):
            items.append([S('text'), txt, [S('exclude_from_sim'), S('no')], [S('at'), x, y, 0],
                          font(1.5, justify='left top'), [S('uuid'), uid(f'{sheet.name}/note/{i}')]])
        libs = [self.lib.get(l) for l in sorted(used)]
        doc = [S('kicad_sch'), [S('version'), 20231120], [S('generator'), 'eeschema'],
               [S('generator_version'), '8.0'], [S('uuid'), uid('file/' + sheet.filename)],
               [S('paper'), sheet.paper], self.title_block(sheet.name), [S('lib_symbols')] + libs] + items
        return doc

    def part_items(self, p, sheet, path, used):
        sym = self.lib.get(p.lib_id)
        used.add(p.lib_id)
        pins = sym_pins(sym)
        key = f'{sheet.name}/{p.ref}'
        bx0, by0, bx1, by1 = sym_bbox(sym)
        tall = (by1 - by0) > (bx1 - bx0)
        if tall and (bx1 - bx0) < 4:
            refpos = (grid(p.x + 2.54), grid(p.y - 1.27), 'left')
            valpos = (grid(p.x + 2.54), grid(p.y + 1.27), 'left')
        else:
            refpos = (p.x, grid(p.y - by1 - 3.81))
            valpos = (p.x, grid(p.y - by1 - 1.27))
        hide_val = p.lib_id.startswith('Connector:TestPoint')
        extra = dict(p.props)
        if p.mpn:
            extra['MPN'] = p.mpn
        items = [self.symbol_instance(p.lib_id, p.ref, p.value, p.x, p.y, p.rot, key, path, fp=p.fp,
                                      lcsc=p.lcsc, dnp=p.dnp, in_bom=p.in_bom, extra=extra,
                                      ref_pos=refpos, val_pos=valpos, pins=sorted({pn['num'] for pn in pins}))]
        seen_pos = {}
        for pin in pins:
            px, py = rot(pin['x'], pin['y'], p.rot)
            P = (grid(p.x + px), grid(p.y - py))
            net = p.nets.get(pin['num'])
            if P in seen_pos:          # gestapelte Pins (gleiche Position)
                if net != seen_pos[P]:
                    raise ValueError(f'{p.ref}: gestapelte Pins mit verschiedenen Netzen')
                continue
            seen_pos[P] = net
            if net is None:
                if pin['etype'] == 'no_connect':
                    continue
                items.append([S('no_connect'), [S('at'), P[0], P[1]], [S('uuid'), uid(key + '/nc/' + pin['num'])]])
                continue
            d = (pin['ang'] + 180 + p.rot) % 360
            dx, dy = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[d]
            E = (grid(P[0] + dx * STUB), grid(P[1] + dy * STUB))
            items.append([S('wire'), [S('pts'), [S('xy'), P[0], P[1]], [S('xy'), E[0], E[1]]],
                          [S('stroke'), [S('width'), 0], [S('type'), S('default')]],
                          [S('uuid'), uid(key + '/w/' + pin['num'])]])
            if net in POWER_NETS:
                lib_id = POWER_NETS[net]
                used.add(lib_id)
                self.pwr_count += 1
                ref = f'#PWR{self.pwr_count:03d}'
                if net == 'GND':
                    r = {270: 0, 90: 180, 0: 90, 180: 270}[d]
                else:
                    r = {90: 0, 270: 180, 0: 270, 180: 90}[d]
                vx, vy = {0: (0, 1), 90: (-1, 0), 180: (0, -1), 270: (1, 0)}[r]
                off = 3.81 if net == 'GND' else -3.81
                vpos = (grid(E[0] + (0 if r in (0, 180) else (off if r == 90 else -off))),
                        grid(E[1] + (off if r == 0 else (-off if r == 180 else 0))))
                items.append(self.symbol_instance(lib_id, ref, net, E[0], E[1], r, key + '/pwr/' + pin['num'],
                                                  path, in_bom=False, on_board=True, hide_ref=True,
                                                  val_pos=vpos, pins=['1']))
            else:
                ang = {0: 0, 180: 180, 90: 90, 270: 270}[d]
                just = 'left' if d in (0, 90) else 'right'
                items.append([S('global_label'), net, [S('shape'), S('passive')], [S('at'), E[0], E[1], ang],
                              [S('fields_autoplaced'), S('yes')], font(justify=just),
                              [S('uuid'), uid(key + '/gl/' + pin['num'])],
                              [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), E[0], E[1], 0],
                               font(hide=True)]])
        return items

    def root_file(self, sheets, sheet_uuids, extra_parts, notes):
        items = []
        y = 40
        for i, (sh, su) in enumerate(zip(sheets, sheet_uuids)):
            x = 30 + i * 70
            items.append([S('sheet'), [S('at'), x, y], [S('size'), 55, 30], [S('fields_autoplaced'), S('yes')],
                          [S('stroke'), [S('width'), 0.1524], [S('type'), S('solid')]],
                          [S('fill'), [S('color'), 0, 0, 0, 0.0]], [S('uuid'), su],
                          [S('property'), 'Sheetname', sh.name, [S('at'), x, y - 0.7, 0], font(justify='left bottom')],
                          [S('property'), 'Sheetfile', sh.filename, [S('at'), x, y + 30.6, 0], font(justify='left top', hide=False)],
                          [S('instances'), [S('project'), PROJECT, [S('path'), f'/{self.root_uuid}', [S('page'), str(sh.page)]]]]])
        root_sheet = Sheet('Übersicht', PROJECT + '.kicad_sch', 1, extra_parts, notes=notes)
        used = set()
        layout_blocks(extra_parts, self.lib)
        for b in extra_parts:
            items.append([S('text'), b.title, [S('exclude_from_sim'), S('no')], [S('at'), b.x, b.y, 0],
                          font(2.0, justify='left bottom', bold=True), [S('uuid'), uid(f'root/title/{b.title}')]])
            for p in b.parts:
                items += self.part_items(p, root_sheet, f'/{self.root_uuid}', used)
        for i, (x, yy, txt) in enumerate(notes):
            items.append([S('text'), txt, [S('exclude_from_sim'), S('no')], [S('at'), x, yy, 0],
                          font(1.5, justify='left top'), [S('uuid'), uid(f'root/note/{i}')]])
        libs = [self.lib.get(l) for l in sorted(used)]
        doc = [S('kicad_sch'), [S('version'), 20231120], [S('generator'), 'eeschema'],
               [S('generator_version'), '8.0'], [S('uuid'), self.root_uuid], [S('paper'), 'A3'],
               self.title_block(), [S('lib_symbols')] + libs] + items + \
              [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]]]
        return doc


def save(doc, path):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(dump(doc) + '\n')
