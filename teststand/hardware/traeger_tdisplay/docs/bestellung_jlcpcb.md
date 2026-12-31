# Bestellung Trägerplatine Rev A bei JLCPCB

Stand 2026-12-07. Preise in USD und ohne Gewähr; maßgeblich ist der Rechner auf jlcpcb.com beim Bestellen.

> **Achtung, Gerber veraltet (2026-12-31):** Pad 3 der DC-Buchse J1 (DC-005C, unbeschaltet) lag gespiegelt auf der falschen Seite.
> Footprint und Platine sind korrigiert, die Dateien in `fertigung/` und die Layoutbilder in diesem Ordner noch **nicht**.
> Vor einer Bestellung `python -I fertigung.py` und `python -I tools/layout_bilder.py` ausführen.

## Dateien

Alle Dateien liegen in `fertigung/` (neu erzeugen mit `python -I fertigung.py`).

| Datei | Wofür |
|---|---|
| `traeger_tdisplay_gerber.zip` | Leiterplatte (Gerber + Bohrdaten) |
| `traeger_tdisplay_bom_jlcpcb.csv` | Stückliste für die Bestückung, nur SMD (96 Teile, 51 Positionen) |
| `traeger_tdisplay_cpl_jlcpcb.csv` | Bestückungsdaten mit Drehungen (schon für JLCPCB korrigiert) |
| `traeger_tdisplay_tht_selbst.csv` | THT-Teile zum Selbstlöten (Stecker, Klemmen, Buchsenleisten T-Display), nicht bei JLCPCB bestückt |

## 1. Leiterplatte

`traeger_tdisplay_gerber.zip` unter „Order now“ hochladen. JLCPCB liest Größe (100,1 × 72,1 mm) und Lagenzahl selbst aus.

| Option | Einstellung | Bemerkung |
|---|---|---|
| Base Material | FR-4 | |
| Layers | 2 | |
| Dimension | 100,1 × 72,1 mm | wird erkannt |
| PCB Qty | 5 | Mindestmenge |
| PCB Thickness | 1,6 mm | Gehäuse ist auf 1,6 mm ausgelegt |
| PCB Color | Grün | billigste und schnellste Farbe; andere Farben gehen, kosten aber ggf. mehr und dauern länger |
| Silkscreen | Weiß | |
| Surface Finish | HASL (with lead free) | Laut JLCPCB ist seit Juli 2026 OSP die kostenlose Standardoberfläche. Ob HASL bleifrei einen Aufpreis kostet, zeigt der Rechner. |
| Outer Copper Weight | 1 oz | reicht für die Leiterbahnbreiten im Leistungspfad (1,0/0,8 mm) |
| Via Covering | Tented | Vias abgedeckt, Standard |
| Min via hole size | 0,3 mm | kleinste Bohrung der Platine, kein Aufpreis |
| Mark on PCB | „Remove Mark“ oder Platz angeben | sonst druckt JLCPCB eine Auftragsnummer irgendwo auf die Platine |
| Remove Order Number | wie oben | |

## 2. Bestückung (PCB Assembly)

Unter der Leiterplatte „PCB Assembly“ einschalten.

| Option | Einstellung | Bemerkung |
|---|---|---|
| PCBA Type | Economic | |
| Assembly Side | Top Side | alle SMD-Teile liegen oben |
| PCBA Qty | 2 | 2 von 5 Platinen bestückt, die anderen 3 bleiben leer |
| Tooling holes | Added by JLCPCB | |
| Confirm Parts Placement | Yes | JLCPCB schickt vor der Fertigung ein Foto der Drehungen zur Freigabe (kostenlos) |

Danach `traeger_tdisplay_bom_jlcpcb.csv` und `traeger_tdisplay_cpl_jlcpcb.csv` hochladen. JLCPCB ordnet die Teile über die Spalte „LCSC Part #“ zu. In der Teileliste prüfen:

- Alle 51 Positionen sind zugeordnet und auf Lager. Fehlt ein Teil, nicht durch ein vorgeschlagenes Ersatzteil ersetzen, ohne Wert und Bauform zu prüfen.
- Q3, R36 und R37 sind unbestückt (DNP) und stehen absichtlich nicht in der BOM.
- Die THT-Teile (J1–J4, J7–J9, Buchsenleisten U8) stehen nicht in der BOM; sie werden selbst gelötet.

### Teileklassen und Rüstgebühr

Basic-Teile und „Preferred Extended“ sind bei Economic frei. Jede Extended-Teileart kostet eine Rüstgebühr von 3,07 $, unabhängig von der Stückzahl.

| Klasse | Anzahl Positionen | Teile |
|---|---|---|
| Basic | 30 | alle Widerstände 0603 (außer 180k), 10R 1206, 100n/22n/10n 0603, 10µ 1206 und 0805, B5819W, SS34, 1N4148W, LEDs grün/gelb/rot, AO3400A, AO3401A |
| Preferred Extended | 1 | 180k 0603 (C22827, R19/R23) |
| **Extended** | **20** | siehe unten → **20 × 3,07 $ ≈ 61 $** |

| LCSC | Teil | Bezeichner | ca. Preis/Stk |
|---|---|---|---|
| C52306 | 22µF 25V 1210 | C5, C6 | 0,29 $ |
| C165542 | Elko 47µF 35V 6,3 × 5,7 | C11 | 0,10 $ |
| C43491 | BZT52C12 | D1 | 0,02 $ |
| C123819 | SMBJ24A | D2 | 0,06 $ |
| C78416 | SMBJ24CA | D9 | 0,06 $ |
| C47546 | BAT54S | D11–D14 | 0,05 $ |
| C130910 | BAT54A | D17 | 0,03 $ |
| C434887 | PTC 1812 2 A | F1 | 0,20 $ |
| C160404 | JST SH 4-polig (Qwiic) | J5 | 0,23 $ |
| C64399 | Relais HFD4/5-SR | K1 | 1,99 $ |
| C78804 | Sunlord SWPA6045S 4,7µH | L1 | 0,09 $ |
| C2841482 | AO4407A | Q1 | 0,13 $ |
| C25466 | 0R1 1 W 2512 | R4 | 0,08 $ |
| C2071056 | AP63205WU | U1 | 0,44 $ |
| C51118 | AP2112K-3.3 | U2 | 0,16 $ |
| C122228 | INA180A1 | U3 | 0,22 $ |
| C1855818 | DRV8874PWPR | U4 | 1,12 $ |
| C478095 | MCP4017T-503E | U5 | 0,87 $ |
| C34731 | LMV331 | U6, U7 | 0,16 $ |
| C465732 | TCA9555PWR | U9 | 0,87 $ |

Die Einstufung stammt aus einem öffentlichen Index der JLCPCB-Daten (jlcsearch.tscircuit.com), Stichproben stimmen mit jlcpcb.com überein. Sie kann sich ändern: Verbindlich ist, was JLCPCB nach dem BOM-Upload anzeigt.

### Bauteilrotation kontrollieren

`fertigung.py` korrigiert die Drehungen der Bauformen, bei denen sich die KiCad-Nullage von der JLCPCB-Nullage unterscheidet (Tabelle `DREH_KORREKTUR`):

- **+180°:** SOT-23 (D11–D14, D17, Q2, Q4), SOT-23-5 (U2, U3, U6, U7), TSOT-23-6 (U1), SOT-363 (U5), Elko (C11)
- **+270°:** SOIC-8 (Q1), HTSSOP-16 (U4), TSSOP-24 (U9)

In der Bestückungsvorschau (Schritt „Component Placements“) trotzdem jedes polare Teil ansehen. Der Punkt bzw. die Markierung am Bauteil muss auf der Pin-1-/Kathodenmarke des Bestückungsdrucks liegen:

| Teil | Woran erkennen |
|---|---|
| U1–U7, U9, Q1, Q2, Q4 | Pin-1-Punkt des Bauteils am Dreieck/Punkt im Druck |
| U4 (DRV8874) | zusätzlich: Exposed Pad mittig über den Thermovias |
| D1–D3, D5–D10 | Kathodenring am Strich im Druck |
| D4, D15, D16 (LEDs) | Kathode zur markierten Seite |
| D11–D14, D17 | SOT-23: einzelner Pin oben, zwei Pins unten wie im Druck |
| C11 (Elko) | Minus-Markierung (dunkler Streifen) **gegenüber** dem „+“ im Druck |
| K1 (Relais) | Pin-1-Markierung des Relais an Pin 1 (+5 V); Footprint ist selbst erstellt, in der Vorschau besonders genau prüfen |
| J5 (Qwiic) | Steckeröffnung zeigt zum Platinenrand |

Stimmt eine Drehung nicht: in der Vorschau korrigieren und den Wert in `DREH_KORREKTUR` (fertigung.py) nachtragen, damit die nächste Bestellung passt.

## 3. Kostenschätzung: 5 Platinen, davon 2 bestückt

| Posten | Rechnung | ca. |
|---|---|---|
| Leiterplatten | 5 Stück, 2 Lagen, ≤ 100 × 100 mm, grün | 2 $ (+ ggf. Aufpreis HASL bleifrei) |
| Grundgebühr Bestückung | einmalig | 8,18 $ |
| Schablone | einmalig | 1,53 $ |
| Rüstgebühr Extended | 20 × 3,07 $ | 61,40 $ |
| Lötstellen | 2 × 272 × 0,0016 $ | 0,87 $ |
| Bauteile | 2 × ca. 8,90 $ | 17,80 $ |
| Reserve | Verschnitt, Mindestmengen, Kursschwankung | ca. 5 $ |
| **Zwischensumme** | | **≈ 97 $** |
| Versand | je nach Versandart (Global Standard bis DHL Express) | ca. 10–30 $ |
| Einfuhrumsatzsteuer 19 % | JLCPCB erhebt sie bei Lieferung in die EU schon beim Bezahlen | ca. 20–24 $ |
| **Gesamt** | | **≈ 125–150 $ (ca. 115–140 €)** |

Größter Posten ist die Rüstgebühr der Extended-Teile (gut 60 % der Bestückungskosten). Bei einer zweiten Bestellung mit mehr bestückten Platinen ändert sich dieser Posten nicht, er verteilt sich nur auf mehr Platinen.

Nicht enthalten sind die THT-Teile zum Selbstlöten (Stecker, Klemmen, Buchsenleisten; LCSC-Nummern in `traeger_tdisplay_tht_selbst.csv`) und das LilyGO T-Display S3.

## 4. Vor dem Bezahlen

- [ ] Gerber-Vorschau: Umriss mit Aussparung für die Antenne, 4 Montagelöcher, Bestückungsdruck lesbar
- [ ] Leiterplatte: 2 Lagen, 1,6 mm, HASL bleifrei, Farbe, Auftragsnummer entfernt
- [ ] Bestückung: Economic, Top Side, 2 Stück, „Confirm Parts Placement“ an
- [ ] BOM: 51 Positionen zugeordnet, alle auf Lager, Extended-Zahl wie oben (20)
- [ ] Bestückungsvorschau: alle polaren Teile laut Tabelle oben geprüft
- [ ] Hinweise aus der Bauteilprüfung gelesen (siehe unten)

## Hinweise aus der Bauteilprüfung

Bei der Abfrage der LCSC-Nummern passten Wert und Bauform aller 51 Positionen. Drei Punkte sind trotzdem einen Blick wert:

- **F1 (PTC SMD1812P200TF/24):** höchstens 24 V Betriebsspannung. Die Platine läuft mit 15–18 V, das passt. Mit 24-V-Netzteilen wäre keine Reserve.
- **C5/C6 (22µF 25V) und C7/C8 (10µF 25V):** sitzen an 5 V bzw. 3,3 V, die Spannungsfestigkeit reicht. Nicht an VIN/VM verwenden.
- **K1 (HFD4/5-SR):** Laut LCSC hat das Relais eine gepolte Einzelspule. Die Schaltung legt +5 V an Pin 1 und den Treiber an Pin 8 (wie im Datenblatt). Vor der Bestellung im Datenblatt prüfen, dass die Ausführung „SR“ monostabil ist und nicht bistabil (Latching).
