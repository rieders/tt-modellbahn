"""Prüft die Flash-Halterung (Wagendecoder) und exportiert die STLs.

Aufruf (aus flash-halterung/):
    python -I tools/pruefe.py          # Kollisionen Deckel/Basis ↔ Platine und echte Bauteile
    python -I tools/pruefe.py --stl    # zusätzlich basis, deckel, boden, loetlehre, druckplatte nach gehaeuse/

Voraussetzung: wagendecoder/hardware/wagendecoder_bauteile.scad ist aktuell
(wagendecoder/hardware/rev1/tools/pruefe_mass.py, läuft mit dem Python von KiCad).
OpenSCAD wird über PATH, die Umgebungsvariable OPENSCAD oder die Standardpfade gesucht.
Flächige Berührung ergibt Schnittkörper ohne Volumen; als Kollision gilt erst ein Körper über GRENZE mm³.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.dirname(HIER)
SCAD = os.path.join(ORDNER, 'gehaeuse', 'flash_halterung_wagendecoder.scad')
GRENZE = 0.05
PRUEFUNGEN = {'kollision_deckel': 'Deckel (geschlossen) ↔ Bauteile', 'kollision_basis': 'Basis ↔ Platine/Bauteile',
              'kollision_litzen': 'Deckel ↔ Lötstellen und Litzen', 'kollision_boden': 'Basis ↔ Boden',
              'kollision_adapter': 'Basis/Boden ↔ bestückte Adapterplatine'}
STL = ('basis', 'deckel', 'boden', 'loetlehre', 'druckplatte')


def openscad():
    for k in (shutil.which('openscad'), os.environ.get('OPENSCAD'),
              r'C:\Program Files\OpenSCAD\openscad.exe', r'C:\Program Files (x86)\OpenSCAD\openscad.exe'):
        if k and os.path.isfile(k):
            return k
    raise SystemExit('OpenSCAD nicht gefunden (PATH, OPENSCAD oder Standardpfad)')


def lauf(teil, ziel):
    r = subprocess.run([openscad(), '-o', ziel, '-D', f'teil="{teil}"', '--export-format', 'asciistl', SCAD],
                       capture_output=True, text=True, encoding='cp1252', errors='replace')
    if r.returncode and 'top level object is empty' not in r.stderr:
        raise SystemExit(f'OpenSCAD-Fehler ({teil}):\n{r.stderr}')
    return r.stderr


def koerper(stl):
    """Zerlegt ein ASCII-STL in zusammenhängende Körper: [(Volumen, min, max)]."""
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
        pfade = {t: os.path.join(tmp, t + '.stl') for t in PRUEFUNGEN}
        with ThreadPoolExecutor(3) as pool:
            logs = dict(zip(PRUEFUNGEN, pool.map(lambda t: lauf(t, pfade[t]), PRUEFUNGEN)))
        for teil, text in PRUEFUNGEN.items():
            stl, log = pfade[teil], logs[teil]
            ks = [k for k in koerper(stl) if k[0] > GRENZE]
            print(f'{"FEHLER" if ks else "ok    "} {text}' + (' (leer)' if 'empty' in log else ''))
            for vol, lo, hi in ks:
                fehler += 1
                print(f'         {vol:8.2f} mm³  x {lo[0]:.1f}…{hi[0]:.1f}  y {lo[1]:.1f}…{hi[1]:.1f}  z {lo[2]:.1f}…{hi[2]:.1f}')
            for z in log.splitlines():
                if 'WARNING' in z or 'ECHO' in z and 'Halterung' in z:
                    print('        ', z.strip()[:160])
    if '--stl' in sys.argv:
        for teil in STL:
            ziel = os.path.join(ORDNER, 'gehaeuse', f'flash_halterung_{teil}.stl')
            log = lauf(teil, ziel)
            print(f'STL {os.path.basename(ziel)}: {log.count("WARNING")} Warnungen')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
