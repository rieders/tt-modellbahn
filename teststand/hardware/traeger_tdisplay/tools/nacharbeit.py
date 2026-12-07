"""Gezielte Nacharbeit am gerouteten Layout Rev A (nach tools/route.py), KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\nacharbeit.py [platine.kicad_pcb]

Freerouting streut von Lauf zu Lauf. Für Rev A wurde der vollständig verbundene Lauf übernommen und
hier von Hand nachgebessert:

1. TP5 (Messpunkt VM) hing über eine 0,5-mm-Leitung direkt am Kelvin-Eingang IN− des INA180 (U3 Pin 4).
   Laststrom floss darüber nicht, aber ein 30-mm-Stich am Messeingang ist unsauber. Die beiden Stücke ab
   U3.4 werden gestrichen, TP5 bekommt einen eigenen Weg ab der VM-Schiene bei R4 Pad 2 (x = 49,5 mm,
   rechts an U3 vorbei, frei laut DRC).
2. Footprint-Felder LCSC/MPN/Description wie im Schaltplan (DRC-Abgleich Schaltplan ↔ Platine).
3. GND-Flächen neu füllen.

Leiterbahnen werden auf Dateiebene gestrichen: Entfernen per pcbnew bringt in KiCad 10 die SWIG-Typen
durcheinander (danach liefern Zonen nur noch rohe Zeiger).
"""
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import platine  # noqa: E402
import route  # noqa: E402

OX = OY = 100.0

# gestrichen: (Netz, Start, Ende) in Platinenkoordinaten (mm)
STREICHEN = [
    ('VM', (47.138, 15.45), (47.696, 16.008)),
    ('VM', (47.696, 16.008), (47.696, 31.613)),
]
# neu: (Netz, Breite, Lage, Punkte)
NEU = [
    ('VM', 0.5, pcbnew.F_Cu, [(50.9, 10.52), (50.9, 13.5), (49.5, 14.9), (49.5, 29.8), (47.696, 31.613)]),
]


def streichen(datei):
    text = open(datei, encoding='utf-8').read()
    for net, a, e in STREICHEN:
        muster = (r'\n\t\(segment\n\t\t\(start {} {}\)\n\t\t\(end {} {}\)\n[^)]*\)\n\t\t\(layer "[FB]\.Cu"\)\n'
                  r'\t\t\(net "{}"\)\n\t\t\(uuid "[0-9a-f-]+"\)\n\t\)').format(
            *(re.escape(f'{v + o:g}') for v, o in ((a[0], OX), (a[1], OY), (e[0], OX), (e[1], OY))), re.escape(net))
        text, n = re.subn(muster, '', text)
        if n != 1:
            raise SystemExit(f'Stück {net} {a}→{e}: {n} Treffer statt 1')
    open(datei, 'w', encoding='utf-8', newline='').write(text)
    print(f'gestrichen: {len(STREICHEN)} Stücke')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datei = sys.argv[1] if len(sys.argv) > 1 else route.BOARD
    streichen(datei)
    board = pcbnew.LoadBoard(datei)
    for net, breite, lage, pts in NEU:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I_MM(a[0] + OX, a[1] + OY))
            t.SetEnd(pcbnew.VECTOR2I_MM(b[0] + OX, b[1] + OY))
            t.SetWidth(pcbnew.FromMM(breite))
            t.SetLayer(lage)
            t.SetNet(board.FindNet(net))
            board.Add(t)
    print(f'neu: {sum(len(p) - 1 for *_, p in NEU)} Stücke')
    teile, _ = platine.netzliste()
    n = 0
    for fp in board.GetFootprints():
        for k, v in teile.get(fp.GetReference(), {}).get('felder', {}).items():
            if v or fp.HasField(k):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)      # nicht auf den Bestückungsdruck
                n += 1
    print(f'Felder gesetzt: {n}')
    pcbnew.ZONE_FILLER(board).Fill(route.zonen(board))
    board.Save(datei)
    print('gespeichert:', datei)


if __name__ == '__main__':
    main()
