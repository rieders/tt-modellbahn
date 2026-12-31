"""Fertigungsdaten des Lokpuffers per kicad-cli (KiCad 10), ohne Plugins. Unbestückt bestellt.

    python fertigung.py            Einzelplatine: Gerber + Bohrdaten, Schaltplan-PDF, LCSC-Warenkorb
    python fertigung.py --panel    Panel 6 × 1 (panel/lokpuffer_panel.kicad_pcb aus tools/panel.py): Gerber + Bohrdaten

Ausgabe in fertigung/:
    gerber/ bzw. gerber_panel/      Gerber + Bohrdaten (Excellon, PTH/NPTH getrennt)
    lokpuffer[_panel]_gerber.zip    Upload-Datei für JLCPCB (ohne Bestückung)
    lokpuffer_lcsc_warenkorb.csv    Teile für ANZAHL Puffer (10 + 10 %), auf LCSC-Mindestmengen aufgerundet;
                                    im LCSC-BOM-Tool hochladen, nur LCSC-Nummer und Menge.
                                    Bezeichner, Werte und Preise stehen in der Konsolenausgabe
"""
import csv
import math
import os
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'tools'))
from kicad_pfad import kicad_cli  # noqa: E402

PROJEKT = 'lokpuffer'
SCH = os.path.join(HIER, PROJEKT + '.kicad_sch')
PANEL = '--panel' in sys.argv
PCB = os.path.join(HIER, 'panel', PROJEKT + '_panel.kicad_pcb') if PANEL else os.path.join(HIER, PROJEKT + '.kicad_pcb')
AUS = os.path.join(HIER, 'fertigung')
NAME = PROJEKT + ('_panel' if PANEL else '')
GERBER_LAGEN = ['F.Cu', 'B.Cu', 'F.Silkscreen', 'B.Silkscreen', 'F.Mask', 'B.Mask', 'Edge.Cuts']   # ohne Paste
CLI = kicad_cli()

ANZAHL = 11            # 10 Puffer + 10 % Reserve

# LCSC-Mindestmengen und Preisstaffel (USD) – abgefragt 2026-12-22 über die LCSC-Produktschnittstelle.
# Vor der Bestellung im Warenkorb kontrollieren; Preise ändern sich.
LCSC_DATEN = {
    'C427756': (1, [(1, 1.5137), (10, 1.24), (30, 1.0883), (100, 0.9184)]),       # Stand 2026-12-31
    'C17414': (100, [(100, 0.0032), (1000, 0.0024)]),                              # Stand 2026-12-31
    'C14663': (100, [(100, 0.0045), (1000, 0.0035)]),
    'C173428': (50, [(50, 0.0158), (500, 0.013)]),
    'C25804': (100, [(100, 0.0017), (1000, 0.0013)]),
    'C35218': (20, [(20, 0.034), (200, 0.0272)]),
    'C52801': (50, [(50, 0.0139), (500, 0.0105)]),
    'C167883': (10, [(10, 0.0791), (100, 0.0618)]),     # Ersatz für C83472, siehe ERSATZ
    'C8598': (20, [(20, 0.0239), (200, 0.0179)]),
}
# Schaltplanteil → bei LCSC bestellbarer Ersatz mit gleichem Footprint (4 × 4 mm, Anschlüsse wie SWPA4030)
ERSATZ = {'C83472': ('C167883', 'FNR4030S220MT')}
# Von Hand nachgelötet, nicht im Schaltplan der Rev A: LCSC-Nummer → (Bezeichner, Wert, MPN)
HANDTEILE = {'C17414': dict(refs=['R3'], wert='10k 0805', mpn='0805W8F1002T5E', fp='')}   # Entladewiderstand, PFLICHT
HINWEIS = {'C167883': 'Ersatz für SWPA4030S220MT (C83472, bei LCSC nicht abrufbar): Cjiang FNR4030S220MT, 22 µH, '
                      '1,2 A, 292 mΩ, 4×4×3 mm. Flacher: FNR4020S220MT (C167838, 2 mm, 455 mΩ)'}


def lauf(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f'kicad-cli {args[0]} {args[1]} fehlgeschlagen ({r.returncode})')
    return r.stdout


def stueckliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJEKT + '_bom_roh.csv')
    lauf('sch', 'export', 'bom', '-o', tmp,
         '--fields', 'Reference,Value,Footprint,LCSC,MPN,${DNP},${EXCLUDE_FROM_BOM}',
         '--labels', 'Ref,Wert,Footprint,LCSC,MPN,DNP,NichtBOM', '--ref-range-delimiter', '', SCH)
    teile = {}
    with open(tmp, encoding='utf-8-sig', newline='') as f:
        for z in csv.DictReader(f):
            refs = [r.strip() for r in z['Ref'].split(',') if r.strip() and not r.startswith('#')]
            if not refs or z['NichtBOM'].strip() or z['DNP'].strip() or not z['LCSC']:
                continue
            t = teile.setdefault(z['LCSC'], dict(refs=[], wert=z['Wert'], mpn=z['MPN'], fp=z['Footprint']))
            t['refs'] += refs
    return teile


def preis(staffel, n):
    p = staffel[0][1]
    for ab, pr in staffel:
        if n >= ab:
            p = pr
    return p


def warenkorb():
    teile = {**stueckliste(), **HANDTEILE}
    ziel = os.path.join(AUS, PROJEKT + '_lcsc_warenkorb.csv')
    summe = 0.0
    with open(ziel, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['LCSC Part Number', 'Quantity'])
        for lcsc, t in sorted(teile.items(), key=lambda kv: kv[1]['refs'][0]):
            bedarf = len(t['refs']) * ANZAHL
            if lcsc in ERSATZ:
                lcsc, t = ERSATZ[lcsc][0], {**t, 'mpn': ERSATZ[lcsc][1]}
            mind, staffel = LCSC_DATEN.get(lcsc, (1, [(1, 0.0)]))
            menge = max(bedarf, mind)
            menge = int(math.ceil(menge / mind) * mind) if mind > 1 else menge
            pr = preis(staffel, menge)
            summe += pr * menge
            w.writerow([lcsc, menge])
            print(f'  {lcsc:>8} {menge:4} (Bedarf {bedarf:3})  {" ".join(t["refs"]):12} {t["wert"]:10} '
                  f'{t["mpn"]:16} {pr:.4f} {pr * menge:6.2f} USD  {HINWEIS.get(lcsc, "")}')
    print(f'LCSC-Warenkorb für {ANZAHL} Puffer: {len(teile)} Positionen, ca. {summe:.2f} USD (ohne Versand) '
          f'→ {os.path.relpath(ziel, HIER)}')


def gerber_und_bohrdaten():
    gdir = os.path.join(AUS, 'gerber_panel' if PANEL else 'gerber')
    os.makedirs(gdir, exist_ok=True)
    for alt in os.listdir(gdir):
        os.remove(os.path.join(gdir, alt))
    lauf('pcb', 'export', 'gerbers', '-o', gdir + os.sep, '--layers', ','.join(GERBER_LAGEN),
         '--subtract-soldermask', '--no-netlist', PCB)
    lauf('pcb', 'export', 'drill', '-o', gdir + os.sep, '--format', 'excellon', '--excellon-units', 'mm',
         '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2', PCB)
    zipname = os.path.join(AUS, NAME + '_gerber.zip')
    with zipfile.ZipFile(zipname, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(os.listdir(gdir)):
            z.write(os.path.join(gdir, n), n)
    print(f'Gerber + Bohrdaten: {len(os.listdir(gdir))} Dateien → {os.path.relpath(zipname, HIER)}')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(AUS, exist_ok=True)
    print('kicad-cli:', CLI, '–', lauf('version').strip())
    if not PANEL:
        lauf('sch', 'export', 'pdf', '-o', os.path.join(HIER, PROJEKT + '_schaltplan.pdf'), SCH)
        warenkorb()
    if not os.path.isfile(PCB):
        raise SystemExit(f'Keine Platine ({os.path.relpath(PCB, HIER)})')
    gerber_und_bohrdaten()


if __name__ == '__main__':
    main()
