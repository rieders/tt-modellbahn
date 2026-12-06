"""Prüft den erzeugten Schaltplan:

1. Netzliste aus KiCad (kicad-cli) gegen die Soll-Netze in schaltung.py
2. Netze mit nur einem Anschluss (Tippfehler im Netznamen)
3. optional (--lcsc): LCSC-Nummern gegen die JLCPCB-Teile-API

    python pruefe.py [--lcsc]
"""
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from kicad_gen import PROJECT  # noqa: E402
from sexpr import find, findall, parse  # noqa: E402
import schaltung as sch  # noqa: E402

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
from kicad_pfad import kicad_cli  # noqa: E402

KICAD_CLI = kicad_cli()


def netzliste():
    tmp = os.path.join(tempfile.gettempdir(), PROJECT + '.net')
    subprocess.run([KICAD_CLI, 'sch', 'export', 'netlist', '-o', tmp, os.path.join(OUT, PROJECT + '.kicad_sch')],
                   check=True, capture_output=True)
    root = parse(open(tmp, encoding='utf-8').read())[0]
    ist = {}
    for net in findall(find(root, 'nets'), 'net'):
        name = find(net, 'name')[1].split('/')[-1]
        for node in findall(net, 'node'):
            ist[(find(node, 'ref')[1], find(node, 'pin')[1])] = name
    return ist


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ist = netzliste()
    fehler = 0
    zaehler = defaultdict(int)
    for blatt in sch.BLAETTER:
        for p in blatt.parts():
            if p.ref.startswith('#'):
                continue
            for pin, soll in p.nets.items():
                if soll is None:
                    continue
                zaehler[soll] += 1
                got = ist.get((p.ref, pin))
                if got is None or got.lstrip('/') != soll:
                    print(f'FEHLER {p.ref}.{pin}: soll {soll}, ist {got}')
                    fehler += 1
    einzeln = [n for n, c in zaehler.items() if c < 2]
    for n in einzeln:
        print(f'WARNUNG Netz mit nur einem Anschluss: {n}')
    print(f'{len(ist)} Pins in der Netzliste, {fehler} Abweichungen, {len(einzeln)} Einzelnetze')

    if '--lcsc' in sys.argv:
        url = 'https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
        teile = {}
        for blatt in sch.BLAETTER:
            for p in blatt.parts():
                if p.lcsc:
                    teile.setdefault(p.lcsc, []).append(f'{p.ref} {p.value}')
        for c, refs in sorted(teile.items()):
            body = json.dumps({'keyword': c, 'currentPage': 1, 'pageSize': 3}).encode()
            req = urllib.request.Request(url, body, {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
            lst = json.load(urllib.request.urlopen(req, timeout=30))['data']['componentPageInfo']['list'] or []
            hit = next((x for x in lst if x['componentCode'] == c), None)
            if not hit:
                print(f'LCSC {c}: NICHT GEFUNDEN  ({", ".join(refs)})')
                continue
            typ = hit['componentLibraryType'] + ('/pref' if hit.get('preferredComponentFlag') else '')
            print(f'LCSC {c:>9} | {hit["componentModelEn"][:28]:28} | {hit.get("componentSpecificationEn", "")[:14]:14} | '
                  f'{typ:12} | Lager {hit["stockCount"]:>8} | {hit.get("describe", "")[:60]} | {", ".join(refs)[:40]}')
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.exit(main())
