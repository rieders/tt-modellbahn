"""Erzeugt Projekt, Bibliothek und Schaltplan des Wagendecoders.

    python gen.py        (aus tools/)
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

from eigene_symbole import library, library_file  # noqa: E402
import footprints  # noqa: E402
from kicad_gen import PROJECT, Library, Writer, save, uid  # noqa: E402
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
import schaltung as sch  # noqa: E402

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))


def projekt_dateien(lib):
    os.makedirs(os.path.join(OUT, 'lib', 'wagen.pretty'), exist_ok=True)
    save(library_file(lib), os.path.join(OUT, 'lib', 'wagen.kicad_sym'))
    footprints.alle(os.path.join(OUT, 'lib', 'wagen.pretty'))
    with open(os.path.join(OUT, 'sym-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "wagen")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/wagen.kicad_sym")(options "")(descr "Eigene Symbole Wagendecoder"))\n)\n')
    with open(os.path.join(OUT, 'fp-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "wagen")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/wagen.pretty")(options "")(descr "Eigene Footprints Wagendecoder"))\n)\n')
    pro = os.path.join(OUT, PROJECT + '.kicad_pro')
    data = json.load(open(pro, encoding='utf-8')) if os.path.exists(pro) else {}
    if 'board' not in data:      # neues Projekt aus der KiCad-10-Vorlage
        vorlage = os.path.join(kicad_share(), 'template', 'kicad.kicad_pro')
        data = {**json.load(open(vorlage, encoding='utf-8')), **{k: v for k, v in data.items() if k == 'sheets'}}
    data['meta']['filename'] = PROJECT + '.kicad_pro'
    data['sheets'] = [[uid('root'), 'Root']] + [[uid('sheet/' + s.filename), s.name] for s in sch.BLAETTER]
    netzklassen(data)
    regeln(data)
    json.dump(data, open(pro, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)


# Netzklassen fürs Layout: Name, Leiterbahn, Abstand, Via-Ø, Via-Bohrung, Netze
# Default (Signale, GND und +3V3 am QFN mit 0,4 mm Raster): 0,15 mm / 0,15 mm, Via 0,5/0,3 (JLCPCB ohne Aufpreis).
# GND läuft zusätzlich über Flächen auf beiden Lagen.
DEFAULT = (0.15, 0.15, 0.5, 0.3)
NETZKLASSEN = [
    # Gleis, Gleichrichter, Ausgänge: bis 0,2 A dauernd, ACK-Puls 0,12 A
    ('Leistung', 0.4, 0.15, 0.6, 0.3, ['GLEIS_A', 'GLEIS_B', 'VR', 'A1', 'A2', 'A3', 'A4', 'ACK_L']),
    ('Versorgung', 0.3, 0.15, 0.5, 0.3, ['VLDO']),
]


# Entwurfsregeln (JLCPCB 2 Lagen Standard: Bahn/Abstand ≥ 0,127, Via ≥ 0,45/0,2, Rand ≥ 0,2 mm)
REGELN = {'min_track_width': 0.127, 'min_clearance': 0.127, 'min_copper_edge_clearance': 0.25,
          'min_via_diameter': 0.45, 'min_through_hole_diameter': 0.2, 'min_via_annular_width': 0.1,
          'min_text_height': 0.8, 'min_text_thickness': 0.12, 'min_hole_clearance': 0.2}


def regeln(data):
    data['board']['design_settings'].setdefault('rules', {}).update(REGELN)


def netzklassen(data):
    ns = data.setdefault('net_settings', {})
    basis = next((c for c in ns.get('classes', []) if c['name'] == 'Default'), None)
    if basis is None:   # neues Projekt: Vorlage hat keine Klassen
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


def main():
    lib = Library(custom=library())
    projekt_dateien(lib)
    w = Writer(lib, uid('root'), 'Wagendecoder', '1 (Entwurf)', '2026-12-22',
               'tt-modellbahn / Wagendecoder', ['Spur TT – Funktionsdecoder ATtiny1616', 'Erzeugt aus tools/schaltung.py'])
    uuids = [uid('sheet/' + s.filename) for s in sch.BLAETTER]
    for s, u in zip(sch.BLAETTER, uuids):
        save(w.sheet_file(s, u), os.path.join(OUT, s.filename))
    save(w.root_file(sch.BLAETTER, uuids, sch.ROOT_BLOCKS, sch.ROOT_NOTES), os.path.join(OUT, PROJECT + '.kicad_sch'))
    # auf das aktuelle KiCad-10-Format hochstufen (Bibliothek und Schaltplan)
    cli = kicad_cli()
    subprocess.run([cli, 'sym', 'upgrade', '--force', os.path.join(OUT, 'lib', 'wagen.kicad_sym')],
                   check=True, capture_output=True)
    subprocess.run([cli, 'fp', 'upgrade', '--force', os.path.join(OUT, 'lib', 'wagen.pretty')],
                   check=True, capture_output=True)
    for datei in [PROJECT + '.kicad_sch'] + [s.filename for s in sch.BLAETTER]:
        subprocess.run([cli, 'sch', 'upgrade', '--force', os.path.join(OUT, datei)], check=True, capture_output=True)
    n = sum(len(s.parts()) for s in sch.BLAETTER)
    print(f'{len(sch.BLAETTER)} Blätter, {n} Bauteile geschrieben nach {OUT}')


if __name__ == '__main__':
    main()
