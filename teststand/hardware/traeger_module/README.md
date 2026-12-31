# Trägerplatine Rev M (Modulvariante)

Trägerplatine für das LilyGO T-Display S3 im Lok-Teststand / Programmierpult. Fertige Module werden gesteckt:

- Pololu DRV8876 #4037 (Endstufe)
- Adafruit INA219 #904 (Strommessung)
- LM2596-Modul (5 V)

Die Schaltung ist die des erprobten Steckbrett-Aufbaus (Firmware-Env `steckbrett_module`), jetzt auf einer 2-Lagen-Platine.
Nur THT und Buchsenleisten, alles selbst gelötet. JLCPCB liefert nur die Rohplatine.

Rev A ([`../traeger_tdisplay/`](../traeger_tdisplay/README.md), SMD-Bestückung bei JLCPCB) bleibt unverändert.
Rev M hat dieselbe Größe und dieselben Befestigungslöcher, das Pult-Gehäuse lässt sich also weiterverwenden.

| | |
|---|---|
| Platine | 100 × 72 mm, 2 Lagen, FR-4 1,6 mm, 1 oz, HASL bleifrei |
| Befestigung | 4 × M3 wie Rev A: (4\|4), (96\|4), (4\|41,5), (96\|68) |
| Eingang | 12–15 V DC, Buchse 5,5/2,1, PTC 1,6 A, Verpolschutz P-FET IRF4905 |
| Gleis | Klemme RM 5,08 + Lötösen für 4-mm-Bananenbuchsen + Flash-Halterung (Molex Mini-SPOX 10-pol) |
| Bedienung | KY-040 (Stiftleiste 1×5), I2C-Stiftleiste 1×4, UPDI (JST-PH 3) |
| Anzeige | Power-LED, Duo-LED Gleisspannung (aus / gelb = DCC / rot-grün = Analog) |
| Kosten | ca. 15 € Rohplatinen (5 Stück) + ca. 15 € Teile, ohne Module |

**Dokumente**

- [`docs/rev_m_konzept.md`](docs/rev_m_konzept.md): Konzept, Begründungen, Modulmaße mit Quellen (Phase 1, freigegeben 2026-12-21)
- [`docs/bestellung_jlcpcb.md`](docs/bestellung_jlcpcb.md): Bestellung der Rohplatine
- [`docs/aufbau.md`](docs/aufbau.md): Stückliste mit Bezugsquellen, Lötreihenfolge, Inbetriebnahme, Bauhöhen
- [`traeger_module_schaltplan.pdf`](traeger_module_schaltplan.pdf): Schaltplan

| Oberseite | Unterseite (gespiegelt) |
|---|---|
| ![Oberseite](docs/layout_rev_m_oben.png) | ![Unterseite](docs/layout_rev_m_unten.png) |

Bestückungsansicht: [`docs/bestueckung_rev_m_oben.png`](docs/bestueckung_rev_m_oben.png), [`docs/bestueckung_rev_m_unten.png`](docs/bestueckung_rev_m_unten.png).

## Pinbelegung T-Display

Die Pinbelegung ist dieselbe wie bei `steckbrett_module`.

| GPIO | Signal | Ziel |
|---|---|---|
| 1 | CS | Pololu CS (2,5 V/A), Testpunkt |
| 2 | ENC_SW | KY-040 SW, 10 k Pull-up |
| 11 | nFAULT | Pololu FLT, 10 k Pull-up |
| 12 | DCC_EN | Pololu EN, 10 k Pull-down |
| 13 | DCC_PH | Pololu PH |
| 16 / 21 | ENC_A / ENC_B | KY-040 CLK / DT |
| 17 / 18 | UPDI TX (4,7 k) / RX | UPDI, Flash-Halterung |
| 43 / 44 | SCL / SDA | INA219 (0x40), I2C-Stiftleiste |
| 3 / 10 | Gleistaster GRÜN (EIN) / ROT (AUS) | Lötösen TP10 / TP11, Taster im Gehäuse nach GND ([Verdrahtung](docs/aufbau.md#gleistaster-grün--gleis-ein-rot--gleis-aus)) |

Am Pololu sind fest verdrahtet:

- PMODE an GND (PH/EN-Modus)
- SLEEP an 3,3 V
- IMODE und VREF offen

UPDI-VCC liegt über die Lötbrücke JP1 an 3,3 V. JP1 ist ab Werk geschlossen, Wagendecoder in der Flash-Halterung werden also über VCC versorgt.

## Erzeugung

Werkzeug: KiCad 10 (10.0.8). Die Abläufe sind dieselben wie bei Rev A. Einzige Quelle für Bauteile und Netze ist [`tools/schaltung.py`](tools/schaltung.py).

```
cd tools
python gen.py            # Schaltplan, Symbole, Footprints, Projektdatei
python pruefe.py         # Netzliste aus KiCad gegen schaltung.py
```

Aus dem Projektordner mit dem Python von KiCad (`"C:\Program Files\KiCad\10.0\bin\python.exe" -I …`):

```
tools\platine.py --neu      # Platine aus dem Schaltplan, Platzierung Tabelle PLATZ
tools\route.py              # Freerouting (2 Stufen), GND-Flächen beidseitig; --neu erzeugt vorher die Platine neu
tools\gnd_naehen.py         # Stitching-Vias, Inseln anbinden
tools\nacharbeit.py         # GND-Pads mit unvollständiger Wärmefalle (DRC starved_thermal) vollflächig anbinden
tools\funktionsdruck.py     # Klartext im Bestückungsdruck (Testpunkte, Steckerbelegung)
tools\beschriftung.py       # Referenzen frei setzen
tools\pruefe_layout.py      # fünf Layoutvorgaben
```

Danach `python fertigung.py` (Gerber, Bohrdaten, Stückliste, Schaltplan-PDF) und `python -I tools\layout_bilder.py` (PNGs).

## Änderungen nach dem Review (2026-12-21)

- LM2596-Langlöcher 1,4 × 2,2 mm (vorher 1,2), Pads 2,8 × 3,4 mm: quer ± 0,5 mm, längs ± 0,25 mm Spiel je Loch.
- CS-Tiefpass direkt am GPIO1: R7 1 kΩ in Serie, C6 47 nF nach GND, beide liegend unter dem T-Display.
  τ = 1 kΩ × 47 nF ≈ 0,05 ms, mit den 2,49 kΩ des Pololu ≈ 0,16 ms; ACK (≥ 5 ms) unkritisch. Testpunkt CS bleibt vor dem Filter.
- LM2596 und INA219 1,5 mm nach hinten (Abstand zum T-Display, siehe unten).
- Gleisanzeige: Duo-LED D4 rot/grün (2-polig, Reichelt LED 3 RG) mit R8 4,7 kΩ direkt zwischen Gleis A und B, links neben den Bananen-Lötösen; Lichtschacht im Deckel, Beschriftung „Gleis“. Aus = keine Spannung, gelb/orange = DCC, rot/grün = Analog je Richtung.

## Prüfstand (2026-12-21, nach dem Review)

- **ERC:** 0 Fehler, 0 Warnungen.
- **Netzliste gegen `schaltung.py`:** 129 Pins, 0 Abweichungen, 0 Einzelnetze. 46 Bauteile auf 3 Blättern.
- **Routing:** Freerouting 2.6, vollständig verbunden.
  - 448 Leiterbahnstücke, davon 272 auf B.Cu.
  - 147 Vias, davon 106 GND-Stitching-Vias. 21 GND-Inseln, alle über Vias oder THT-Pads angebunden.
  - Während des Routens sperren Quadrate um die Schraubenlöcher (H1–H4, M2,5 am INA219) Leiterbahnen und Vias (`tools/vorrouten.py`).
- **DRC** (kicad-cli, mit Schaltplanabgleich): **0 Fehler**, 0 offene Verbindungen, 0 Footprint-Fehler.
  - 5 Warnungen im Bestückungsdruck, alle an Umrissen aus der KiCad-Bibliothek.
  - 4 × `silk_edge_clearance` an J1 (DC-Buchse an der Hinterkante) und J6 (XH-10 ragt über die rechte Kante). JLCPCB schneidet den Druck am Rand ab.
  - 1 × `silk_over_copper` am Umriss von J1 über dem eigenen Pad 1.
- **Layoutvorgaben** (`tools/pruefe_layout.py`): alle 5 erfüllt.
  - Platine 100 × 72 mm, Löcher wie Rev A.
  - Leistungspfad durchgehend 1,5 mm. Das gilt für VIN_RAW, VIN_F, V_IN, V_MOT, GLEIS_A und GLEIS_B. Die 2 Vias im Leistungspfad haben 1,2/0,6 mm.
  - Antennenbereich auf beiden Lagen kupferfrei.
  - Unter den Schraubenköpfen (M3 r = 3,5 mm, M2,5 r = 2,8 mm) liegen keine fremden Netze.
  - Nur THT, außer Lötbrücke JP1.
- **Wärmefallen:** 2 GND-Pads sind vollflächig angebunden (J5.2, J6.10). Freerouting-Leiterbahnen hatten ihnen Stege abgeschnitten.
- **Abstände:** LM2596-Modulkante zur T-Display-Platinenkante 2,6 mm (Modulumrisse, nicht Pinreihen). LM2596 und INA219 sind dafür 1,5 mm nach hinten gerückt; das INA219 steht 0,7 mm vor der Hinterkante.

**Hinweis:** Das Layout ist autogeroutet. Unter dem T-Display und dem LM2596-Modul verlaufen Signalleitungen auf beiden Lagen. Die GND-Fläche ist dort in Inseln geteilt, alle sind über Vias oder THT-Pads angebunden. Bei einer Rev M2 lohnt Handrouting der Logikleitungen.

## TODO nächste Platinen-Revision

Die bestellte Rev M (KW 52/2026) hat Pad 3 von J1 (Schaltkontakt der DC-005C, unbeschaltet) auf der falschen Seite.
Abhilfe beim Aufbau: Pin 3 abknipsen, siehe [`docs/aufbau.md`](docs/aufbau.md). `fertigung/` und die Bilder in `docs/` zeigen den bestellten Stand.

- [x] Footprint `DC-005C` und `tools/footprints.py`: Pad 3 auf (−4,7 | 11). Abgeglichen mit EasyEDA C84007 und Datenblatt;
      Langlöcher bleiben 1,6 × 0,9 mm (Datenblatt 1,5 × 0,8 mm, EasyEDA 2,3 × 0,8 mm).
- [x] Platine: Footprint J1 aktualisiert, GND-Bahn auf B.Cu zwischen Pad 3 und Pad 1 verlegt (lief sonst durch das neue Pad 3).
      DRC 0 Fehler, 0 offen, dieselben 5 Druckwarnungen. Die Platine weicht damit vom bestellten Stand ab (Platine vor der Änderung: Commit `bf9a2b2`).
- [ ] Gerber, Layout-/Bestückungsbilder und `traeger_module_mass.scad` (Kasten J1) neu erzeugen.
- [ ] Hinweis „Pin 3 abknipsen“ in `docs/aufbau.md` für die neue Revision entfernen.

## Offen

- **Bestellfreigabe:** Die Voraussetzung ist erfüllt (Stand 2026-12-22). Der Scanner liest am Steckbrett zuverlässig aus,
  und CS erkennt den ACK. Messung mit Firmware 0.5.1 (`steckbrett_module`), 81 Prüfungen an zwei Decodern:
  - Quelle „CS oder INA219“: 81/81 richtig
  - CS allein: 79/81 richtig. Die 2 Fehlentscheidungen waren Pulse, die nur 4 ms lang gemessen wurden.
  - INA219 allein: 80/81 richtig
  - Hub bei ACK mindestens 117 mA, ohne ACK höchstens 9 mA. Schwelle 60 mA / 5 ms.

  Die CS-Beschaltung bleibt unverändert: R7/C6 mit τ ≈ 0,16 ms ist gegen 5 ms ACK unkritisch. Bestellt wird mit der
  Sammelbestellung (`docs/sammelbestellung_jlcpcb.md`).
- **J3/J4 als gewinkelte Stiftleisten:** geprüft, **nicht umgesetzt** (2026-12-22). Mit Haube bleibt ein Nachteil:
  - **Q1** steht 19 mm hoch und braucht ohnehin eine Haube.
  - **J4** gewinkelt nach vorn ginge nur mit gedrehtem Footprint. Dann läge Pin 1 am anderen Ende, und die Pinnummern
    im Schaltplan müssten umgekehrt werden, damit die Leiterbahnen bleiben.
  - **J3** liegt direkt hinter J4. Nach vorn ist es von J4 verdeckt, hinten liegen R6, rechts R2/J5. Gewinkelt ginge es
    nur mit Verschieben und neuem Routing.
  - **Entschieden (2026-12-22):** J3 ist im Pult eine Reserve ohne gesteckten Stecker. Die Haube über J3 entfällt
    (Stiftleiste 8,5 mm < 16,7 mm). Q1 liegend geht ohne Layout-Umbau nicht, seine Haube bleibt.
- Firmware-Env `pult_module` (Phase 4) ist angelegt: gleiche Pins und Firmware wie `steckbrett_module`.
  Gehäuse: [`../../gehaeuse/pult_module.scad`](../../gehaeuse/README.md#variante-rev-m-pult_modulescad) (Phase 3,
  Kollisionsprüfung ohne Befund).
- Bestellbezeichnungen mit „prüfen“ in [`docs/aufbau.md`](docs/aufbau.md).
