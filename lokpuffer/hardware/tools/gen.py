"""Erzeugt Projekt und Schaltplan des Lokpuffers (KiCad 10).

    python gen.py        (aus tools/)

Werkzeuge kopiert von teststand/hardware/traeger_tdisplay/tools (sexpr, kicad_gen, kicad_pfad, pruefe).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

from kicad_gen import PROJECT, Library, Writer, save, uid  # noqa: E402
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402
import schaltung as sch  # noqa: E402

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))


def projekt_dateien():
    os.makedirs(os.path.join(OUT, 'lib', 'lokpuffer.pretty'), exist_ok=True)
    with open(os.path.join(OUT, 'fp-lib-table'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "lokpuffer")(type "KiCad")'
                '(uri "${KIPRJMOD}/lib/lokpuffer.pretty")(options "")(descr "Eigene Footprints Lokpuffer"))\n)\n')
    pro = os.path.join(OUT, PROJECT + '.kicad_pro')
    data = json.load(open(pro, encoding='utf-8')) if os.path.exists(pro) else {}
    if 'board' not in data:      # neues Projekt aus der KiCad-10-Vorlage
        data = json.load(open(os.path.join(kicad_share(), 'template', 'kicad.kicad_pro'), encoding='utf-8'))
    data['meta']['filename'] = PROJECT + '.kicad_pro'
    data['sheets'] = [[uid('root'), 'Root']] + [[uid('sheet/' + s.filename), s.name] for s in sch.BLAETTER]
    json.dump(data, open(pro, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)


def main():
    lib = Library()
    projekt_dateien()
    w = Writer(lib, uid('root'), 'Lokpuffer für D&H-Decoder', 'A (Entwurf)', '2026-12-06',
               'tt-modellbahn / Lokpuffer', ['Spur TT', 'Erzeugt aus tools/schaltung.py'])
    uuids = [uid('sheet/' + s.filename) for s in sch.BLAETTER]
    for s, u in zip(sch.BLAETTER, uuids):
        save(w.sheet_file(s, u), os.path.join(OUT, s.filename))
    save(w.root_file(sch.BLAETTER, uuids, sch.ROOT_BLOCKS, sch.ROOT_NOTES), os.path.join(OUT, PROJECT + '.kicad_sch'))
    cli = kicad_cli()
    for datei in [PROJECT + '.kicad_sch'] + [s.filename for s in sch.BLAETTER]:
        subprocess.run([cli, 'sch', 'upgrade', '--force', os.path.join(OUT, datei)], check=True, capture_output=True)
    subprocess.run([cli, 'sch', 'export', 'pdf', '-o', os.path.join(OUT, PROJECT + '_schaltplan.pdf'),
                    os.path.join(OUT, PROJECT + '.kicad_sch')], check=True, capture_output=True)
    n = sum(len(s.parts()) for s in sch.BLAETTER)
    print(f'{len(sch.BLAETTER)} Blatt, {n} Bauteile geschrieben nach {OUT}')


if __name__ == '__main__':
    main()
