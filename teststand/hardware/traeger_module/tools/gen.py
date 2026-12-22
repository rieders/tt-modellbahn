"""Erzeugt Projekt, Bibliothek und Schaltplan der Trägerplatine.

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
    os.makedirs(os.path.join(OUT, 'lib', 'traeger.pretty'), exist_ok=True)
    save(library_file(lib), os.path.join(OUT, 'lib', 'traeger.kicad_sym'))
    footprints.alle(os.path.join(OUT, 'lib', 'traeger.pretty'))
    with open(os.path.join(OUT, 'sym-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "traeger")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/traeger.kicad_sym")(options "")(descr "Eigene Symbole Trägerplatine"))\n)\n')
    with open(os.path.join(OUT, 'fp-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "traeger")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/traeger.pretty")(options "")(descr "Eigene Footprints Trägerplatine"))\n)\n')
    pro = os.path.join(OUT, PROJECT + '.kicad_pro')
    data = json.load(open(pro, encoding='utf-8')) if os.path.exists(pro) else {}
    if 'board' not in data:      # neues Projekt aus der KiCad-10-Vorlage
        vorlage = os.path.join(kicad_share(), 'template', 'kicad.kicad_pro')
        data = {**json.load(open(vorlage, encoding='utf-8')), **{k: v for k, v in data.items() if k == 'sheets'}}
    data['meta']['filename'] = PROJECT + '.kicad_pro'
    data['sheets'] = [[uid('root'), 'Root']] + [[uid('sheet/' + s.filename), s.name] for s in sch.BLAETTER]
    netzklassen(data)
    json.dump(data, open(pro, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)


# Netzklassen fürs Layout: Name, Leiterbahn, Abstand, Via-Ø, Via-Bohrung, Netze
NETZKLASSEN = [
    ('Leistung', 1.5, 0.3, 1.2, 0.6, ['VIN_RAW', 'VIN_F', 'V_IN', 'V_MOT', 'GLEIS_A', 'GLEIS_B']),
    ('Versorgung', 0.8, 0.25, 0.8, 0.4, ['GND', '+5V_REG', '+5V_TD']),
    ('Versorgung_fein', 0.5, 0.25, 0.8, 0.4, ['+3V3', 'VM', 'VCC_TGT']),
]


DEFAULT_KLASSE = {"bus_width": 12, "clearance": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1, "name": "Default", "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647, "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": 0.2, "tuning_profile": "", "via_diameter": 0.6, "via_drill": 0.3, "wire_width": 6}


def netzklassen(data):
    ns = data.setdefault('net_settings', {})
    basis = next((c for c in ns.get('classes', []) if c['name'] == 'Default'), DEFAULT_KLASSE)
    basis = {**basis, 'track_width': 0.3, 'clearance': 0.25}      # Signale: 0,3 mm, Abstand 0,25 mm
    ns['classes'] = [basis] + [{**basis, 'name': n, 'track_width': b, 'clearance': a, 'via_diameter': vd,
                                'via_drill': vb, 'priority': i}
                               for i, (n, b, a, vd, vb, _) in enumerate(NETZKLASSEN)]
    ns['netclass_patterns'] = [{'netclass': n, 'pattern': net} for n, *_, nets in NETZKLASSEN for net in nets]


def main():
    lib = Library(custom=library())
    projekt_dateien(lib)
    w = Writer(lib, uid('root'), 'Trägerplatine Rev M (Module)', 'M', '2026-12-21',
               'tt-modellbahn / Lok-Teststand', ['Spur TT – Programmierpult, Modulvariante (nur THT)', 'Erzeugt aus tools/schaltung.py'])
    uuids = [uid('sheet/' + s.filename) for s in sch.BLAETTER]
    for s, u in zip(sch.BLAETTER, uuids):
        save(w.sheet_file(s, u), os.path.join(OUT, s.filename))
    save(w.root_file(sch.BLAETTER, uuids, sch.ROOT_BLOCKS, sch.ROOT_NOTES), os.path.join(OUT, PROJECT + '.kicad_sch'))
    # auf das aktuelle KiCad-10-Format hochstufen (Bibliothek und Schaltplan)
    cli = kicad_cli()
    subprocess.run([cli, 'sym', 'upgrade', '--force', os.path.join(OUT, 'lib', 'traeger.kicad_sym')],
                   check=True, capture_output=True)
    subprocess.run([cli, 'fp', 'upgrade', '--force', os.path.join(OUT, 'lib', 'traeger.pretty')],
                   check=True, capture_output=True)
    for datei in [PROJECT + '.kicad_sch'] + [s.filename for s in sch.BLAETTER]:
        subprocess.run([cli, 'sch', 'upgrade', '--force', os.path.join(OUT, datei)], check=True, capture_output=True)
    n = sum(len(s.parts()) for s in sch.BLAETTER)
    print(f'{len(sch.BLAETTER)} Blätter, {n} Bauteile geschrieben nach {OUT}')


if __name__ == '__main__':
    main()
