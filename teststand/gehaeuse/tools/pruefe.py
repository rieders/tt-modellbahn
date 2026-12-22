"""Prüft das Pult-Gehäuse: Kollisionen (Volumen der Schnittkörper) und PNG-Vorschauen.

Aufruf (aus teststand/gehaeuse):
    python -I tools/pruefe.py            # Kollisionen
    python -I tools/pruefe.py --bilder   # zusätzlich PNGs nach ../docs/
    python -I tools/pruefe.py --stl      # zusätzlich STLs nach stl/ (nicht im Repo)
    python -I tools/pruefe.py --modul …  # dasselbe für pult_module.scad (Trägerplatine Rev M)

OpenSCAD wird über PATH, die Umgebungsvariable OPENSCAD oder den Standardpfad gesucht.
Flächige Berührung (Deckel auf Wand, Halter auf Muldenboden) ergibt Schnittkörper ohne
Volumen; als Kollision gilt erst ein Schnittkörper über GRENZE mm³.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
GEH = os.path.dirname(HIER)
MODUL = '--modul' in sys.argv
SCAD = os.path.join(GEH, 'pult_module.scad' if MODUL else 'pult.scad')
PRAEFIX = 'pult_module' if MODUL else 'pult'
DOCS = os.path.normpath(os.path.join(GEH, '..', 'docs'))
GRENZE = 0.05

PRUEFUNGEN = {
    'kollision_deckel': 'Deckel ↔ Platine/Bauteile',
    'kollision_wanne': 'Wanne ↔ Platine/Bauteile/Encoder',
    'kollision_einbau': 'KY-040 + ' + ('Bananenbuchsen' if MODUL else 'Taster F0/F1') + ' ↔ Bauteile',
    'kollision_einbau_deckel': 'KY-040 + ' + ('Bananenbuchsen' if MODUL else 'Taster F0/F1') + ' ↔ Deckel',
    'kollision_stifte': 'Druckstifte ↔ Bauteile',
    'kollision_deckel_wanne': 'Deckel ↔ Wanne',
    'kollision_halter': 'Flash-Halterung ↔ Wanne',
}
BILDER = [  # Datei, Teil, Kamera (7 Werte: Translation, Rotation, Abstand; 6 Werte: Auge, Ziel)
    ('pult_zusammenbau.png', 'zusammenbau', '70,30,20,58,0,25,420'),
    ('pult_hinten.png', 'zusammenbau', '70,30,20,62,0,200,420'),
    ('pult_schnitt.png', 'schnitt', '40,20,20,85,0,270,300'),
    ('pult_wanne.png', 'wanne', '70,30,15,50,0,30,420'),
    ('pult_druckplatte.png', 'druckplatte', '110,108,720,110,110,0'),
]


def openscad():
    for k in (shutil.which('openscad'), os.environ.get('OPENSCAD'),
              r'C:\Program Files\OpenSCAD\openscad.exe', r'C:\Program Files (x86)\OpenSCAD\openscad.exe'):
        if k and os.path.isfile(k):
            return k
    raise SystemExit('OpenSCAD nicht gefunden (PATH, OPENSCAD oder Standardpfad)')


def lauf(teil, ziel, extra=()):
    r = subprocess.run([openscad(), '-o', ziel, '-D', f'teil="{teil}"', *extra, SCAD],
                       capture_output=True, text=True, encoding='cp1252', errors='replace')
    if r.returncode and 'top level object is empty' not in r.stderr:
        raise SystemExit(f'OpenSCAD-Fehler ({teil}):\n{r.stderr}')
    return r.stderr


def koerper(stl):
    """Zerlegt ein ASCII-STL in zusammenhängende Körper: [(Volumen, (min, max))]."""
    if not os.path.isfile(stl):
        return []
    tris = [[tuple(map(float, v)) for v in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', f)]
            for f in re.findall(r'facet.*?endfacet', open(stl).read(), re.S)]
    eltern = {}

    def wurzel(a):
        while eltern.setdefault(a, a) != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a
    for t in tris:
        for v in t[1:]:
            eltern[wurzel(v)] = wurzel(t[0])
    gruppen = {}
    for t in tris:
        gruppen.setdefault(wurzel(t[0]), []).append(t)
    erg = []
    for ts in gruppen.values():
        vol = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0]) for a, b, c in ts) / 6
        pts = [v for t in ts for v in t]
        erg.append((abs(vol), tuple(min(p[i] for p in pts) for i in range(3)),
                    tuple(max(p[i] for p in pts) for i in range(3))))
    return sorted(erg, reverse=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    fehler = 0
    with tempfile.TemporaryDirectory() as tmp:
        for teil, text in PRUEFUNGEN.items():
            stl = os.path.join(tmp, teil + '.stl')
            log = lauf(teil, stl)
            ks = [k for k in koerper(stl) if k[0] > GRENZE]
            print(f'{"FEHLER" if ks else "ok    "} {text}' + ('' if 'empty' not in log else ' (leer)'))
            for vol, lo, hi in ks:
                fehler += 1
                print(f'         {vol:8.2f} mm³  x {lo[0]:.1f}…{hi[0]:.1f}  y {lo[1]:.1f}…{hi[1]:.1f}  z {lo[2]:.1f}…{hi[2]:.1f}')
    if '--bilder' in sys.argv:
        os.makedirs(DOCS, exist_ok=True)
        for datei, teil, kam in BILDER:
            ganz = ['--imgsize', '1300,1300'] if teil == 'druckplatte' else ['--imgsize', '1600,1100']
            if MODUL:
                datei = datei.replace('pult_', PRAEFIX + '_', 1)
            lauf(teil, os.path.join(DOCS, datei), ['--camera', kam, *ganz,
                                                   '--colorscheme', 'Tomorrow', '--projection', 'o' if teil == 'schnitt' else 'p'])
            print('Bild', datei)
    if '--stl' in sys.argv:
        ziel = os.path.join(GEH, 'stl')
        os.makedirs(ziel, exist_ok=True)
        for teil in ('wanne', 'deckel', 'stifte', 'knopf'):
            print(lauf(teil, os.path.join(ziel, f'{PRAEFIX}_{teil}.stl')).count('WARNING'), 'Warnungen', teil)
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
