"""Prüft das Pult-Gehäuse: Kollisionen (Volumen der Schnittkörper) und PNG-Vorschauen.

Aufruf (aus teststand/gehaeuse):
    python -I tools/pruefe.py            # Kollisionen
    python -I tools/pruefe.py --bilder   # zusätzlich PNGs nach ../docs/
    python -I tools/pruefe.py --stl      # zusätzlich STLs nach stl/ (nicht im Repo)
    python -I tools/pruefe.py --modul …  # dasselbe für pult_module.scad (Trägerplatine Rev M),
                                         # zusätzlich Stecker und Kabel zur Flash-Halterung
    python -I tools/pruefe.py --modul --varianten   # nur die Kabelvarianten a) und b)

OpenSCAD wird über PATH, die Umgebungsvariable OPENSCAD oder den Standardpfad gesucht.
Flächige Berührung (Deckel auf Wand, Halter auf Muldenboden) ergibt Schnittkörper ohne
Volumen; als Kollision gilt erst ein Schnittkörper über GRENZE mm³.
Die Kabelprüfung (pult_module_kabel.scad) braucht numpy: Der Kabelweg wird als Abstand der
Mittellinie zu den Dreiecken von Halterung, Mulde und Pult gerechnet.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
GEH = os.path.dirname(HIER)
MODUL = '--modul' in sys.argv
SCAD = os.path.join(GEH, 'pult_module.scad' if MODUL else 'pult.scad')
PRAEFIX = 'pult_module' if MODUL else 'pult'
DOCS = os.path.normpath(os.path.join(GEH, '..', 'docs'))
GRENZE = 0.05
PARALLEL = 8      # gleichzeitige OpenSCAD-Läufe
LUFT_MIN = 2.0    # mm, darunter gilt der Kabelweg als eng
KABEL = os.path.join(GEH, 'pult_module_kabel.scad')

PRUEFUNGEN = {
    'kollision_deckel': 'Deckel ↔ Platine/Bauteile',
    'kollision_wanne': 'Wanne ↔ Platine/Bauteile/Encoder',
    'kollision_einbau': 'KY-040 + ' + ('Bananenbuchsen + Gleistaster' if MODUL else 'Taster F0/F1') + ' ↔ Bauteile',
    'kollision_einbau_deckel': 'KY-040 + ' + ('Bananenbuchsen + Gleistaster' if MODUL else 'Taster F0/F1') + ' ↔ Deckel',
    **({'kollision_einbau_unter': 'KY-040, Bananenbuchsen, Gleistaster untereinander'} if MODUL else {}),
    'kollision_stifte': 'Druckstifte ↔ Bauteile',
    'kollision_deckel_wanne': 'Deckel ↔ Wanne',
    'kollision_halter': 'Flash-Halterung ↔ Wanne',
}
KABEL_PRUEFUNGEN = {   # Stecker und Biegebereich der Litzen (8 mm) in der Ist-Lage
    'kabel_j6_stecker_wand': 'Mini-SPOX an J6 ↔ Pultwand/Mulde',
    'kabel_j6_litzen_wand': 'Litzen an J6 ↔ Pultwand/Mulde',
    'kabel_j6_halter': 'Mini-SPOX + Litzen an J6 ↔ Flash-Halterung',
    'kabel_j5_stecker_wand': 'PHR-3 an J5 ↔ Pultwand/Mulde',
    'kabel_j5_litzen_wand': 'Litzen an J5 ↔ Pultwand/Mulde',
    'kabel_j5_halter': 'PHR-3 + Litzen an J5 ↔ Flash-Halterung',
    'kabel_j1_halter': 'Mini-SPOX + Litzen an J1 ↔ Flash-Halterung',
    'kabel_j1_wanne': 'Mini-SPOX + Litzen an J1 ↔ Mulde/Pult',
}
# Name: (Lage von J1, kanal, versatz_y, Klappdeckelwinkel)
VARIANTEN = {
    'a) Kanal 15 mm': ('aussen', 11.5, 0, ()),
    'a) Kanal 18 mm': ('aussen', 14.5, 0, ()),
    'a) Kanal 19,5 mm': ('aussen', 16, 0, ()),
    'b) gedreht, Kanal 15 mm': ('wand', 11.5, 0, (60, 100, 120)),
    'b) gedreht, Kanal 21 mm': ('wand', 17.5, 0, (60, 100, 120)),
    'b) gedreht, Kanal 23,5 mm': ('wand', 20, 0, (60, 100, 120)),
    'b) gedreht, Kanal 23 mm, Mulde 24 mm nach hinten': ('wand', 19.5, 24, (60, 100, 120)),
}
KABEL_BILDER = [  # Datei, Teil, Projektion, Kamera, Definitionen
    ('pult_module_kabel_draufsicht.png', 'kabel_ansicht_weg', 'o', '125,15,20,0,0,0,330', ()),
    ('pult_module_kabel_schraeg.png', 'kabel_ansicht_weg', 'p', '125,15,15,50,0,150,330', ()),
    ('pult_module_kabel_variante_a.png', 'kabel_ansicht_weg', 'o', '125,15,20,0,0,0,330', ('kanal=16',)),
    ('pult_module_kabel_variante_a_schraeg.png', 'kabel_ansicht_weg', 'p', '125,15,15,50,0,150,330', ('kanal=16',)),
    ('pult_module_kabel_variante_b.png', 'kabel_ansicht_weg', 'o', '125,15,20,0,0,0,330', ('kanal=20', 'j1_lage="wand"')),
    ('pult_module_kabel_variante_b_schraeg.png', 'kabel_ansicht_weg', 'p', '125,15,15,50,0,150,330',
     ('kanal=20', 'j1_lage="wand"')),
]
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


def lauf(teil, ziel, extra=(), scad=None):
    r = subprocess.run([openscad(), '-o', ziel, '-D', f'teil="{teil}"', *extra, scad or SCAD],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode and 'top level object is empty' not in r.stderr:
        raise SystemExit(f'OpenSCAD-Fehler ({teil}):\n{r.stderr}')
    return r.stderr


def berichte(teil, text, stl, log):
    """Schnittkörper ausgeben, Anzahl der Kollisionen zurückgeben."""
    ks = [k for k in koerper(stl) if k[0] > GRENZE]
    print(f'{"FEHLER" if ks else "ok    "} {text}' + ('' if 'empty' not in log else ' (leer)'))
    for vol, lo, hi in ks:
        print(f'         {vol:8.2f} mm³  x {lo[0]:.1f}…{hi[0]:.1f}  y {lo[1]:.1f}…{hi[1]:.1f}  z {lo[2]:.1f}…{hi[2]:.1f}')
    return len(ks)


def dreiecke(stl):
    import numpy as np
    z = re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', open(stl).read())
    return np.array(z, float).reshape(-1, 3, 3)


def abstand(punkte, tris):
    """Kleinster Abstand der Punkte zu den Dreiecken und der Punkt dazu."""
    import numpy as np
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    n = np.cross(b - a, c - a)
    nn = (n * n).sum(1)
    gut = nn > 1e-12
    a, b, c, n, nn = a[gut], b[gut], c[gut], n[gut], nn[gut]
    best = (1e9, None)
    for p in punkte:
        d2 = np.full(len(a), 1e18)
        innen = np.ones(len(a), bool)
        for u, v in ((a, b), (b, c), (c, a)):
            e = v - u
            t = np.clip(((p - u) * e).sum(1) / (e * e).sum(1), 0, 1)
            d2 = np.minimum(d2, ((u + t[:, None] * e - p) ** 2).sum(1))
            innen &= (np.cross(e, p - u) * n).sum(1) >= 0
        d2 = np.where(innen, ((p - a) * n).sum(1) ** 2 / nn, d2)
        m = float(d2.min()) ** 0.5
        if m < best[0]:
            best = (m, p)
    return best


def kabelweg(log, stls):
    """Luft zwischen Kabelmantel und Halterung/Mulde/Pult; der Weg steht als ECHO im Log."""
    import numpy as np
    weg = np.array(eval(re.search(r'WEG (\[\[.*?\]\])', log).group(1), {'__builtins__': {}}))
    d = float(re.search(r'KABEL_D ([\d.]+)', log).group(1))
    fein = np.concatenate([np.linspace(p, q, max(2, int(np.linalg.norm(q - p) / 0.4) + 1)) for p, q in zip(weg, weg[1:])])
    erg = {}
    for name, stl in stls.items():
        # Am Steckerausgang liegt das Kabel zwangsläufig an: erste/letzte 4 mm ausnehmen. Der Pultkörper
        # hat hier keine Öffnungen, das Kabel tritt aber aus der 28,5 mm breiten Flash-Öffnung aus: dort 14 mm.
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fein, axis=0), axis=1))])
        mitte = fein[(l > (14 if name == 'Pult' else 4)) & (l < l[-1] - 4)]
        m, p = abstand(mitte, dreiecke(stl))
        erg[name] = (m - d / 2, p)
    return erg


def pruefe_kabel(tmp, pool, varianten):
    """Stecker, Litzen und Kabelweg; liefert die Zahl der Kollisionen (Varianten zählen nicht mit)."""
    fehler = 0

    def start(teil, defs=()):
        stl = os.path.join(tmp, re.sub(r'\W', '_', '_'.join((teil, *defs))) + '.stl')
        extra = [x for d in defs for x in ('-D', d)]
        return stl, pool.submit(lauf, teil, stl, extra, KABEL)

    if not varianten:
        jobs = {t: start(t) for t in ('kabel_masse', 'kabel_halterung', *KABEL_PRUEFUNGEN)}
        log = jobs['kabel_masse'][1].result()
        jobs['kabel_halterung'][1].result()
        _, lo, hi = max(koerper(jobs['kabel_halterung'][0]), key=lambda k: k[2][2] - k[1][2])
        ist = [round(hi[i] - lo[i], 2) for i in range(3)]
        soll = [float(x) for x in re.search(r'HALTER_SOLL ([\d.]+) ([\d.]+) ([\d.]+)', log).groups()]
        if any(abs(a - b) > 0.05 for a, b in zip(ist, soll)):
            raise SystemExit(f'Flash-Halterung misst {ist}, pult_module_kabel.scad rechnet mit {soll}')
        print(f'\nFlash-Halterung {ist[0]} × {ist[1]} × {ist[2]} mm, angedockt; Stecker nach Molex- und JST-Datenblatt')
        for z in re.findall(r'MASS (.*?)"', log):
            print('   ', z)
        for teil, text in KABEL_PRUEFUNGEN.items():
            stl, f = jobs[teil]
            fehler += berichte(teil, text, stl, f.result())
    laeufe = {}
    for name, (lage, kanal, versatz, winkel) in (VARIANTEN if varianten else {'Ist-Zustand': ('aussen', 0, 0, ())}).items():
        defs = (f'j1_lage="{lage}"', f'kanal={kanal}', f'versatz_y={versatz}')
        laeufe[name] = ({t: start(t, defs) for t in ('kabel_masse', 'kabel_halterung', 'kabel_mulde', 'kabel_pult')},
                        {w: start('kabel_klappe', (*defs, f'winkel={w}')) for w in winkel})
    for name, (teile, klappe) in laeufe.items():
        logs = {t: f.result() for t, (_, f) in teile.items()}
        luft = kabelweg(logs['kabel_masse'], {'Halterung': teile['kabel_halterung'][0], 'Mulde': teile['kabel_mulde'][0],
                                              'Pult': teile['kabel_pult'][0]})
        eng = min(m for m, _ in luft.values())
        print(f'{"FEHLER" if eng < 0 else "eng   " if eng < LUFT_MIN else "ok    "} Kabelweg {name}: '
              + ', '.join(f'{k} {m:.1f} mm' for k, (m, _) in luft.items()))
        if varianten:
            for z in re.findall(r'MASS (Spalt.*?|Kabell.*?|kleinster.*?|Wanne.*?|Litzenluft.*?)"', logs['kabel_masse']):
                print('        ', z)
        elif eng < 0:
            fehler += 1
        for w, (stl, f) in klappe.items():
            berichte('', f'  Klappdeckel {w}° ↔ Pult/Mulde', stl, f.result())
    return fehler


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
    nur_varianten = MODUL and '--varianten' in sys.argv
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(PARALLEL) as pool:
        if not nur_varianten:
            jobs = {t: pool.submit(lauf, t, os.path.join(tmp, t + '.stl')) for t in PRUEFUNGEN}
            for teil, text in PRUEFUNGEN.items():
                fehler += berichte(teil, text, os.path.join(tmp, teil + '.stl'), jobs[teil].result())
        if MODUL:
            fehler += pruefe_kabel(tmp, pool, nur_varianten)
    if '--bilder' in sys.argv:
        os.makedirs(DOCS, exist_ok=True)
        for datei, teil, kam in BILDER:
            ganz = ['--imgsize', '1300,1300'] if teil == 'druckplatte' else ['--imgsize', '1600,1100']
            if MODUL:
                datei = datei.replace('pult_', PRAEFIX + '_', 1)
            lauf(teil, os.path.join(DOCS, datei), ['--camera', kam, *ganz,
                                                   '--colorscheme', 'Tomorrow', '--projection', 'o' if teil == 'schnitt' else 'p'])
            print('Bild', datei)
        if MODUL:
            def bild(b):
                datei, teil, proj, kam, defs = b
                lauf(teil, os.path.join(DOCS, datei), ['--camera', kam, '--imgsize', '1600,1100', '--colorscheme', 'Tomorrow',
                                                       '--projection', proj, *[x for d in defs for x in ('-D', d)]], KABEL)
                return datei
            with ThreadPoolExecutor(4) as pool:
                for datei in pool.map(bild, KABEL_BILDER):
                    print('Bild', datei)
    if '--stl' in sys.argv:
        ziel = os.path.join(GEH, 'stl')
        os.makedirs(ziel, exist_ok=True)
        for teil in ('wanne', 'deckel', 'stifte', 'knopf'):
            print(lauf(teil, os.path.join(ziel, f'{PRAEFIX}_{teil}.stl')).count('WARNING'), 'Warnungen', teil)
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
