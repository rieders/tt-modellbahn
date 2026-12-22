"""Prüft, ob der Lokpuffer an jeder Trennlinie gekürzt werden kann, ohne dass Verbindungen fehlen.

Aufruf (Python von KiCad 10):  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\trennpruefung.py
Für jede Trennlinie x = t: alles rechts von t (Bauteile, Leiterbahnen, Vias, Flächen) wird netzlos gemacht,
Leiterbahnen über der Linie werden bei t gekappt. Danach darf keine Verbindung offen sein.
Die Platinendatei wird nicht verändert. Rückgabe: Exit-Code 0 = alle Trennlinien ok.
"""
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from platine import OX, PCB, TRENN  # noqa: E402


def x_mm(v):
    return pcbnew.ToMM(v) - OX


def pruefe(t):
    board = pcbnew.LoadBoard(PCB)
    leer = board.FindNet('') or pcbnew.NETINFO_LIST.OrphanedItem()
    for f in board.GetFootprints():
        if x_mm(f.GetPosition().x) > t:
            for p in f.Pads():
                p.SetNet(leer)
    for i in range(board.GetAreaCount()):
        z = board.GetArea(i)
        if not z.GetIsRuleArea():
            z.SetNet(leer)              # Flächen zählen nicht: Freerouting verbindet alles mit Leiterbahnen
    for tr in board.GetTracks():
        if tr.GetClass() == 'PCB_VIA':
            if x_mm(tr.GetPosition().x) > t:
                tr.SetNet(leer)
            continue
        a, b = tr.GetStart(), tr.GetEnd()
        xa, xb = x_mm(a.x), x_mm(b.x)
        if xa > t and xb > t:
            tr.SetNet(leer)
        elif xa > t or xb > t:          # über der Linie: rechten Teil kappen
            innen, aussen = (b, a) if xa > t else (a, b)
            k = (t - x_mm(innen.x)) / (x_mm(aussen.x) - x_mm(innen.x))
            neu = pcbnew.VECTOR2I(int(innen.x + k * (aussen.x - innen.x)), int(innen.y + k * (aussen.y - innen.y)))
            if xa > t:
                tr.SetStart(neu)
            else:
                tr.SetEnd(neu)
    board.BuildConnectivity()
    return board.GetConnectivity().GetUnconnectedCount(False)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    fehler = 0
    for i, t in enumerate(TRENN):
        n = pruefe(t)
        print(f'Trennlinie {i + 1} (x = {t:.1f} mm, {i + 1} Kondensator{"en" if i else ""} bleiben): '
              + ('ok' if n == 0 else f'{n} offene Verbindungen'))
        fehler += n
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
