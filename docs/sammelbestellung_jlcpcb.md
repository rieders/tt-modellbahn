# Sammelbestellung JLCPCB

Stand 2026-12-31. **Alle vier Platinen sind bestellt, KW 52/2026** (Rev M, Wagendecoder mit SMT-Bestückung, Lokpuffer, Adapterplatine Flash-Halterung).
Die Teile zum Selbstlöten (LCSC, Reichelt) sind davon nicht erfasst. Preise ohne Gewähr, verbindlich ist der Warenkorb.

Nicht dabei: Licht- und Soundknoten Rev 2 (erst nach dem Test von Rev 1), Trägerplatine Rev A.

## Was bestellt wird

| # | Platine | Upload-Datei | Größe | Dicke | Menge | Bestückung | Status |
|---|---|---|---|---|---|---|---|
| 1 | Trägerplatine Rev M | [`traeger_module_gerber.zip`](../teststand/hardware/traeger_module/fertigung/traeger_module_gerber.zip) | 100,1 × 72,1 mm | 1,6 mm | 5 | nein | bestellt, KW 52/2026 |
| 2 | Wagendecoder Rev 1, Panel 6 × 1 | [`wagendecoder_panel_gerber.zip`](../wagendecoder/hardware/rev1/fertigung/wagendecoder_panel_gerber.zip) | 50,1 × 72,1 mm | **0,8 mm** | 5 Panels | **2 Panels = 12 Decoder** (SMT) | bestellt, KW 52/2026 |
| 3 | Lokpuffer Rev A, Panel 6 × 1 | [`lokpuffer_panel_gerber.zip`](../lokpuffer/hardware/fertigung/lokpuffer_panel_gerber.zip) | 48,6 × 63,1 mm | **0,8 mm** | 5 Panels = 30 Stück | nein | bestellt, KW 52/2026 |
| 4 | Adapterplatine Flash-Halterung | [`flash_adapter_gerber.zip`](../flash-halterung/hardware/fertigung/flash_adapter_gerber.zip) | 55,1 × 34,9 mm | 1,6 mm | 5 | nein | bestellt, KW 52/2026 |

Gemeinsame Optionen: FR-4, 2 Lagen, Grün, Druck weiß, **HASL (with lead free)**, 1 oz, Vias Tented, „Mark on PCB: Remove Mark“.

- Nr. 2 und 3: „Delivery Format: Panel by Customer“, 1 Spalte × 6 Reihen, „Different Design: 1“ (sechsmal dieselbe Platine).
- Nr. 1: Die vier Langlöcher 1,4 × 2,2 mm in der Gerber-Vorschau prüfen (siehe [`bestellung_jlcpcb.md`](../teststand/hardware/traeger_module/docs/bestellung_jlcpcb.md)).

## Bestückung Wagendecoder

| Option | Einstellung |
|---|---|
| PCBA Type | Economic. Laut JLCPCB erlaubt: 0,8–1,6 mm, 2–50 Stück, Panel mit Mousebites, ab 0402, Pinabstand ab 0,4 mm (ATtiny1616: genau 0,4 mm) |
| Assembly Side / Menge | Top Side / 2 |
| Tooling holes | „Added by Customer“ (4 Werkzeuglöcher sind im Panel) |
| Confirm Parts Placement | Yes (0,45 $) |
| BOM / CPL | [`wagendecoder_panel_bom_v2.csv`](../wagendecoder/hardware/rev1/fertigung/wagendecoder_panel_bom_v2.csv) / [`wagendecoder_panel_cpl_v4.csv`](../wagendecoder/hardware/rev1/fertigung/wagendecoder_panel_cpl_v4.csv). **Nicht** die Dateien ohne `_panel`, die gelten nur für die Einzelplatine |

Teile für 12 Decoder, JLCPCB-Teile-API vom 2026-12-23. Alle 13 Positionen sind auf Lager. Summe mit Verschnitt laut API: **23,14 $**.

| LCSC | Teil | Klasse | Bedarf | Lager | $/Stk | Summe mit Verschnitt |
|---|---|---|---|---|---|---|
| C507118 | ATtiny1616-MNR | **Extended** | 12 | 11 432 | 0,9946 | 11,94 |
| C396098 | NX3008NBKS | **Extended** | 24 | 4 236 | 0,2175 | 5,66 |
| C14289 | HT7533-1 | Basic | 12 | 190 149 | 0,1299 | 1,82 |
| C64886 | B5819WS | Extended, preferred (ohne Gebühr) | 60 | 352 482 | 0,0243 | 1,70 |
| C20917 | AO3400A | Basic | 12 | 1 258 611 | 0,078 | 1,25 |
| C15525 | 10 µF 0402 | Basic | 12 | 6 056 464 | 0,0137 | 0,30 |
| C52923, C1525 | 1 µF, 100 nF 0402 | Basic | je 12 | > 12 Mio. | < 0,005 | 0,19 |
| C25117, C25779, C25744, C25741, C17617 | Widerstände | Basic | 12 / 12 / 24 / 72 / 24 | > 470 000 | < 0,004 | 0,30 |

**Positionen prüfen:** Die Vorschau muss aussehen wie das [Prüfbild](../wagendecoder/hardware/rev1/docs/panel_bestueckung_check.png):
150 Teile auf allen 6 Decodern, nichts auf den Randleisten. Je Panel 6 × U2, bei 2 bestückten Panels also 12.

**Drehungen prüfen:** In der Vorschau muss es aussehen wie im [Bestückungsplan](../wagendecoder/hardware/rev1/docs/bestueckungsplan.png):

- U2: Pin 1 unten links.
- U1: drei Beine links, breite Lasche rechts, Pin 1 (GND) oben links. Die Beine müssen auf den Pads liegen.
- Q1: Drain (einzelnes Bein) rechts, Pin 1 oben links.
- Q2/Q3: Pin 1 unten links.
- D1–D5: Kathodenring unten, bei allen fünf Dioden.

## Kosten

Bestückungsgebühren laut [JLCPCB-Preisseite](https://jlcpcb.com/help/article/pcb-assembly-price) (Stand 22.10.2026).
Mit „geschätzt“ markierte Werte habe ich nicht abfragen können.

| Posten | $ |
|---|---|
| Rohplatinen Rev M (geschätzt) | 2–4 |
| Rohplatinen Wagendecoder, 5 Panels (geschätzt) | 5–8 |
| Rohplatinen Lokpuffer, 5 Panels (geschätzt) | 5–8 |
| Rohplatinen Adapter (geschätzt) | 2–4 |
| Bestückung: Rüsten 8,18 + Schablone 1,53 + 2 Extended × 3,07 + 936 Lötstellen × 0,0016 + Kontrolle 0,45 | 17,80 |
| Röntgenprüfung QFN: 12 × 0,82 (die Preisseite nennt sie für QFN; ob sie bei Economic anfällt, zeigt der Warenkorb) | 0–9,84 |
| Teile Wagendecoder | 23,14 |
| **JLCPCB Ware** | **ca. 55–75** |
| LCSC-Teile zum Selbstlöten (siehe unten) | 54,21 |
| Versand (geschätzt, je nach Versandart) | 10–30 |
| 19 % Einfuhrumsatzsteuer auf Ware + Versand | 23–30 |
| **Summe vor Zoll** | **ca. 142–189 $** |

### Zoll seit 1. Juli 2026

Unter 150 € Warenwert fallen laut [JLCPCB-FAQ](https://jlcpcb.com/help/article/eu-customs-reform-faq) pro angemeldeter Warenposition an:

- **3 € Zollpauschale**
- **2 € Bearbeitungsgebühr**, laut JLCPCB bei jedem Warenwert

Die Zahl der Positionen legt JLCPCB bzw. LCSC fest. Meine Schätzung:

| | Positionen | Aufschlag |
|---|---|---|
| Platinen (roh und bestückt) | ca. 2 | ca. 10 € |
| LCSC-Teile (Kondensatoren, Dioden, Transistoren, Drosseln, Widerstände, Stecker …) | ca. 5–6 | ca. 25–30 € |

**Damit insgesamt grob 160–205 €** (mit 1 € ≈ 1,15 $ gerechnet, Kurs nicht geprüft).

- **Versandart:** Möglichst eine wählen, bei der JLCPCB alle Abgaben beim Bezahlen einzieht (**DDP**). Sonst kassiert der Zusteller bei der Übergabe
  und berechnet eine Auslagepauschale, bei DHL, UPS und FedEx mindestens ca. 15 €.
- **LCSC-Teile:** Trotz Aufschlag günstiger als der Kauf in der EU, siehe Vergleich.

## Vergleich: LCSC oder EU-Händler

> Der Vergleich gilt für den früheren Kondensator 16TQC100MYF. Seit 2026-12-31 ist der 20TQC100MD2 (C427756) vorgesehen: 44 Stück 47,89 $ statt 25,04 $,
> Spalte A steigt damit um ca. 25 €. Für den neuen Typ wurde der Vergleich nicht wiederholt.

Für die damals 12 Positionen aus dem LCSC-Warenkorb (noch mit JST-XH-Teilen, seit 2026-12-26 Mini-SPOX von Reichelt), abgefragt am 2026-12-23, Beträge inkl. 19 % Umsatzsteuer:

| | A: LCSC im JLCPCB-Paket | B: DigiKey / Reichelt |
|---|---|---|
| POSCAP 16TQC100MYF | 44 Stück, 25,04 $ ≈ 26 € | 50 Stück bei DigiKey zu 2,1206 € netto = **126,18 €** (44 Stück wären teurer: 133,20 €) |
| übrige 11 Positionen | 8,20 $ ≈ 8 € | nicht vollständig ermittelt, siehe unten |
| Zollpauschale, Gebühr und Steuer darauf (geschätzt, 5–6 Positionen) | ca. 25–35 € | 0 € |
| Versand | im JLCPCB-Paket enthalten | DigiKey ab 50 € frei; Reichelt 5,95 €, fällt für Rev M ohnehin an |
| **Gesamt** | **ca. 60–70 €** | **über 126 €** |

**Empfehlung: A, die Teile bei LCSC lassen.** B ist schon ohne die übrigen Teile rund doppelt so teuer.
Das gilt auch bei ungünstigem Kurs (1 $ = 1 €: A ca. 75 €). Kommt LCSC als eigenes Paket, erhöht sich A um dessen Versand; der Abstand zu B beträgt gut 55 €.

- **Reichelt:** kein Polymer-Tantal 100 µF/16 V. Ebenfalls nicht gefunden: 100 Ω 1 W 2512, BZT52C13 in SOD-123, Drossel 22 µH 4 × 4 mm ab 1 A,
  XH-Buchse 10-polig 90°, passende DC-Buchse, einzelner 10-k-Widerstand 0603.
- **DigiKey:** Versandfreiheit ab 50 € (darunter 18 €) laut Shopseite. Der POSCAP ist dort als „nicht für Neukonstruktionen“ gekennzeichnet, für diese Bestellung unkritisch.
- **Mouser, Farnell, TME:** Seiten nicht abrufbar, also **nicht verglichen**. Damit B gleichzieht, müsste der POSCAP dort unter ca. 1,35 € netto kosten.
  Zum Vergleich: DigiKey verlangt selbst bei 3 000 Stück noch 1,57 €.

## Einkaufsliste zum Selbstlöten

### LCSC – ca. 54 $

Upload im LCSC-BOM-Tool: [`sammelbestellung_lcsc_warenkorb.csv`](sammelbestellung_lcsc_warenkorb.csv).

| LCSC | Teil | Menge | $ | Wofür |
|---|---|---|---|---|
| C427756 | POSCAP 100 µF/20 V, 20TQC100MD2 | 44 | 47,89 | 11 Lokpuffer |
| C167883 | Drossel 22 µH, FNR4030S220MT | 20 | 1,58 | Lokpuffer |
| C173428 | BZT52C13 | 50 | 0,79 | Lokpuffer |
| C52801 | BC817-40 | 50 | 0,69 | Lokpuffer |
| C35218 | 100 Ω 1 W 2512 | 20 | 0,68 | Lokpuffer |
| C8598 | B5819W | 20 | 0,48 | Lokpuffer |
| C14663 | 100 nF 0603 | 100 | 0,45 | Lokpuffer |
| C25804 | 10 k 0603 | 100 | 0,17 | Lokpuffer |
| C17414 | 10 k 0805 | 100 | 0,32 | Lokpuffer R3 (Pflicht, Handlötung) |
| C84007 | DC-Buchse DC-005C-20A | 5 | 1,16 | Rev M (J1), Bedarf 1 |

Der Preis der DC-Buchse stammt aus der JLCPCB-Teile-API, Preis und Mindestmenge bei LCSC können abweichen.

### Reichelt – ca. 25 €

| Wofür | Teile | € |
|---|---|---|
| Rev M, 1 Stück | alle Positionen der Tabelle „Reichelt“ in [`aufbau.md`](../teststand/hardware/traeger_module/docs/aufbau.md), dazu 2 Abstandsbolzen M2,5 | ca. 16 |
| Kabel Pult ↔ Halterung | 2 × MOLEX 22057105 (J6, Adapter J1), 2 × MOLEX 50375103, 25 × MOLEX 8701040, siehe [`bestellliste_deutschland.md`](bestellliste_deutschland.md) | 7,77 |
| Adapter, 1 Stück (optional) | 4 × LED 3 mm rot Low-Current, 4 × METALL 470 (Bestellnummern prüfen) | ca. 1 |

Mehrere Preise sind Schätzwerte (in `aufbau.md` mit „prüfen“ markiert). Versand kommt dazu.

### Sonstiges

| Teil | Menge | Hinweis |
|---|---|---|
| Pogo-Pin P75-B1 | 5 | vorhanden, Rohr-Ø 1,05 mm gemessen |
| Neodym-Magnet 5 × 1 mm | 8 | Flash-Halterung |
| Senkschraube M2 × 6 | 4 | Flash-Halterung |
| Filament 1,75 mm, 75 mm | 1 | Scharnierstift |
| Litze für das Kabel, 10-adrig | ca. 0,5 m | Gleisadern 0,22 mm² (AWG 24); Mini-SPOX-Kontakte fassen AWG 28–22 |
| Crimpzange für offene Crimphülsen, AWG 28–20 | 1 | für Mini-SPOX und JST PH |

## Bestellen, Schritt für Schritt

> Schritte 1–6 (Platinen) sind erledigt: bestellt, KW 52/2026. Sie bleiben als Vorlage für Nachbestellungen stehen.

1. Alle vier Platinen sind bestellfertig (Pogo-Rohr gemessen, Bohrung der Adapterplatine 1,20 mm).
2. jlcpcb.com → „Order now“ → Rev M hochladen, Optionen setzen, in den Warenkorb.
3. Wagendecoder-Panel hochladen, **0,8 mm**, „Panel by Customer“ 1 × 6. „PCB Assembly“ einschalten, Optionen wie oben.
4. `wagendecoder_panel_bom_v2.csv` und `wagendecoder_panel_cpl_v4.csv` hochladen. Prüfen: 13 Positionen zugeordnet, Menge U2 = 12 (bei 2 bestückten Panels), alle auf Lager, nur 2 Extended-Teile mit Gebühr.
5. Vorschau mit dem Prüfbild (Lage) und dem Bestückungsplan (Drehung) vergleichen, dann in den Warenkorb.
6. Lokpuffer-Panel hochladen (**0,8 mm**, „Panel by Customer“ 1 × 6), dann die Adapterplatine (1,6 mm).
7. LCSC-Teile: Warenkorb-CSV bei lcsc.com im BOM-Tool hochladen, Mengen prüfen. Beim Versand nachsehen, ob „Combine shipping with JLCPCB order“ angeboten wird.
   Wenn nicht: als eigenes Paket bestellen.
8. Versandart mit eingerechneten Abgaben (DDP) wählen, bei beiden Bestellungen. Gesamtsumme mit der Tabelle vergleichen.
9. Nach dem Bezahlen: E-Mail „Confirm Parts Placement“ abwarten und die Drehungen freigeben. Vorher startet die Bestückung nicht.
10. reichelt.de: Teile für Rev M laut `aufbau.md`, optional LEDs und Widerstände für den Adapter.
