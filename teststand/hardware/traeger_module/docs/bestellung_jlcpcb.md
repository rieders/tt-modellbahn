# Bestellung Trägerplatine Rev M bei JLCPCB (nur Rohplatine)

Stand 2026-12-21. Preise ohne Gewähr; maßgeblich ist der Rechner auf jlcpcb.com beim Bestellen.
Rev M hat **keine Bestückung** bei JLCPCB. Alle Teile werden selbst gelötet (siehe [`aufbau.md`](aufbau.md)).

## Datei

`fertigung/traeger_module_gerber.zip` (neu erzeugen mit `python fertigung.py` im Projektordner): Gerber F/B.Cu, Lötstopp, Bestückungsdruck, Kontur, Bohrdaten PTH/NPTH.

## Einstellungen

`traeger_module_gerber.zip` unter „Order now“ hochladen. Größe (100,1 × 72,1 mm) und Lagenzahl erkennt JLCPCB selbst.

| Option | Einstellung | Bemerkung |
|---|---|---|
| Base Material | FR-4 | |
| Layers | 2 | |
| Dimension | 100,1 × 72,1 mm | wird erkannt; liegt in der 100 × 100-Preisstufe (0,1 mm Konturstrich) |
| PCB Qty | 5 | Mindestmenge |
| Product Type | Industrial/Consumer electronics | |
| Different Design | 1 | |
| Delivery Format | Single PCB | |
| PCB Thickness | 1,6 mm | Gehäuse und Buchsenleisten sind darauf ausgelegt |
| PCB Color | Grün | billigste und schnellste Farbe |
| Silkscreen | Weiß | |
| Surface Finish | **HASL (with lead free)** | Laut JLCPCB ist seit Juli 2026 OSP Standard; ob bleifrei HASL Aufpreis kostet, zeigt der Rechner |
| Outer Copper Weight | 1 oz | Leistungspfad 1,5 mm breit, reicht für 1,6 A |
| Via Covering | Tented | |
| Min via hole size/diameter | 0,3 / 0,6 mm | kleinste Bohrung (GND-Stitching-Vias), kein Aufpreis |
| Board Outline Tolerance | ±0,2 mm (Regular) | |
| Mark on PCB | „Remove Mark“ | sonst druckt JLCPCB eine Auftragsnummer auf die Platine |
| PCB Assembly | **aus** | |

**Langlöcher:** Das LM2596-Modul sitzt auf 4 durchkontaktierten Langlöchern 1,4 × 2,2 mm (in `traeger_module-PTH.drl` als Fräsweg). Nach dem Hochladen in der Gerber-Vorschau prüfen, dass sie als Langlöcher erscheinen. JLCPCB fertigt durchkontaktierte Langlöcher ab 0,5 mm Breite; bei der letzten Abfrage ohne Aufpreis. Erscheint doch ein Aufpreis für „Plated slots“, ist er zu akzeptieren, sonst passen die Stifte nicht.

## Bohrungen (zur Kontrolle)

| Art | Durchmesser |
|---|---|
| durchkontaktiert | 0,3 · 0,4 · 0,6 (Vias); 0,75 … 1,5 mm (Bauteile); Langloch 1,4 × 2,2 mm (U1) |
| nicht durchkontaktiert | 3,2 mm (4 × M3, wie Rev A) · 2,7 mm (2 × M2,5-Abstandsbolzen INA219) |

## Kosten (Schätzung)

| Posten | ca. |
|---|---|
| 5 Platinen 100 × 72 mm, 2 Lagen | 2 $ |
| Aufpreis HASL bleifrei | 0 … 2 $ |
| Versand (Global Standard Direct … DHL Express) | 8 … 25 $ |
| Einfuhrumsatzsteuer 19 % (wird bei EU-Lieferung beim Bezahlen erhoben) | 2 … 5 $ |
| **Gesamt** | **ca. 12 … 30 €, meist ca. 15 €** |

## Zusammen mit Rev A und LCSC bestellen

- Die DC-Buchse (DC-005C-20A, LCSC C84007) gibt es nicht bei Reichelt. Sie steht auch in der Rev-A-Stückliste (`../traeger_tdisplay/fertigung/traeger_tdisplay_tht_selbst.csv`).
- Wenn Rev A und Rev M gleichzeitig bei JLCPCB bestellt werden, die LCSC-Teile im selben Zeitraum bei LCSC bestellen und beim Bezahlen „Combine shipping with JLCPCB order“ wählen. Dann fällt nur einmal Versand an.
- J6 ist bei Rev M eine Molex Mini-SPOX 22-05-7105 von Reichelt (MOLEX 22057105), sie passt in den JST-XH-Footprint. Rev A bleibt bei der JST-XH.
- Menge je Trägerplatine: 1 × C84007. Lieber 2–3 Stück bestellen, Stückpreis ca. 0,10–0,40 $.
