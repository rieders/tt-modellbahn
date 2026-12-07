"""Liest die Trägerplatine (.kicad_pcb) und schreibt die Maße für das Pult-Gehäuse.

Läuft mit dem Python von KiCad 10 (Modul pcbnew):
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools\\pcb_mass.py

Ausgabe: ../traeger_mass.scad (erzeugt, nicht von Hand ändern).
Koordinaten wie in hardware/traeger_tdisplay/tools/platine.py: mm ab linker hinterer
Platinenecke, x nach rechts, y nach vorn (Bedienseite). Hinterkante y = 0.

Bauteilhöhen: KiCad liest beim Skriptbetrieb keine 3D-Modelle; die Höhen stehen unten
in HOEHEN (Datenblattwerte bzw. Schätzwerte, beim Bestellen prüfen).
"""
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.normpath(os.path.join(HIER, '..', '..', 'hardware', 'traeger_tdisplay', 'traeger_tdisplay.kicad_pcb'))
ZIEL = os.path.normpath(os.path.join(HIER, '..', 'traeger_mass.scad'))

# Bauteilhöhe über der Platinenoberseite in mm, nach Footprint-Namen (erster Treffer gilt)
HOEHEN = [
    ('DC-005C', 11.0),                    # Datenblatt DC-005C: 11,0 mm
    ('TerminalBlock_MaiXu_MX126', 10.0),  # KF301/MX126 5,0 mm: ca. 10 mm
    ('JST_XH_S10B-XH-A', 7.0),            # JST XH liegend: ca. 7 mm (prüfen)
    ('JST_PH_S3B-PH-K', 6.0),             # JST PH liegend
    ('JST_PH_B5B-PH-K', 9.0),             # J7 JST PH stehend 6,0 + gesteckter Stecker/Litzenbogen
    ('JST_SH_SM04B', 3.0),                # Qwiic
    ('PinHeader_1x05', 3.0),              # J6: Taster-Litzen direkt eingelötet (Stiftleiste + Dupont = 16,5 mm passt nicht)
    ('CP_Elec_6.3x5.7', 5.8),
    ('L_Sunlord_SWPA6045S', 4.5),
    ('Relay_DPDT_Hongfa_HFD4', 5.65),
    ('MountingHole', 0.0),
    ('TestPoint', 0.1),
    ('T-Display-S3', 0.0),                # eigenes Modell im Gehäuse (Buchsenleisten, Board, Glas)
    ('D_SMB', 2.5), ('D_SMA', 2.4),
]
SMD_STANDARD = 2.0                        # alle übrigen SMD-Teile (≤ 2 mm)


def hoehe(name):
    for muster, h in HOEHEN:
        if muster in name:
            return h
    return SMD_STANDARD


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    b = pcbnew.LoadBoard(PCB)
    # Rahmen aus den Endpunkten der Kontur (ohne Linienbreite)
    pkt = [q for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts
           for q in (d.GetStart(), d.GetEnd())]
    xs = [pcbnew.ToMM(q.x) for q in pkt]
    ys = [pcbnew.ToMM(q.y) for q in pkt]
    ox, oy = min(xs), min(ys)
    breite, tiefe = max(xs) - ox, max(ys) - oy

    def p(v):
        return round(pcbnew.ToMM(v.x) - ox, 3), round(pcbnew.ToMM(v.y) - oy, 3)

    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    zeilen = []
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
        h = hoehe(name)
        if h > 0:
            bauteile.append((ref, x0, y0, x1, y1, h, name))

    def pad(ref, nr):
        for pd in fps[ref].Pads():
            if pd.GetNumber() == str(nr):
                return p(pd.GetPosition())
        raise SystemExit(f'{ref} Pad {nr} fehlt')

    # T-Display: Lage aus den Pads (P1-1 = Pad 1, P1-12 = Pad 12, P2-1 = Pad 13)
    p1, p12, p13 = pad('U8', 1), pad('U8', 12), pad('U8', 13)
    laengs = (p12[0] - p1[0], p12[1] - p1[1])
    n = math.hypot(*laengs)
    if abs(laengs[1]) > 0.01 or laengs[0] <= 0:
        raise SystemExit('T-Display muss liegend mit USB links platziert sein (Pins 1→12 nach +x)')
    td_usb_x = p1[0] - 24.00
    td_mitte_y = (p1[1] + p13[1]) / 2
    td_p1_y = p1[1]

    def mitte(ref):
        return p(fps[ref].GetPosition())

    def kasten(ref):
        for r, x0, y0, x1, y1, h, _ in bauteile:
            if r == ref:
                return [x0, y0, x1, y1, h]
        raise SystemExit(f'{ref} fehlt')

    poly = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(poly, False)
    o = poly.Outline(0)
    kontur = [p(o.CPoint(k)) for k in range(o.PointCount())]

    zeilen += [
        '// ERZEUGT von tools/pcb_mass.py aus hardware/traeger_tdisplay/traeger_tdisplay.kicad_pcb',
        '// Nicht von Hand ändern – nach Layoutänderungen das Skript erneut laufen lassen.',
        '// Koordinaten: mm ab linker hinterer Platinenecke, x nach rechts, y nach vorn.',
        '',
        f'pcb_b = {breite:.3f};   // Breite (x)',
        f'pcb_t = {tiefe:.3f};    // Tiefe (y)',
        'pcb_d = 1.6;',
        '// Kontur (mit Antennen-Ausschnitt), Polygon',
        'pcb_kontur = [' + ', '.join(f'[{x}, {y}]' for x, y in kontur) + '];',
        '',
        '// Befestigungslöcher M3: [Name, x, y]',
        'pcb_loecher = [' + ', '.join(f'["{r}", {x}, {y}]' for r, x, y in loecher) + '];',
        '',
        '// T-Display S3: USB-Platinenkante (x), Mitte quer (y), Reihe P1 (y)',
        f'td_usb_x = {td_usb_x:.3f};',
        f'td_mitte_y = {td_mitte_y:.3f};',
        f'td_p1_y = {td_p1_y:.3f};',
        '',
        '// Bauteile: [Ref, x0, y0, x1, y1, Höhe] (Courtyard-Hüllquader)',
        'pcb_bauteile = [',
        *[f'    ["{r}", {x0}, {y0}, {x1}, {y1}, {h}],   // {nm}' for r, x0, y0, x1, y1, h, nm in bauteile],
        '];',
        '',
        '// Benannte Positionen fürs Gehäuse',
        f'pos_dc = {list(mitte("J1"))};          // DC-Buchse (Vorderkante Öffnung)',
        f'kasten_dc = {kasten("J1")};',
        f'klemmen = [["IN", {list(pad("J2", 1))}, {list(pad("J2", 2))}], '
        f'["ROLLEN", {list(pad("J3", 1))}, {list(pad("J3", 2))}], '
        f'["PROG", {list(pad("J4", 1))}, {list(pad("J4", 2))}]];   // Schraubklemmen: Name, Pad 1, Pad 2',
        f'kasten_klemmen = [{kasten("J2")}, {kasten("J3")}, {kasten("J4")}];',
        f'kasten_flash = {kasten("J9")};      // JST-XH 10 liegend, Öffnung rechts',
        f'kasten_updi = {kasten("J8")};       // JST-PH 3 liegend, Öffnung rechts',
        f'kasten_qwiic = {kasten("J5")};      // JST-SH 4, Öffnung vorn',
        f'kasten_encoder_stecker = {kasten("J7")};',
        f'pos_drv = {list(mitte("U4"))};         // DRV8874 (Lüftung)',
        f'leds = [["5V", {list(mitte("D4"))}], ["GLEIS", {list(mitte("D15"))}], ["FEHLER", {list(mitte("D16"))}]];',
    ]
    with open(ZIEL, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(zeilen) + '\n')
    print(f'{len(bauteile)} Bauteile, {len(loecher)} Löcher → {ZIEL}')


if __name__ == '__main__':
    main()
