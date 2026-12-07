"""Gezielte Nacharbeit am gerouteten Layout Rev A (nach tools/route.py), KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\nacharbeit.py [platine.kicad_pcb]

Freerouting streut von Lauf zu Lauf. Für Rev A wurde der vollständig verbundene Lauf übernommen und
hier von Hand nachgebessert. Jeder Schritt ist wiederholbar: was schon geändert ist, wird übersprungen.

1. TP5 (Messpunkt VM) hing über eine 0,5-mm-Leitung direkt am Kelvin-Eingang IN− des INA180 (U3 Pin 4).
   Laststrom floss darüber nicht, aber ein 30-mm-Stich am Messeingang ist unsauber. Die beiden Stücke ab
   U3.4 werden gestrichen, TP5 bekommt einen eigenen Weg ab der VM-Schiene bei R4 Pad 2 (x = 49,5 mm,
   rechts an U3 vorbei).
2. INA180 ohne 0,14-mm-Leitungen: GND (Pin 2) geht über ein Via links neben dem Pin auf die GND-Fläche
   unten, ISENSE_RAW läuft mit 0,2 mm allein durch den Kanal zwischen den Pinreihen. Dafür rückt die linke
   Kelvin-Leitung von x = 43,55 auf 43,0 und C9 samt +3V3-Via um 0,35 mm nach links (gleicher Stand wie
   tools/vorrouten.py und tools/platine.py).
3. Einschnürungen: Freerouting hat an U9 drei Stücke auf 0,15 mm verengt; alle Stücke < 0,2 mm werden auf
   0,2 mm gesetzt (passt laut DRC). Zwei Reststücke von 0,0005 mm und die beiden danach frei endenden, doppelt verlegten Stücke
   (REL_DRV an Q2, OUT1 an R13) fallen weg (DRC track_dangling).
3a. Footprint-Felder LCSC/MPN/Description wie im Schaltplan, unsichtbar (DRC-Abgleich Schaltplan ↔ Platine).
4. GND-Flächen neu füllen (danach tools/gnd_naehen.py und tools/beschriftung.py).

Leiterbahnen werden auf Dateiebene gestrichen: Entfernen per pcbnew bringt in KiCad 10 die SWIG-Typen
durcheinander (danach liefern Zonen nur noch rohe Zeiger).
"""
import os
import re
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import platine  # noqa: E402
import route  # noqa: E402

OX = OY = 100.0
F, B = pcbnew.F_Cu, pcbnew.B_Cu

# Schritt: (Name, gestrichen, neu, Bauteile versetzt)
#   gestrichen: ('seg', Netz, Start, Ende) oder ('via', Netz, Position)
#   neu:        ('seg', Netz, Breite, Lage, Punkte, fixiert) oder ('via', Netz, Position, Ø, Bohrung, fixiert)
SCHRITTE = [
    ('TP5 weg vom Kelvin-Eingang',
     [('seg', 'VM', (47.138, 15.45), (47.696, 16.008)),
      ('seg', 'VM', (47.696, 16.008), (47.696, 31.613))],
     [('seg', 'VM', 0.5, F, [(50.9, 10.52), (50.9, 13.5), (49.5, 14.9), (49.5, 29.8), (47.696, 31.613)], False)],
     {}),
    ('INA180 ohne 0,14-mm-Leitungen',
     [('seg', 'ISENSE_RAW', (44.86, 13.55), (46.195, 13.55)),
      ('seg', 'ISENSE_RAW', (46.195, 13.55), (46.195, 16.3)),
      ('seg', 'ISENSE_RAW', (46.195, 16.3), (45.18, 17.3)),
      ('seg', 'ISENSE_RAW', (45.18, 17.3), (45.18, 18.0)),
      ('seg', 'GND', (44.86, 14.5), (45.855, 14.5)),
      ('seg', 'GND', (45.855, 14.5), (45.855, 16.0)),
      ('seg', 'GND', (45.855, 16.0), (44.2, 16.6)),
      ('seg', 'GND', (42.5, 15.28), (42.5, 16.6)),
      ('seg', 'VIN', (44.3, 11.0), (43.55, 11.75)),
      ('seg', 'VIN', (43.55, 11.75), (43.55, 15.45)),
      ('seg', 'VIN', (43.55, 15.45), (44.86, 15.45)),
      ('seg', '+3V3', (45.6, 12.5), (42.5, 12.4)),
      ('seg', '+3V3', (42.5, 12.4), (42.5, 13.72)),
      ('via', '+3V3', (42.5, 12.4))],
     [('seg', 'VIN', 0.25, F, [(44.3, 11.0), (43.0, 12.3), (43.0, 15.45), (44.86, 15.45)], True),
      ('seg', 'ISENSE_RAW', 0.2, F, [(44.86, 13.55), (46.0, 13.55), (46.0, 16.4), (45.18, 17.22), (45.18, 18.0)], True),
      ('seg', 'GND', 0.3, F, [(44.86, 14.5), (43.7, 14.5)], True),
      ('via', 'GND', (43.7, 14.5), 0.6, 0.3, True),
      ('seg', '+3V3', 0.25, B, [(45.6, 12.5), (42.15, 12.4)], True),
      ('seg', '+3V3', 0.25, F, [(42.15, 12.4), (42.15, 13.72)], True),
      ('via', '+3V3', (42.15, 12.4), 0.6, 0.3, True),
      ('seg', 'GND', 0.3, F, [(42.15, 15.28), (42.5, 16.6)], True)],
     {'C9': (42.15, 14.5)}),
]

# Reststücke ohne Anschluss: (Netz, Start, Ende) wörtlich wie in der Datei
STUMMEL = [('REL_DRV', '188.438 113.356', '188.4375 113.3565'),
           ('OUT1', '161.7055 119.2565', '161.706 119.2565'),
           # danach freie Enden: doppelt verlegte Stücke neben der eigentlichen Verbindung
           ('REL_DRV', '188.4375 113.3565', '188.4375 115'),
           ('OUT1', '161.706 119.2565', '162.5 118.4625')]
MIN_BREITE = 0.2

BLOCK = re.compile(r'\n\t\((segment|via)\n.*?\n\t\)', re.S)


def _xy(text, schluessel):
    m = re.search(r'\(%s ([-\d.]+) ([-\d.]+)' % schluessel, text)
    return (round(float(m.group(1)) - OX, 3), round(float(m.group(2)) - OY, 3)) if m else None


def _netz(text):
    m = re.search(r'\(net "([^"]*)"\)', text)
    return m.group(1) if m else None


def streichen(datei, weg):
    """Entfernt die genannten Stücke/Vias auf Dateiebene, liefert die Zahl der Treffer."""
    text = open(datei, encoding='utf-8').read()
    ziele = set()
    for w in weg:
        if w[0] == 'seg':
            ziele.add(('segment', w[1], frozenset((tuple(w[2]), tuple(w[3])))))
        else:
            ziele.add(('via', w[1], tuple(w[2])))
    treffer = []

    def ersetze(m):
        art, inhalt = m.group(1), m.group(0)
        if art == 'segment':
            k = ('segment', _netz(inhalt), frozenset((_xy(inhalt, 'start'), _xy(inhalt, 'end'))))
        else:
            k = ('via', _netz(inhalt), _xy(inhalt, 'at'))
        if k in ziele:
            treffer.append(k)
            return ''
        return inhalt

    text = BLOCK.sub(ersetze, text)
    open(datei, 'w', encoding='utf-8', newline='').write(text)
    return len(treffer)


def kleinkram(datei):
    """Stummel streichen, Stücke unter MIN_BREITE verbreitern (Dateiebene)."""
    text = open(datei, encoding='utf-8').read()
    zaehler = {'weg': 0, 'breiter': 0}

    def ersetze(m):
        inhalt = m.group(0)
        if m.group(1) != 'segment':
            return inhalt
        for net, a, e in STUMMEL:
            if f'(start {a})' in inhalt and f'(end {e})' in inhalt and f'(net "{net}")' in inhalt:
                zaehler['weg'] += 1
                return ''
        w = re.search(r'\(width ([\d.]+)\)', inhalt)
        if w and float(w.group(1)) < MIN_BREITE - 1e-6:
            zaehler['breiter'] += 1
            return inhalt.replace(w.group(0), f'(width {MIN_BREITE:g})')
        return inhalt

    text = BLOCK.sub(ersetze, text)
    open(datei, 'w', encoding='utf-8', newline='').write(text)
    print(f'Reststücke gestrichen: {zaehler["weg"]}, auf {MIN_BREITE:g} mm verbreitert: {zaehler["breiter"]}')


def _mm(p):
    return round(pcbnew.ToMM(p.x) - OX, 3), round(pcbnew.ToMM(p.y) - OY, 3)


def vorhanden(board, neu):
    """True, wenn das erste neue Stück schon auf der Platine liegt (Schritt schon ausgeführt)."""
    w = neu[0]
    for t in board.GetTracks():
        if t.GetNetname() != w[1]:
            continue
        if w[0] == 'via' and t.GetClass() == 'PCB_VIA' and _mm(t.GetPosition()) == tuple(w[2]):
            return True
        if w[0] == 'seg' and t.GetClass() == 'PCB_TRACK' and \
                {_mm(t.GetStart()), _mm(t.GetEnd())} == {tuple(w[4][0]), tuple(w[4][1])}:
            return True
    return False


def hinzufuegen(board, neu):
    n = 0
    for w in neu:
        if w[0] == 'seg':
            _, net, breite, lage, pts, fix = w
            for a, b in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I_MM(a[0] + OX, a[1] + OY))
                t.SetEnd(pcbnew.VECTOR2I_MM(b[0] + OX, b[1] + OY))
                t.SetWidth(pcbnew.FromMM(breite))
                t.SetLayer(lage)
                t.SetNet(board.FindNet(net))
                t.SetLocked(fix)
                board.Add(t)
                n += 1
        else:
            _, net, pos, d, bohr, fix = w
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I_MM(pos[0] + OX, pos[1] + OY))
            v.SetWidth(pcbnew.FromMM(d))
            v.SetDrill(pcbnew.FromMM(bohr))
            v.SetNet(board.FindNet(net))
            v.SetLocked(fix)
            board.Add(v)
            n += 1
    return n


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datei = sys.argv[1] if len(sys.argv) > 1 else route.BOARD
    for name, weg, neu, versetzt in SCHRITTE:
        if vorhanden(pcbnew.LoadBoard(datei), neu):
            print(f'{name}: schon erledigt')
            continue
        n_weg = streichen(datei, weg)
        if n_weg != len(weg):
            raise SystemExit(f'{name}: nur {n_weg}/{len(weg)} alte Stücke gefunden – Abbruch')
        board = pcbnew.LoadBoard(datei)
        for ref, (x, y) in versetzt.items():
            board.FindFootprintByReference(ref).SetPosition(pcbnew.VECTOR2I_MM(x + OX, y + OY))
        n_neu = hinzufuegen(board, neu)
        board.Save(datei)
        print(f'{name}: {n_weg} gestrichen, {n_neu} neu, versetzt: {", ".join(versetzt) or "–"}')
    kleinkram(datei)
    board = pcbnew.LoadBoard(datei)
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
