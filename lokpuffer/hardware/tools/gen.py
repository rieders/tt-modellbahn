"""Erzeugt Projekt, Footprint-Bibliothek und Schaltplan des Lokpuffers (KiCad 10).

    python gen.py        (aus tools/)

Werkzeuge ursprünglich aus teststand/hardware/traeger_tdisplay/tools, Layoutteil aus wagendecoder/hardware/rev1.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

import footprints  # noqa: E402
from kicad_gen import PROJECT, Library, Writer, save, uid  # noqa: E402
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
import schaltung as sch  # noqa: E402

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))

# Netzklassen: Name, Leiterbahn, Abstand, Via-Ø, Via-Bohrung, Netze.
# Handgelötet: großzügige Maße. Entladeweg (VCAP → D1 → VS_L → L1 → VS) bis ca. 1 A Spitze → 0,4 mm
# (≈ 1,2 A bei 10 K Erwärmung, 35 µm). Ladeweg Q_C max. 160 mA → Standard 0,3 mm.
DEFAULT = (0.3, 0.2, 0.6, 0.3)
NETZKLASSEN = [
    ('Leistung', 0.4, 0.2, 0.7, 0.35, ['VS', 'VS_L', 'VCAP', 'GND']),
]

# Entwurfsregeln (JLCPCB 2 Lagen Standard, mit Reserve)
REGELN = {'min_track_width': 0.15, 'min_clearance': 0.2, 'min_copper_edge_clearance': 0.25,
          'min_via_diameter': 0.6, 'min_through_hole_diameter': 0.3, 'min_via_annular_width': 0.15,
          'min_text_height': 0.8, 'min_text_thickness': 0.12, 'min_hole_clearance': 0.25}


def netzklassen(data):
    ns = data.setdefault('net_settings', {})
    basis = next((c for c in ns.get('classes', []) if c['name'] == 'Default'), None)
    if basis is None:   # Vorlage hat keine Klassen
        basis = {'bus_width': 12, 'clearance': 0.2, 'diff_pair_gap': 0.25, 'diff_pair_via_gap': 0.25,
                 'diff_pair_width': 0.2, 'line_style': 0, 'microvia_diameter': 0.3, 'microvia_drill': 0.1,
                 'name': 'Default', 'pcb_color': 'rgba(0, 0, 0, 0.000)', 'priority': 2147483647,
                 'schematic_color': 'rgba(0, 0, 0, 0.000)', 'track_width': 0.2, 'tuning_profile': '',
                 'via_diameter': 0.6, 'via_drill': 0.3, 'wire_width': 6}
    basis.update(track_width=DEFAULT[0], clearance=DEFAULT[1], via_diameter=DEFAULT[2], via_drill=DEFAULT[3])
    ns['classes'] = [basis] + [{**basis, 'name': n, 'track_width': b, 'clearance': a, 'via_diameter': vd,
                                'via_drill': vb, 'priority': i}
                               for i, (n, b, a, vd, vb, _) in enumerate(NETZKLASSEN)]
    ns['netclass_patterns'] = [{'netclass': n, 'pattern': net} for n, *_, nets in NETZKLASSEN for net in nets]


def projekt_dateien():
    bib = os.path.join(OUT, 'lib', 'lokpuffer.pretty')
    footprints.alle(bib)
    with open(os.path.join(OUT, 'fp-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "lokpuffer")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/lokpuffer.pretty")(options "")(descr "Eigene Footprints Lokpuffer"))\n)\n')
    pro = os.path.join(OUT, PROJECT + '.kicad_pro')
    data = json.load(open(pro, encoding='utf-8')) if os.path.exists(pro) else {}
    if 'board' not in data:      # neues Projekt aus der KiCad-10-Vorlage
        data = json.load(open(os.path.join(kicad_share(), 'template', 'kicad.kicad_pro'), encoding='utf-8'))
    data['meta']['filename'] = PROJECT + '.kicad_pro'
    data['sheets'] = [[uid('root'), 'Root']] + [[uid('sheet/' + s.filename), s.name] for s in sch.BLAETTER]
    netzklassen(data)
    data['board']['design_settings'].setdefault('rules', {}).update(REGELN)
    json.dump(data, open(pro, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)


def main():
    lib = Library()
    projekt_dateien()
    w = Writer(lib, uid('root'), 'Lokpuffer für D&H-Decoder', 'A', '2026-12-31',
               'tt-modellbahn / Lokpuffer', ['Spur TT – unbestückt, Handlötung', 'Erzeugt aus tools/schaltung.py'])
    uuids = [uid('sheet/' + s.filename) for s in sch.BLAETTER]
    for s, u in zip(sch.BLAETTER, uuids):
        save(w.sheet_file(s, u), os.path.join(OUT, s.filename))
    save(w.root_file(sch.BLAETTER, uuids, sch.ROOT_BLOCKS, sch.ROOT_NOTES), os.path.join(OUT, PROJECT + '.kicad_sch'))
    cli = kicad_cli()
    subprocess.run([cli, 'fp', 'upgrade', '--force', os.path.join(OUT, 'lib', 'lokpuffer.pretty')],
                   check=True, capture_output=True)
    for datei in [PROJECT + '.kicad_sch'] + [s.filename for s in sch.BLAETTER]:
        subprocess.run([cli, 'sch', 'upgrade', '--force', os.path.join(OUT, datei)], check=True, capture_output=True)
    subprocess.run([cli, 'sch', 'export', 'pdf', '-o', os.path.join(OUT, PROJECT + '_schaltplan.pdf'),
                    os.path.join(OUT, PROJECT + '.kicad_sch')], check=True, capture_output=True)
    n = sum(len(s.parts()) for s in sch.BLAETTER)
    print(f'{len(sch.BLAETTER)} Blatt, {n} Bauteile geschrieben nach {OUT}')


if __name__ == '__main__':
    main()
