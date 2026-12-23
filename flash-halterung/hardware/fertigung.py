"""Fertigungsdaten der Adapterplatine (Flash-Halterung) per kicad-cli (KiCad 10), ohne Plugins. Unbestückt bestellt.

    python fertigung.py     Gerber + Bohrdaten, Schaltplan-PDF, Stückliste

Ausgabe in fertigung/:
    gerber/                         Gerber + Bohrdaten (Excellon, PTH/NPTH getrennt)
    flash_adapter_gerber.zip        Upload-Datei für JLCPCB (ohne Bestückung)
    flash_adapter_tht_selbst.csv    Teile zum Selbstlöten für eine Platine
"""
import csv
import os
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, 'tools'))
from kicad_pfad import kicad_cli  # noqa: E402

PROJEKT = 'flash_adapter'
SCH = os.path.join(HIER, PROJEKT + '.kicad_sch')
PCB = os.path.join(HIER, PROJEKT + '.kicad_pcb')
AUS = os.path.join(HIER, 'fertigung')
GERBER_LAGEN = ['F.Cu', 'B.Cu', 'F.Silkscreen', 'B.Silkscreen', 'F.Mask', 'B.Mask', 'Edge.Cuts']   # ohne Paste
CLI = kicad_cli()


def lauf(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f'kicad-cli {args[0]} {args[1]} fehlgeschlagen ({r.returncode})')
    return r.stdout


def stueckliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJEKT + '_bom_roh.csv')
    lauf('sch', 'export', 'bom', '-o', tmp, '--fields', 'Reference,Value,LCSC,MPN,${QUANTITY},${EXCLUDE_FROM_BOM}',
         '--labels', 'Bezeichner,Wert,LCSC,Bestellbezeichnung,Anzahl,NichtBOM', '--group-by', 'Value,MPN',
         '--ref-range-delimiter', '', SCH)
    ziel = os.path.join(AUS, PROJEKT + '_tht_selbst.csv')
    # Pogo-Pins stehen im Schaltplan einzeln mit ihrem Signalnamen → eine Zeile
    zeilen, pogo = [], []
    for z in csv.DictReader(open(tmp, encoding='utf-8-sig', newline='')):
        if z['NichtBOM'].strip() or z['Bezeichner'].startswith('#'):
            continue
        (pogo if z['Bestellbezeichnung'] == 'P75-B1' else zeilen).append(z)
    zeilen.append(dict(Bezeichner=','.join(sorted(z['Bezeichner'] for z in pogo)), Wert='Pogo-Pin P75', LCSC='',
                       Bestellbezeichnung='P75-B1', Anzahl=len(pogo)))
    with open(ziel, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Bezeichner', 'Anzahl', 'Wert', 'Bestellbezeichnung', 'LCSC'])
        for z in zeilen:
            w.writerow([z['Bezeichner'], z['Anzahl'], z['Wert'], z['Bestellbezeichnung'], z['LCSC']])
    print(f'Stückliste: {len(zeilen)} Positionen → {os.path.relpath(ziel, HIER)}')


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
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(AUS, exist_ok=True)
    print('kicad-cli:', CLI, '–', lauf('version').strip())
    lauf('sch', 'export', 'pdf', '-o', os.path.join(HIER, PROJEKT + '_schaltplan.pdf'), SCH)
    stueckliste()
    gerber_und_bohrdaten()


if __name__ == '__main__':
    main()
