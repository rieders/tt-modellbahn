"""Fertigungsdaten für JLCPCB per kicad-cli (KiCad 10), ohne Plugins.

    python fertigung.py            alles, was mit dem aktuellen Stand geht (Einzelplatine)
    python fertigung.py --nur-bom  nur Stücklisten (geht auch ohne Platine)
    python fertigung.py --panel    Panel 6 × 1 (panel/wagendecoder_panel.kicad_pcb aus tools/panel.py):
                                   Gerber, BOM und CPL mit Bezeichnern C1_1 … C1_6
    python fertigung.py --panel --nur-bestueckung
                                   nur BOM und CPL des Panels, Gerber-ZIP bleibt unverändert

Ausgabe in fertigung/:
    gerber/                     Gerber + Bohrdaten (Excellon, PTH/NPTH getrennt)
    <projekt>_gerber.zip        Upload-Datei für JLCPCB
    <projekt>_bom_jlcpcb.csv    BOM für die Bestückung: nur SMD, nur bestückte Teile
    <projekt>_cpl_jlcpcb.csv    Bestückungsdaten (CPL): nur SMD
    <projekt>_panel_bom_v2.csv, <projekt>_panel_cpl_v4.csv    dasselbe für das Panel (das wird bestellt)
    <projekt>_tht_selbst.csv    THT-Teile zum Selbstlöten (nicht bei JLCPCB)
Außerdem: <projekt>_schaltplan.pdf im Projektordner (im README verlinkt).

kicad-cli wird über PATH, die Umgebungsvariable KICAD_CLI oder
C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe gefunden (tools/kicad_pfad.py).
"""
import csv
import math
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

PROJEKT = 'wagendecoder'
SCH = os.path.join(HIER, PROJEKT + '.kicad_sch')
PANEL = '--panel' in sys.argv
PCB = os.path.join(HIER, 'panel', PROJEKT + '_panel.kicad_pcb') if PANEL else os.path.join(HIER, PROJEKT + '.kicad_pcb')
AUS = os.path.join(HIER, 'fertigung')
NAME = PROJEKT + ('_panel' if PANEL else '')     # Präfix der Ausgabedateien
# Panel-Dateien heißen bewusst anders als die der Einzelplatine (Verwechslung beim Hochladen, 2026-12-23)
ENDUNG_BOM = '_v2.csv' if PANEL else '_jlcpcb.csv'
ENDUNG_CPL = '_v4.csv' if PANEL else '_jlcpcb.csv'      # v3: U1 (SOT-89) um 180° gedreht, v4: U1 0,62 mm nach links
GERBER_LAGEN = ['F.Cu', 'B.Cu', 'F.Paste', 'B.Paste', 'F.Silkscreen', 'B.Silkscreen',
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

    bom = os.path.join(AUS, NAME + '_bom' + ENDUNG_BOM)
    kopien = ['_1', '_2', '_3', '_4', '_5', '_6'] if PANEL else ['']
    with open(bom, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'] + (['Quantity'] if PANEL else []))
        for (wert, fp, lcsc), refs in gruppiere(smd, lambda t: (t['wert'], t['fp'], t['lcsc'])).items():
            w.writerow([wert, ','.join(r + k for k in kopien for r in sorted(refs, key=ref_sort)),
                        fp.split(':')[-1], lcsc] + ([len(refs) * len(kopien)] if PANEL else []))
    ohne_lcsc = sorted({t['ref'] for t in smd if not t['lcsc']}, key=ref_sort)

    tht_datei = os.path.join(AUS, NAME + '_tht_selbst.csv')
    with open(tht_datei, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Anzahl', 'Bezeichner', 'Wert', 'Hersteller-Nr.', 'LCSC', 'Footprint', 'Hinweis'])
        for (wert, fp, lcsc, mpn), refs in gruppiere(tht, lambda t: (t['wert'], t['fp'], t['lcsc'], t['mpn'])).items():
            hinweis = 'Montageart unbekannt (Footprint fehlt noch)' if any(
                t['art'] == '?' for t in tht if t['ref'] in refs) else ''
            w.writerow([len(refs), ','.join(sorted(refs, key=ref_sort)), wert, mpn, lcsc, fp, hinweis])
        for (wert, fp, lcsc, mpn), refs in gruppiere(dnp, lambda t: (t['wert'], t['fp'], t['lcsc'], t['mpn'])).items():
            w.writerow([0, ','.join(sorted(refs, key=ref_sort)), wert, mpn, lcsc, fp, 'unbestückt (DNP)'])

    print(f'BOM JLCPCB{" (Panel, × 6)" if PANEL else ""}: {len(smd)} SMD-Teile je Platine in {len(gruppiere(smd, lambda t: (t["wert"], t["fp"], t["lcsc"])))} Positionen')
    print(f'THT selbst: {len(tht)} Teile, unbestückt: {len(dnp)}')
    if ohne_lcsc:
        print('WARNUNG SMD ohne LCSC-Nummer:', ', '.join(ohne_lcsc))
    if unklar:
        print('WARNUNG Montageart unbekannt (Footprint fehlt, als THT gelistet):', ', '.join(sorted(unklar, key=ref_sort)))


# ------------------------------------------------------------------ Platine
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


# Drehkorrektur KiCad → JLCPCB (Nulllage der JLCPCB-Bibliothek weicht ab), Muster auf den Footprint-Namen.
# Werte wie in den verbreiteten Tabellen (JLC-Kicad-Tools / kicad-jlcpcb-tools); nach dem Hochladen in der
# Bestückungsvorschau von JLCPCB kontrollieren (Pin 1, Polarität).
DREH_KORREKTUR = [
    (r'^SOT-23', 180),            # SOT-23, SOT-23-5, SOT-23-6
    (r'^TSOT-23', 180),
    (r'^SOT-363|^SOT-353|^SC-70', 180),
    (r'^SOT-89', 180),            # JLCPCB-Vorschau 2026-12-23 und EasyEDA-Footprint C14289
    (r'^SOT-223', 180),
    (r'^(.*?_|V)?QFN-(16|20|24|28|40)(-|_|$)', 270),     # VQFN-20 (ATtiny1616)
    (r'^SOIC-', 270),
    (r'^HTSSOP-|^TSSOP-|^MSOP-|^SOP-', 270),
    (r'^CP_Elec', 180),
]


def dreh_korrektur(package):
    for muster, grad in DREH_KORREKTUR:
        if re.search(muster, package):
            return grad
    return 0


# Versatz KiCad-Ursprung → Ursprung des JLCPCB-Footprints: mm im KiCad-Footprint bei 0°, y nach oben.
# SOT-89 (EasyEDA-Footprint C14289, abgerufen 2026-12-23): Bei KiCad liegt der Ursprung in der Gehäusemitte, bei JLCPCB
# 0,624 mm daneben auf der Pinseite. Die verbreiteten Tabellen führen dafür nur die Drehung (Versatz 0/0).
VERSATZ = [
    (r'^SOT-89', (-0.62, 0.0)),
]


def versatz(package, rot):
    """Versatz in Platinenkoordinaten; rot = Drehung des KiCad-Footprints (ohne Drehkorrektur)."""
    for muster, (dx, dy) in VERSATZ:
        if re.search(muster, package):
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            return dx * c - dy * s, dx * s + dy * c
    return 0.0, 0.0


def cpl():
    tmp = os.path.join(tempfile.gettempdir(), NAME + '_pos.csv')
    lauf('pcb', 'export', 'pos', '-o', tmp, '--format', 'csv', '--units', 'mm', '--side', 'both',
         '--smd-only', '--exclude-dnp', PCB)
    ziel = os.path.join(AUS, NAME + '_cpl' + ENDUNG_CPL)
    n, korrigiert, verschoben = 0, OrderedDict(), OrderedDict()
    with open(tmp, encoding='utf-8', newline='') as f, open(ziel, 'w', encoding='utf-8', newline='') as g:
        w = csv.writer(g)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for z in csv.DictReader(f):
            seite = 'Top' if z['Side'].strip().lower() in ('top', 'front') else 'Bottom'
            k = dreh_korrektur(z['Package'])
            if k:
                korrigiert.setdefault((z['Package'], k), []).append(z['Ref'])
            rot = (float(z['Rot']) + k) % 360
            dx, dy = versatz(z['Package'], float(z['Rot']))
            if dx or dy:
                if seite != 'Top':
                    raise SystemExit(f"{z['Ref']}: Versatz ist nur für die Oberseite geprüft")
                verschoben.setdefault((z['Package'], round(dx, 3), round(dy, 3)), []).append(z['Ref'])
            w.writerow([z['Ref'], f"{float(z['PosX']) + dx:.4f}mm", f"{float(z['PosY']) + dy:.4f}mm", seite,
                        f"{rot:.1f}"])
            n += 1
    print(f'CPL: {n} SMD-Bauteile → {os.path.relpath(ziel, HIER)}')
    for (pkg, k), refs in korrigiert.items():
        print(f'  Drehung +{k}°: {pkg} ({", ".join(sorted(refs, key=ref_sort))})')
    for (pkg, dx, dy), refs in verschoben.items():
        print(f'  Versatz X {dx:+.2f} / Y {dy:+.2f} mm: {pkg} ({", ".join(sorted(refs, key=ref_sort))})')
    print('Hinweis: Drehungen in der JLCPCB-Bestückungsvorschau prüfen (Bibliotheksnullage kann abweichen).')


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
    if '--nur-bestueckung' not in sys.argv:
        gerber_und_bohrdaten()
    cpl()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
