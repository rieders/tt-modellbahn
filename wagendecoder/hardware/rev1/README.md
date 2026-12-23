# Wagendecoder Rev 1 – Schaltplan, Layout, Panel

**Stand:** 2026-12-22, Phase 2 fertig zur Review (noch nicht bestellt).
Konzept und Freigaben: [`../../docs/rev1_konzept.md`](../../docs/rev1_konzept.md) · Maße: [`../wagendecoder_mass.scad`](../wagendecoder_mass.scad) · Schaltplan: [`wagendecoder_schaltplan.pdf`](wagendecoder_schaltplan.pdf)

- 50 × 8 mm, 0,8 mm, 2 Lagen, bestückt nur oben (JLCPCB), Bauteilzone 15–43 mm
- ATtiny1616 (VQFN-20), HT7533-1 + B5819WS gegen Rückspeisung, Gleichrichter 4 × B5819WS
- ACK-Last 2 × 300 Ω 0805 parallel mit **eigenem Schalt-FET Q1 (AO3400A, PA7)**; Ausgänge A1–A4 über 2 × NX3008NBKS
  (Q2: A1/A2, Q3: A3/A4, Low-Side gegen V+) – zusammen 5 Schaltkanäle wie im Konzept, A4 bleibt Reserve
- Lötpads oben: links GlA, VS, GND, V+ (obere Reihe) und A4, A3, A2, A1 (untere Reihe), rechts GlB
- Testpads unten für die Flash-Halterung: Gleis A, UPDI, GND, VCC (3,3 V), Gleis B; Passlöcher Ø 1,2 an beiden Enden

![Oberseite](docs/layout_oben.png)
![Unterseite](docs/layout_unten.png)

## Prüfstand

| Prüfung | Ergebnis |
|---|---|
| ERC (`kicad-cli sch erc`) | 0 Fehler, 0 Warnungen |
| Netzliste ↔ `tools/schaltung.py` (`tools/pruefe.py`) | 93 Pins, 0 Abweichungen |
| DRC Einzelplatine mit Schaltplanabgleich | 0 Verstöße, 0 offene Verbindungen |
| DRC Panel | nur erwartete Meldungen: gleiche Netznamen der 6 Kopien („unconnected“), Bohrungen ohne Bibliothek |
| Layout ↔ `wagendecoder_mass.scad` (`tools/pruefe_mass.py`) | Maße ok, alle Teile in 15–43 mm, höchstes Teil 1,6 mm (SOT-89) |
| Flash-Halterung (`flash-halterung/tools/pruefe.py`) | Deckel ↔ Bauteile ok, Basis ↔ Platine ok |

Entwurfsregeln (JLCPCB 2 Lagen ohne Aufpreis): Leiterbahn/Abstand ≥ 0,127 mm (Signale 0,15/0,15), Via 0,5/0,3 mm,
Kupfer–Rand ≥ 0,25 mm. Gleis, VR, ACK und Ausgänge 0,4 mm, wo es passt; A2/A4 laufen mit 0,15 mm (trägt ≈ 0,5 A, mehr als der NX3008 kann).

## Abweichungen vom freigegebenen Konzept (bitte bestätigen)

| Punkt | Konzept | Rev 1 | Grund |
|---|---|---|---|
| Ausgangs-FETs A1–A4 | 4 × AO3400A (SOT-23, Basic) | **2 × NX3008NBKS** (SOT-363, Doppel-N, C396098, Extended) | Mit allen Teilen in SOT-23/0603 waren die Courtyards ≈ 92 % der Zone 15–43 mm – nicht routbar. NX3008NBKS: 30 V, 0,35 A, U_GS(th) 1,1 V, ≈ 1,5–2 Ω bei 3 V Gate → 100 mA LED-Strom kosten ≈ 0,2 V. Für Glühlampen > 150 mA je Ausgang zu schwach. Kostet eine zweite Extended-Ladegebühr (≈ 3 USD/Auftrag). |
| TVS am Gleiseingang | SMF18A, falls Platz | **entfällt** | kein Platz (Entscheidung 6: dann Punkt für Rev 2) |
| LDO-Kondensatoren | 1 µF/50 V und 10 µF/10 V in 0603 | 1 µF/25 V (C52923) und 10 µF/6,3 V (C15525) in 0402, beide Basic | Platz. 25 V reicht für VR ≤ 20 V. |
| UPDI-Serienwiderstand | 4,7 k | **470 Ω** | Der Teststand speist TX über 4,7 k und liest RX direkt am UPDI-Knoten. Mit 4,7 k im Decoder läge ein Low des ATtiny bei ≈ 1,65 V – das ESP32 erkennt es nicht. Mit 470 Ω ≈ 0,3 V. |
| ACK-Last | 150 Ω 1206 oder 2 × 300 Ω 0805 | 2 × 300 Ω 0805 (C17617, Basic) | wie freigegeben (Variante 2) |

## Stückliste je Decoder (JLCPCB-Bestückung, alle SMD oben)

| Teil | Wert | Gehäuse | LCSC | Klasse | Anzahl |
|---|---|---|---|---|---|
| U2 | ATtiny1616-MNR | VQFN-20 | C507118 | Extended | 1 |
| U1 | HT7533-1 | SOT-89-3 | C14289 | Basic | 1 |
| D1–D5 | B5819WS | SOD-323 | C64886 | Extended (preferred, ohne Gebühr) | 5 |
| Q1 | AO3400A | SOT-23 | C20917 | Basic | 1 |
| Q2, Q3 | NX3008NBKS,115 | SOT-363 | C396098 | Extended | 2 |
| R6, R7 | 300 Ω | 0805 | C17617 | Basic | 2 |
| R1 | 470 Ω | 0402 | C25117 | Basic | 1 |
| R2 | 33 k | 0402 | C25779 | Basic | 1 |
| R3, R5 | 10 k | 0402 | C25744 | Basic | 2 |
| R4, R8–R12 | 100 k | 0402 | C25741 | Basic | 6 |
| C1 | 1 µF/25 V | 0402 | C52923 | Basic | 1 |
| C2 | 10 µF/6,3 V | 0402 | C15525 | Basic | 1 |
| C3 | 100 nF | 0402 | C1525 | Basic | 1 |

25 Teile in 13 Positionen; Extended mit Ladegebühr: ATtiny1616 und NX3008NBKS. Preise und Gesamtkosten: [`docs/sammelbestellung_jlcpcb.md`](../../../docs/sammelbestellung_jlcpcb.md).

## Panel 6 × 1

![Panel](docs/panel_oben.png)

50 × 72 mm: Randleisten oben/unten 5 mm mit 3 Fiducials (1 mm, Maske 2 mm) und 4 Werkzeuglöchern Ø 2,0 mm,
Fräsgassen 2 mm, je Gasse zwei Stege 2 mm bei x = 14,1 und 44,5 mm (außerhalb der Bauteilzone, nicht vor Lötpads)
mit je 3 Mousebite-Bohrungen Ø 0,5 mm (Abstand 0,75 mm) pro Kante. Die kurzen Enden bleiben frei (Passlöcher).
An den Stegen hält das Layout Leiterbahnen 0,4 mm von der Kante fern (Regelbereiche `Steg_Mousebites`).
Stegreste nach dem Heraustrennen leicht abschleifen; die Flash-Halterung hat dort zusätzlich Freistiche.

Bezeichner im Panel: `C1_1` … `C1_6` (BOM und CPL passend).

## Drehungen für JLCPCB (CPL) – in der Bestückungsvorschau kontrollieren

![Bestückungsplan](docs/bestueckungsplan.png)

Bild: `python -I tools\bestueckungsplan.py` (Lage aus der Platine gelesen). `fertigung.py` korrigiert nach den verbreiteten Tabellen: SOT-23, SOT-363 und SOT-89 +180°, VQFN +270°, alle anderen 0°.
U1 (SOT-89) wird zusätzlich um X −0,62 / Y 0,00 mm verschoben, weil der Ursprung des JLCPCB-Footprints C14289 0,624 mm neben der Gehäusemitte liegt.
Die EasyEDA-Footprints ließen sich nicht automatisch abfragen. Bitte in der JLCPCB-Vorschau prüfen:

| Teil | Erwartung auf der Platine (Draufsicht, Bild oben) |
|---|---|
| U2 ATtiny1616 | Pin 1 (Punkt) unten links; Pins 1–5 an der Unterseite des Gehäuses, zur unteren Platinenkante (Footprint 90° gedreht) |
| U1 HT7533-1 | breite Lasche (VIN) rechts, Pins 1–3 links (GND oben, VOUT unten) |
| Q1 AO3400A | Gate und Source links, Drain rechts |
| Q2, Q3 NX3008NBKS | Pin 1 (S1) unten links |
| D1–D5 B5819WS | alle senkrecht, Kathodenring **unten** (zur unteren Platinenkante): D1/D2 an VR, D3/D4 an Gleis A/B, D5 an +3V3 |

## Werkzeuge (aus diesem Ordner)

Python für Schaltplan und Fertigung: System-Python. Für alles mit `pcbnew`: `"C:\Program Files\KiCad\10.0\bin\python.exe" -I`.

| Schritt | Befehl |
|---|---|
| Schaltplan erzeugen | `python tools\gen.py` (Quelle: `tools/schaltung.py`) |
| Netzliste prüfen | `python tools\pruefe.py` |
| Platine anlegen (nur Platzierung) | `…python.exe -I tools\platine.py --neu` |
| Routen (Freerouting, bis DRC sauber) | `…python.exe -I tools\route.py [--versuche 8]` – erzeugt die Platine jedes Mal neu |
| Maße abgleichen, Bauteilquader für die Halterung | `…python.exe -I tools\pruefe_mass.py` |
| Panel | `…python.exe -I tools\panel.py` |
| Fertigungsdaten Einzelplatine / Panel | `python fertigung.py` · `python fertigung.py --panel` |
| Panel-Bestückung prüfen, [Prüfbild](docs/panel_bestueckung_check.png) | `python -I tools\panel_pruefung.py` |
| Bilder | `python -I tools\layout_bilder.py` · `… --pcb panel\wagendecoder_panel.kicad_pcb` |

Ausgabe in `fertigung/`: `wagendecoder_panel_gerber.zip`, `wagendecoder_panel_bom_v2.csv`,
`wagendecoder_panel_cpl_v4.csv` (für die Bestellung, Übersicht: [`fertigung/README.md`](fertigung/README.md)) sowie dieselben Dateien für die Einzelplatine.

## Offen

- Review (Phase 2, STOPP).
- Drehungen in der JLCPCB-Vorschau prüfen (siehe oben).
- **Rev 2: TVS am Gleiseingang** (SMF18A, SOD-123FL) – in Rev 1 kein Platz in der Bauteilzone.
- Rev 2: RailCom (PB2/PB3 sind frei gehalten).
