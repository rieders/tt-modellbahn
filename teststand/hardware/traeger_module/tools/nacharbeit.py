"""Nacharbeit am gerouteten Layout Rev M (nach tools/gnd_naehen.py), KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\nacharbeit.py [platine.kicad_pcb]

Freerouting-Leiterbahnen zerteilen die GND-Flächen. Bei einzelnen GND-Pads bleibt dann nur ein Steg der
Wärmefalle übrig oder die Stege führen auf eine Insel (DRC starved_thermal). Das Skript lässt den DRC laufen
(kicad-cli, JSON), bindet genau diese Pads voll an die Fläche an (lokale Einstellung am Pad: „vollflächig“)
und füllt neu. Wiederholter Aufruf ist unschädlich.
"""
import json
import os
import subprocess
import sys
import tempfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import route  # noqa: E402
from kicad_pfad import kicad_cli  # noqa: E402


def starved_pads(datei):
    ziel = os.path.join(tempfile.gettempdir(), 'traeger_module_drc.json')
    subprocess.run([kicad_cli(), 'pcb', 'drc', '--format', 'json', '--severity-all', '-o', ziel, datei],
                   capture_output=True)
    d = json.load(open(ziel, encoding='utf-8'))
    pads = []
    for v in d.get('violations', []):
        if v.get('type') != 'starved_thermal':
            continue
        for it in v.get('items', []):
            p = it.get('pos', {})
            if 'pad' in it.get('description', '').lower():
                pads.append((p['x'], p['y'], it['description']))
    return pads


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datei = sys.argv[1] if len(sys.argv) > 1 else route.BOARD
    ziele = starved_pads(datei)
    board = pcbnew.LoadBoard(datei)
    n = 0
    for x, y, text in ziele:
        pos = pcbnew.VECTOR2I_MM(x, y)
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() == 'GND' and pad.GetPosition() == pos:
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                    print(f'vollflächig angebunden: {fp.GetReference()} Pad {pad.GetNumber()}')
                    n += 1
    pcbnew.ZONE_FILLER(board).Fill(route.zonen(board))
    board.Save(datei)
    print(f'{n} Pads geändert, gespeichert: {datei}')


if __name__ == '__main__':
    main()
