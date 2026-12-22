"""Funktionsbeschriftung im Bestückungsdruck (F.Silkscreen), Layout Rev M, KiCad-Python.

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\funktionsdruck.py [platine.kicad_pcb]

Setzt Klartext an Testpunkte, Steckverbinder und Eingang (Tabelle TEXTE, Koordinaten wie platine.py:
mm ab linker hinterer Ecke). Vorher gesetzte Texte dieses Skripts werden ersetzt (Kennung: Textlage
F.Silkscreen und Eintrag in TEXTE). Danach tools/beschriftung.py laufen lassen: die Referenzen weichen
diesen Texten aus. Die Referenzen der Testpunkte (TP*) blendet beschriftung.py aus, die Funktion steht hier.
"""
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import route  # noqa: E402

OX = OY = 100.0
H = 0.8

# (Text, x, y, Drehung, Ausrichtung); Schrift 0,8 mm / Strich 0,15 mm (JLCPCB-Minimum) – Ausrichtung: 'm' Mitte, 'r' rechtsbündig, 'l' linksbündig
TEXTE = [
    # Eingang
    ('12–15 V', 13.0, 16.4, 0, 'm'),
    # Testpunkte: obere Reihe y 36,5, untere Reihe y 41,0, Bananen-Lötösen y 28,5
    *[(t, 65.5 + 4.5 * i, 34.1, 0, 'm') for i, t in enumerate(['V_IN', '5V', '3V3', 'GND', 'GND'])],
    *[(t, 65.5 + 4.5 * i, 43.4, 0, 'm') for i, t in enumerate(['CS', 'VM', 'IO3', 'IO10'])],
    ('A rot', 79.6, 31.0, 0, 'm'), ('B schw.', 85.2, 31.0, 0, 'm'),
    # Pololu (rechte Reihe x 77, linke Reihe x 64,3, y 3 … 18,24; Text zwischen den Reihen, unter dem Modul)
    *[(t, 75.4, 3.0 + 2.54 * i, 0, 'r') for i, t in enumerate(['VIN', 'GND', 'OUT1', 'OUT2', 'IMODE', 'FLT', 'CS'])],
    *[(t, 65.9, 3.0 + 2.54 * i, 0, 'l') for i, t in enumerate(['VM', 'GND', 'EN', 'PH', 'PMODE', 'SLP', 'VREF'])],
    # I2C 1×4 (x 72 … 79,62, y 63,5) und KY-040 1×5 (x 72 … 82,16, y 69): senkrecht zwischen den Leisten
    *[(t, 72.0 + 2.54 * i, 60.9, 90, 'm') for i, t in enumerate(['3V3', 'GND', 'SDA', 'SCL'])],
    *[(t, 72.0 + 2.54 * i, 66.25, 90, 'm') for i, t in enumerate(['CLK', 'DT', 'SW', '+', 'GND'])],
    # UPDI PH-3 (x 93,5, y 61/59/57) und Flash-Halterung XH-10 (x 92,5, y 50 … 27,5)
    *[(t, 91.8, 61.0 - 2.0 * i, 0, 'r') for i, t in enumerate(['UPDI', 'GND', 'VCC'])],
    *[(t, 89.9, 50.0 - 2.5 * i, 0, 'r') for i, t in enumerate(['A', 'B', 'UPDI', 'GND', 'VCC', 'L1', 'L2', 'L3', 'L4', 'GND'])],
    # T-Display zwischen den Buchsenleisten (y 47,07 / 69,93)
    ('T-Display S3 – USB-C links, Display oben', 30.0, 57.2, 0, 'm'),
    # Gleisanzeige (Duo-LED D4 bei x 68 … 70,5, y 27)
    ('Gleis', 69.3, 23.4, 0, 'm'),
    # Lötbrücke UPDI-VCC
    ('VCC 3V3', 81.0, 56.2, 0, 'm'),
]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datei = sys.argv[1] if len(sys.argv) > 1 else route.BOARD
    board = pcbnew.LoadBoard(datei)
    alt = {t for t, *_ in TEXTE}
    weg = [d for d in board.GetDrawings()
           if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.F_SilkS and d.GetText() in alt]
    for d in weg:
        board.Remove(d)
    for t, x, y, dreh, a in TEXTE:
        h = H
        s = pcbnew.PCB_TEXT(board)
        s.SetText(t)
        s.SetLayer(pcbnew.F_SilkS)
        s.SetTextSize(pcbnew.VECTOR2I_MM(h, h))
        s.SetTextThickness(pcbnew.FromMM(0.15))
        s.SetTextAngleDegrees(dreh)
        s.SetHorizJustify({'m': pcbnew.GR_TEXT_H_ALIGN_CENTER, 'l': pcbnew.GR_TEXT_H_ALIGN_LEFT,
                           'r': pcbnew.GR_TEXT_H_ALIGN_RIGHT}[a])
        s.SetPosition(pcbnew.VECTOR2I_MM(OX + x, OY + y))
        board.Add(s)
    board.Save(datei)
    print(f'{len(TEXTE)} Texte gesetzt ({len(weg)} alte ersetzt): {datei}')


if __name__ == '__main__':
    main()
