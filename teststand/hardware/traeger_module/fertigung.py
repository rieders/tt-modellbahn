"""Fertigungsdaten der Trägerplatine Rev M (nur Rohplatine bei JLCPCB) per kicad-cli (KiCad 10), ohne Plugins.

    python fertigung.py            alles, was mit dem aktuellen Stand geht
    python fertigung.py --nur-bom  nur Stückliste (geht auch ohne Platine)

Ausgabe in fertigung/:
    gerber/                     Gerber + Bohrdaten (Excellon, PTH/NPTH getrennt)
    <projekt>_gerber.zip        Upload-Datei für JLCPCB (Rohplatine, ohne Bestückung)
    <projekt>_tht_selbst.csv    alle Bauteile zum Selbstlöten (Bezugsquelle siehe docs/aufbau.md)
Außerdem: <projekt>_schaltplan.pdf im Projektordner.
Rev M hat keine SMD-Bestückung: keine JLCPCB-BOM, keine CPL.

kicad-cli wird über PATH, die Umgebungsvariable KICAD_CLI oder
C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe gefunden (tools/kicad_pfad.py).
"""
import csv
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import OrderedDict

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'tools'))
from kicad_pfad import kicad_cli, kicad_share  # noqa: E402

PROJEKT = 'traeger_module'
SCH = os.path.join(HIER, PROJEKT + '.kicad_sch')
PCB = os.path.join(HIER, PROJEKT + '.kicad_pcb')
AUS = os.path.join(HIER, 'fertigung')
GERBER_LAGEN = ['F.Cu', 'B.Cu', 'F.Silkscreen', 'B.Silkscreen',
                'F.Mask', 'B.Mask', 'Edge.Cuts']
CLI = kicad_cli()


def lauf(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f'kicad-cli {args[0]} {args[1]} fehlgeschlagen ({r.returncode})')
    return r.stdout


# ------------------------------------------------------------------ SMD oder THT?
def fp_bibliotheken():
    libs = {}
    for tabelle, basis in ((os.path.join(HIER, 'fp-lib-table'), HIER),):
        for m in re.finditer(r'\(name "([^"]+)"\)\(type "KiCad"\)\(uri "([^"]+)"\)', open(tabelle, encoding='utf-8').read()):
            libs[m.group(1)] = m.group(2).replace('${KIPRJMOD}', basis)
    return libs


def montageart(footprint, eigene=fp_bibliotheken()):
    """'smd', 'tht' oder '?' aus dem (attr ...) der Footprint-Datei."""
    if ':' not in footprint:
        return '?'
    lib, name = footprint.split(':', 1)
    ordner = eigene.get(lib) or os.path.join(kicad_share(), 'footprints', lib + '.pretty')
    datei = os.path.join(ordner, name + '.kicad_mod')
    if not os.path.isfile(datei):
        return '?'
    text = open(datei, encoding='utf-8').read()
    if re.search(r'\(attr[^)]*\bsmd\b', text):
        return 'smd'
    if re.search(r'\(attr[^)]*\bthrough_hole\b', text) or 'thru_hole' in text:
        return 'tht'
    return 'smd' if '(pad' in text and 'thru_hole' not in text else '?'


# ------------------------------------------------------------------ Stücklisten
def stueckliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJEKT + '_bom_roh.csv')
    lauf('sch', 'export', 'bom', '-o', tmp,
         '--fields', 'Reference,Value,Footprint,LCSC,MPN,${DNP},${EXCLUDE_FROM_BOM}',
         '--labels', 'Ref,Wert,Footprint,LCSC,MPN,DNP,NichtBOM',
         '--ref-range-delimiter', '', SCH)
    teile = []
    with open(tmp, encoding='utf-8-sig', newline='') as f:
        for z in csv.DictReader(f):
            for ref in [r.strip() for r in z['Ref'].split(',') if r.strip()]:
                teile.append(dict(ref=ref, wert=z['Wert'], fp=z['Footprint'], lcsc=z['LCSC'], mpn=z['MPN'],
                                  dnp=bool(z['DNP'].strip()), nicht_bom=bool(z['NichtBOM'].strip())))
    return teile


def gruppiere(teile, schluessel):
    g = OrderedDict()
    for t in teile:
        g.setdefault(schluessel(t), []).append(t['ref'])
    return g


def ref_sort(r):
    m = re.match(r'([A-Za-z#]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def stuecklisten_schreiben():
    teile = [t for t in stueckliste() if not t['nicht_bom'] and not t['ref'].startswith('#')]
    for t in teile:
        t['art'] = montageart(t['fp'])
    unklar = [t['ref'] for t in teile if t['art'] == '?']
    smd = [t for t in teile if t['art'] == 'smd' and not t['dnp']]
    tht = [t for t in teile if t['art'] != 'smd' and not t['dnp']]
    dnp = [t for t in teile if t['dnp']]

    tht_datei = os.path.join(AUS, PROJEKT + '_tht_selbst.csv')
    with open(tht_datei, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Anzahl', 'Bezeichner', 'Wert', 'Hersteller-Nr.', 'LCSC', 'Footprint', 'Hinweis'])
        for (wert, fp, lcsc, mpn), refs in gruppiere(tht, lambda t: (t['wert'], t['fp'], t['lcsc'], t['mpn'])).items():
            hinweis = 'Montageart unbekannt (Footprint fehlt noch)' if any(
                t['art'] == '?' for t in tht if t['ref'] in refs) else ''
            w.writerow([len(refs), ','.join(sorted(refs, key=ref_sort)), wert, mpn, lcsc, fp, hinweis])
        for (wert, fp, lcsc, mpn), refs in gruppiere(dnp, lambda t: (t['wert'], t['fp'], t['lcsc'], t['mpn'])).items():
            w.writerow([0, ','.join(sorted(refs, key=ref_sort)), wert, mpn, lcsc, fp, 'unbestückt (DNP)'])

    if smd:
        print('WARNUNG SMD-Teile in der Stückliste (Rev M soll nur THT haben):', ', '.join(t['ref'] for t in smd))
    print(f'THT selbst: {len(tht)} Teile, unbestückt: {len(dnp)}')
    if unklar:
        print('WARNUNG Montageart unbekannt (Footprint fehlt, als THT gelistet):', ', '.join(sorted(unklar, key=ref_sort)))


# ------------------------------------------------------------------ Platine
def gerber_und_bohrdaten():
    gdir = os.path.join(AUS, 'gerber')
    os.makedirs(gdir, exist_ok=True)
    for alt in os.listdir(gdir):
        os.remove(os.path.join(gdir, alt))
    lauf('pcb', 'export', 'gerbers', '-o', gdir + os.sep, '--layers', ','.join(GERBER_LAGEN),
         '--subtract-soldermask', '--no-netlist', PCB)
    lauf('pcb', 'export', 'drill', '-o', gdir + os.sep, '--format', 'excellon', '--excellon-units', 'mm',
         '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2', PCB)
    zipname = os.path.join(AUS, PROJEKT + '_gerber.zip')
    with zipfile.ZipFile(zipname, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(os.listdir(gdir)):
            z.write(os.path.join(gdir, n), n)
    print(f'Gerber + Bohrdaten: {len(os.listdir(gdir))} Dateien → {os.path.relpath(zipname, HIER)}')


def main():
    os.makedirs(AUS, exist_ok=True)
    print('kicad-cli:', CLI, '–', lauf('version').strip())
    lauf('sch', 'export', 'pdf', '-o', os.path.join(HIER, PROJEKT + '_schaltplan.pdf'), SCH)
    stuecklisten_schreiben()
    if '--nur-bom' in sys.argv:
        return
    if not os.path.isfile(PCB):
        print(f'Keine Platine ({os.path.basename(PCB)}) – Gerber, Bohrdaten und CPL übersprungen.')
        return
    gerber_und_bohrdaten()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
