"""Liest die Trägerplatine Rev M (Modulvariante) und schreibt die Maße für pult_module.scad.

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -I tools\\pcb_mass_module.py

Ausgabe: ../traeger_module_mass.scad (erzeugt, nicht von Hand ändern).
Koordinaten wie bei pcb_mass.py (Rev A): mm ab linker hinterer Platinenecke, x nach rechts,
y nach vorn (Bedienseite). Hinterkante y = 0.

Bauteilhöhen: KiCad liest beim Skriptbetrieb keine 3D-Modelle; die Höhen stehen unten in
HOEHEN (über der Platinenoberseite, mit gesteckten Modulen und Steckern). Schätz- bzw.
Datenblattwerte, beim Aufbau nachmessen.
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HIER, '..', '..', 'hardware', 'traeger_module', 'traeger_module.kicad_pcb'))
ZIEL = os.path.normpath(os.path.join(HIER, '..', 'traeger_module_mass.scad'))

# Höhe über der Platinenoberseite in mm, zuerst nach Referenz, dann nach Footprint-Namen
HOEHEN_REF = {
    'C6': 3.5,    # Kerko unter dem T-Display, umgelegt (aufbau.md)
    'D2': 0.0,    # LEDs: Kuppe steckt bündig im Deckel (eigenes Modell im Gehäuse)
    'D4': 0.0,
    'J3': 8.5,    # I2C-Reserve: Stiftleiste stehend 2,5 + 6, im Pult ohne Stecker (Entscheidung 2026-12-22)
    'J4': 22.5,   # KY-040: Stiftleiste stehend 2,5 + Dupont-Buchse 14 + Litzenbogen 6
}
HOEHEN = [
    ('Pololu_DRV8876', 14.0),           # Buchsenleiste 8,5 + Stiftleiste 2,5 + Platine 1,6 + Bauteile 1,4
    ('Adafruit_INA219', 14.0),          # wie Pololu; Schraubklemme des Moduls nicht bestückt
    ('LM2596_Modul', 16.5),             # Einzelstifte 2,5 + Modul 14 (Elkos)
    ('TO-220-3_Vertical', 19.0),        # IRF4905 stehend: Gehäuse + Lasche 15,6 + Beinchen 3,4
    ('CP_Radial_D10.0mm', 17.5),        # 470 µF 10 × 16 + 1,5 Abstand
    ('CP_Radial_D6.3mm', 12.5),         # 100 µF 6,3 × 11 + 1,5
    ('C_Disc', 6.5),                    # Kerko RM 5 stehend
    ('PTC_Radial', 13.0),               # PFRA 160, Körper ca. 11 + Beinchen
    ('DC-005C', 11.0),
    ('TerminalBlock_Phoenix_MKDS', 10.0),
    ('JST_XH_S10B-XH-A', 7.0),
    ('JST_PH_S3B-PH-K', 6.0),
    ('R_Axial', 3.0),
    ('D_DO-41', 3.2),
    ('D_DO-35', 2.5),
    ('TestPoint_THTPad', 7.0),          # Lötöse RLP 100 (prüfen)
    ('SolderJumper', 0.1),
    ('MountingHole', 0.0),
    ('T-Display-S3', 0.0),              # eigenes Modell im Gehäuse (Buchsenleisten, Board, Glas)
]


def hoehe(ref, name):
    if ref in HOEHEN_REF:
        return HOEHEN_REF[ref]
    for muster, h in HOEHEN:
        if muster in name:
            return h
    raise SystemExit(f'{ref}: keine Höhe für Footprint {name} (HOEHEN ergänzen)')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    b = pcbnew.LoadBoard(PCB)
    pkt = [q for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts for q in (d.GetStart(), d.GetEnd())]
    xs = [pcbnew.ToMM(q.x) for q in pkt]
    ys = [pcbnew.ToMM(q.y) for q in pkt]
    ox, oy = min(xs), min(ys)
    breite, tiefe = max(xs) - ox, max(ys) - oy

    def p(v):
        return round(pcbnew.ToMM(v.x) - ox, 3), round(pcbnew.ToMM(v.y) - oy, 3)

    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    bauteile, loecher = [], []
    for ref in sorted(fps):
        fp = fps[ref]
        name = fp.GetFPID().GetLibItemName().wx_str()
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
        x0, y0 = p(bb.GetOrigin())
        x1, y1 = p(bb.GetEnd())
        cx, cyy = p(fp.GetPosition())
        if name.startswith('MountingHole'):
            loecher.append((ref, cx, cyy))
            continue
        h = hoehe(ref, name)
        if h > 0:
            bauteile.append((ref, x0, y0, x1, y1, h, name))

    def pad(ref, nr):
        for pd in fps[ref].Pads():
            if pd.GetNumber() == str(nr):
                return p(pd.GetPosition())
        raise SystemExit(f'{ref} Pad {nr} fehlt')

    def mitte_pads(ref):
        ps = [p(pd.GetPosition()) for pd in fps[ref].Pads()]
        return [round(sum(q[0] for q in ps) / len(ps), 3), round(sum(q[1] for q in ps) / len(ps), 3)]

    def kasten(ref):
        for r, x0, y0, x1, y1, h, _ in bauteile:
            if r == ref:
                return [x0, y0, x1, y1, h]
        raise SystemExit(f'{ref} fehlt')

    # T-Display: Lage aus den Pads (P1-1 = Pad 1, P1-12 = Pad 12, P2-1 = Pad 13)
    p1, p12, p13 = pad('U2', 1), pad('U2', 12), pad('U2', 13)
    laengs = (p12[0] - p1[0], p12[1] - p1[1])
    if abs(laengs[1]) > 0.01 or laengs[0] <= 0 or abs(math.hypot(*laengs) - 27.94) > 0.01:
        raise SystemExit('T-Display muss liegend mit USB links platziert sein (Pins 1→12 nach +x)')

    poly = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(poly, False)
    o = poly.Outline(0)
    kontur = [p(o.CPoint(k)) for k in range(o.PointCount())]

    zeilen = [
        '// ERZEUGT von tools/pcb_mass_module.py aus hardware/traeger_module/traeger_module.kicad_pcb',
        '// Nicht von Hand ändern – nach Layoutänderungen das Skript erneut laufen lassen.',
        '// Koordinaten: mm ab linker hinterer Platinenecke, x nach rechts, y nach vorn.',
        '',
        f'pcb_b = {breite:.3f};   // Breite (x)',
        f'pcb_t = {tiefe:.3f};    // Tiefe (y)',
        'pcb_d = 1.6;',
        'pcb_kontur = [' + ', '.join(f'[{x}, {y}]' for x, y in kontur) + '];',
        '',
        '// Befestigungslöcher M3: [Name, x, y]',
        'pcb_loecher = [' + ', '.join(f'["{r}", {x}, {y}]' for r, x, y in loecher) + '];',
        '',
        '// T-Display S3: USB-Platinenkante (x), Mitte quer (y), Reihe P1 (y)',
        f'td_usb_x = {p1[0] - 24.00:.3f};',
        f'td_mitte_y = {(p1[1] + p13[1]) / 2:.3f};',
        f'td_p1_y = {p1[1]:.3f};',
        '',
        '// Bauteile: [Ref, x0, y0, x1, y1, Höhe] (Courtyard-Hüllquader, Höhe mit gesteckten Modulen/Steckern)',
        'pcb_bauteile = [',
        *[f'    ["{r}", {x0}, {y0}, {x1}, {y1}, {h}],   // {nm}' for r, x0, y0, x1, y1, h, nm in bauteile],
        '];',
        '',
        '// Benannte Positionen fürs Gehäuse',
        f'pos_dc = {list(p(fps["J1"].GetPosition()))};          // DC-Buchse',
        f'kasten_dc = {kasten("J1")};',
        f'klemmen = [["GLEIS", {list(pad("J2", 1))}, {list(pad("J2", 2))}]];   // Schraubklemme: Name, Pad 1, Pad 2',
        f'kasten_klemmen = [{kasten("J2")}];',
        f'kasten_flash = {kasten("J6")};      // JST-XH 10 liegend, Öffnung rechts',
        f'kasten_updi = {kasten("J5")};       // JST-PH 3 liegend, Öffnung rechts',
        f'kasten_drv = {kasten("A2")};        // Pololu DRV8876 (Lüftung)',
        f'pos_loetoesen_bananen = [{list(pad("TP1", 1))}, {list(pad("TP2", 1))}];   // A rot, B schwarz',
        f'leds = [["POWER", {mitte_pads("D2")}], ["GLEIS", {mitte_pads("D4")}]];   // 3-mm-LEDs, Mitte zwischen den Pads',
    ]
    with open(ZIEL, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(zeilen) + '\n')
    print(f'{len(bauteile)} Bauteile, {len(loecher)} Löcher → {ZIEL}')


if __name__ == '__main__':
    main()
