"""Feste Vorrouten der kritischen Pfade (vor Freerouting), gilt für die freigegebene Platzierung Rev A.

Koordinaten in mm ab linker hinterer Platinenecke (wie platine.py). Alle Stücke werden fixiert,
Freerouting lässt sie unverändert und verbindet nur noch den Rest.

Inhalt:
  - Leistungspfad Eingang: J1/J2 → Q1 (Verpolschutz) → D1/F1 → R4 (Shunt) → C11/C12/C13 (VM)
  - Kelvin-Anschluss des Shunts R4 an den INA180 (eigene 0,25-mm-Leitungen ab den Shunt-Pads)
  - Step-down: VIN über den unteren Rand, Eingangsschleife C2/C3–U1–GND kompakt, SW-Knoten kurz,
    Bootstrap, Ausgang L1 → C5/C6, GND-Vias
  - GND-Vias an allen Masseanschlüssen im Leistungsteil
Sperrflächen:
  - unter L1 dauerhaft keine Leiterbahnen/Vias (beide Lagen)
  - vorübergehend (nur während Freerouting): B.Cu ohne Leiterbahnen unter INA180, DRV8874 (Thermovias)
    und Komparatoren → GND-Fläche unten bleibt dort geschlossen (Ausnahme: +3V3-Sprung am INA180)
B-Sprünge: Stücke mit Lage B in SPUREN sind bewusst gesetzt; tools/pruefe_layout.py lässt sie zu.
"""
import pcbnew

OX = OY = 100.0
TEMP_SPERRE = 'Freerouting_temp'

# ------------------------------------------------------------------ Leiterbahnen: (Netz, Breite, Lage, Punkte)
F, B = 'F', 'B'
SPUREN = [
    # Eingang: DC-Buchse J1 und Klemme J2 → Q1 Drain (Pins 5–8)
    ('VIN_RAW', 1.0, F, [(13.0, 13.55), (21.5, 13.55), (30.5, 4.55)]),
    ('VIN_RAW', 1.0, F, [(30.5, 4.5), (33.3, 1.2), (41.3, 1.2), (41.3, 6.91)]),
    # Q1 Source (Pins 1–3) → D1 → F1
    ('VIN_PROT', 1.0, F, [(35.6, 3.09), (35.6, 5.64)]),
    ('VIN_PROT', 1.0, F, [(35.6, 4.4), (33.85, 4.4), (33.85, 15.5)]),
    # F1 → R4 (links an C1/C9 vorbei)
    ('VIN', 1.0, F, [(38.14, 15.5), (40.9, 15.5), (40.9, 10.0), (43.6, 10.0)]),
    # F1 → TVS D2 → Step-down über den unteren Rand
    ('VIN', 0.8, F, [(38.14, 16.6), (34.6, 20.1)]),
    ('VIN', 0.8, F, [(33.85, 20.5), (33.85, 30.9), (29.75, 34.6), (6.4, 34.6), (6.4, 27.0)]),
    ('VIN', 0.6, F, [(6.4, 27.0), (8.86, 27.0)]),
    ('VIN', 0.6, F, [(6.4, 27.95), (8.86, 27.95)]),
    ('VIN', 0.8, F, [(6.4, 30.2), (8.53, 30.2)]),
    ('VIN', 0.6, F, [(6.4, 32.6), (9.22, 32.6)]),
    # Kelvin-Anschluss Shunt R4 → INA180 (IN+ = Pin 3 VIN, IN− = Pin 4 VM)
    ('VIN', 0.25, F, [(44.3, 11.0), (43.0, 12.3), (43.0, 15.45), (44.86, 15.45)]),
    ('VM', 0.25, F, [(49.7, 11.0), (48.3, 12.4), (48.3, 15.45), (47.14, 15.45)]),
    # VM: R4 → C11 (Elko) und → C12/C13 (Endstufe)
    ('VM', 0.8, F, [(49.96, 9.5), (47.3, 6.2), (46.0, 4.9), (44.8, 3.5)]),
    ('VM', 0.8, F, [(50.4, 10.52), (53.03, 10.52), (53.03, 9.3)]),
    ('VM', 0.5, F, [(53.03, 10.52), (57.72, 10.52), (57.72, 9.3)]),
    # DRV8874 obere Pinreihe (Raster 0,65 mm, Pads 0,4 mm → Leitungen an den Pins max. 0,4 mm):
    # VM senkrecht zwischen den C15-Pads zur VM-Schiene, OUT2 unter C15 nach rechts heraus,
    # Ladungspumpe (C14 gedreht) und VCP kreuzungsfrei, GND-Pins direkt aufs Exposed Pad
    ('VM', 0.4, F, [(57.98, 14.0), (57.98, 11.0), (57.72, 10.52)]),
    ('VM', 0.6, F, [(58.68, 11.8), (58.68, 10.52), (57.72, 10.52)]),
    ('OUT2', 0.4, F, [(58.62, 14.0), (58.62, 12.85)]),
    ('OUT2', 0.5, F, [(58.75, 12.85), (60.6, 12.85)]),
    ('DRV_VCP', 0.25, F, [(57.32, 14.0), (57.32, 12.6), (57.12, 12.2)]),
    ('DRV_CPH', 0.25, F, [(56.68, 14.0), (56.68, 13.0), (55.67, 11.8)]),
    ('DRV_CPL', 0.25, F, [(56.03, 14.0), (56.03, 13.18), (55.6, 12.75), (54.13, 12.75), (54.13, 11.8)]),
    ('GND', 0.4, F, [(59.28, 14.0), (59.28, 15.6)]),
    ('GND', 0.4, F, [(55.38, 14.0), (55.38, 15.6)]),
    ('GND', 0.4, F, [(54.72, 14.0), (54.72, 15.6)]),
    # INA180 (U3): Kelvin-Leitungen + R4 umschließen Pin 1/2/5. ISENSE_RAW läuft mit 0,2 mm allein durch den
    # Kanal zwischen den Pinreihen (0,96 mm) zu R5. GND (Pin 2) geht über ein Via links neben dem Pin direkt auf
    # die GND-Fläche unten; dafür liegt die linke Kelvin-Leitung bei x = 43,0 und C9 bei x = 42,15.
    # +3V3 springt 3 mm über B.Cu zu C9 (gedreht, +3V3-Pad oben) – einzige Signalleitung auf B.Cu unter dem INA180
    ('ISENSE_RAW', 0.2, F, [(44.86, 13.55), (46.0, 13.55), (46.0, 16.4), (45.18, 17.22), (45.18, 18.0)]),
    ('GND', 0.3, F, [(44.86, 14.5), (43.7, 14.5)]),
    ('+3V3', 0.25, F, [(47.14, 13.55), (47.14, 12.5), (45.6, 12.5)]),
    ('+3V3', 0.25, B, [(45.6, 12.5), (42.15, 12.4)]),
    ('+3V3', 0.25, F, [(42.15, 12.4), (42.15, 13.72)]),
    ('GND', 0.3, F, [(42.15, 15.28), (42.5, 16.6)]),
    # Step-down: GND-Schleife U1 – C2 – C3, SW-Knoten, Bootstrap, Rückführung/Ausgang
    ('GND', 0.6, F, [(11.14, 27.95), (11.47, 28.45), (11.47, 30.2)]),
    ('GND', 0.8, F, [(11.47, 30.2), (10.78, 32.6)]),
    ('SW5', 0.8, F, [(11.14, 27.0), (15.25, 27.0)]),
    ('SW5', 0.4, F, [(12.3, 27.0), (12.3, 24.6), (11.5, 23.8), (10.78, 23.8)]),
    ('BST5', 0.3, F, [(11.14, 26.05), (10.2, 25.1), (9.22, 24.1), (9.22, 23.8)]),
    ('+5V', 0.5, F, [(8.86, 26.05), (7.6, 24.8), (7.6, 22.7), (21.5, 22.7), (23.03, 24.2), (23.03, 24.5)]),
    ('+5V', 0.8, F, [(19.75, 27.0), (21.6, 27.0), (23.03, 25.6), (23.03, 24.5)]),
    ('+5V', 0.8, F, [(21.6, 27.0), (23.03, 28.4), (23.03, 29.0)]),
]

# ------------------------------------------------------------------ Vias: (Netz, x, y, Ø, Bohrung)
VIAS = [
    # Step-down GND
    ('GND', 12.8, 28.8, 0.6, 0.3), ('GND', 12.8, 30.2, 0.6, 0.3), ('GND', 12.4, 33.4, 0.6, 0.3),
    ('GND', 27.3, 24.5, 0.6, 0.3), ('GND', 27.3, 29.0, 0.6, 0.3),
    # Leistungsteil GND
    ('GND', 52.3, 3.5, 0.8, 0.4), ('GND', 52.3, 5.0, 0.8, 0.4),        # C11
    ('GND', 55.97, 7.2, 0.6, 0.3), ('GND', 60.6, 9.0, 0.6, 0.3),         # C12, C13
    ('GND', 39.9, 20.5, 0.8, 0.4), ('GND', 39.9, 22.0, 0.8, 0.4),       # TVS D2
    # INA180: GND Pin 2 und C9, +3V3-Sprung
    ('GND', 43.7, 14.5, 0.6, 0.3), ('GND', 42.5, 16.6, 0.6, 0.3),
    ('+3V3', 45.6, 12.5, 0.6, 0.3), ('+3V3', 42.15, 12.4, 0.6, 0.3),
]

# ------------------------------------------------------------------ Sperrflächen: (Name, Lagen, x0, y0, x1, y1, dauerhaft)
SPERREN = [
    ('Unter_L1_keine_Leiterbahnen', ('F', 'B'), 16.35, 24.0, 18.65, 30.0, True),   # zwischen den Pads (14,4–16,1 / 18,9–20,6)
    (TEMP_SPERRE + '_INA180', ('B',), 41.6, 11.3, 49.5, 20.0, False),
    (TEMP_SPERRE + '_INA180_oben', ('F',), 43.0, 11.3, 49.0, 16.9, False),   # alles vorgeroutet; kein Laststrom über Kelvin-Pins
    (TEMP_SPERRE + '_DRV8874', ('B',), 52.0, 7.0, 62.0, 19.0, False),
    (TEMP_SPERRE + '_Komparatoren', ('B',), 67.5, 28.5, 82.5, 40.0, False),     # U6/U7 + Klemmdioden D11–D14
    # Randabstand 0,5 mm (+0,1) an Außenkanten und Antennen-Aussparung (Freerouting kennt den Kantenabstand nicht)
    (TEMP_SPERRE + '_Rand_Antenne', ('F', 'B'), 53.9, 44.15, 64.15, 72.0, False),
    (TEMP_SPERRE + '_Rand_hinten', ('F', 'B'), 0.0, 0.0, 100.0, 0.6, False),
    (TEMP_SPERRE + '_Rand_vorn', ('F', 'B'), 0.0, 71.4, 100.0, 72.0, False),
    (TEMP_SPERRE + '_Rand_links', ('F', 'B'), 0.0, 0.0, 0.6, 72.0, False),
    (TEMP_SPERRE + '_Rand_rechts', ('F', 'B'), 99.4, 0.0, 100.0, 72.0, False),
]


def zonen(board):
    """Alle Zonen der Platine (board.Zones() liefert in KiCad 10 beim Iterieren rohe Zeiger)."""
    return [board.GetArea(i) for i in range(board.GetAreaCount())]


def _p(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x + OX), pcbnew.FromMM(y + OY))


def _lage(k):
    return pcbnew.F_Cu if k == 'F' else pcbnew.B_Cu


def spuren(board):
    n = 0
    for net, breite, lage, pts in SPUREN:
        netz = board.FindNet(net)
        if netz is None:
            raise SystemExit(f'Netz {net} fehlt')
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(_p(*a))
            t.SetEnd(_p(*b))
            t.SetWidth(pcbnew.FromMM(breite))
            t.SetLayer(_lage(lage))
            t.SetNet(netz)
            t.SetLocked(True)
            board.Add(t)
            n += 1
    for net, x, y, d, bohr in VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(_p(x, y))
        v.SetWidth(pcbnew.FromMM(d))
        v.SetDrill(pcbnew.FromMM(bohr))
        v.SetNet(board.FindNet(net))
        v.SetLocked(True)
        board.Add(v)
    print(f'Vorrouten: {n} Leiterbahnstücke, {len(VIAS)} Vias (fixiert)')


def sperren(board, nur_dauerhaft=False):
    for name, lagen, x0, y0, x1, y1, dauerhaft in SPERREN:
        if nur_dauerhaft and not dauerhaft:
            continue
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetZoneName(name)
        ls = pcbnew.LSET()
        for k in lagen:
            ls.AddLayer(_lage(k))
        z.SetLayerSet(ls)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(dauerhaft)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowZoneFills(False)
        o = z.Outline()
        o.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(_p(x, y))
        board.Add(z)


def temp_sperren_entfernen(board):
    for z in zonen(board):
        if z.GetIsRuleArea() and z.GetZoneName().startswith(TEMP_SPERRE):
            board.Remove(z)


def alle_sperren_entfernen(board):
    namen = {s[0] for s in SPERREN}
    for z in zonen(board):
        if z.GetIsRuleArea() and z.GetZoneName() in namen:
            board.Remove(z)
