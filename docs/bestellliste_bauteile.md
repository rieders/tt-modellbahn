# Bestellliste Bauteile zum Selbstlöten

> Bestellt wird bevorzugt in Deutschland: [`bestellliste_deutschland.md`](bestellliste_deutschland.md). Diese LCSC-Liste ist die Alternative.
>
> Stiftleisten, Gehäuse und Crimpkontakte für das Kabel Pult ↔ Halterung (Molex Mini-SPOX) kommen in jedem Fall von Reichelt, siehe unten.

Stand 2026-12-25, Lokpuffer-Kondensatoren und R3 vom 2026-12-31. Ein Anbieter: **LCSC**. Reicht für 1 Pult (Trägerplatine Rev M), 1 Adapterplatine und 11 Lokpuffer.
Der Wagendecoder kommt bestückt und braucht nichts.

Upload im LCSC-BOM-Tool: [`bestellliste_lcsc.csv`](bestellliste_lcsc.csv) (34 Positionen, ca. **59,24 $** ohne Versand, Steuer und Zoll).
Preise und Lagerbestand aus der JLCPCB-Teile-API vom 2026-12-25 (Preis der kleinsten Menge); C427756 und C17414 von LCSC, 2026-12-31, Preis der Bestellmenge. Bei LCSC können Preis, Bestand und Mindestmenge abweichen.

## Teil A: Lokpuffer und DC-Buchse (53,67 $)

Diese zehn Positionen stehen auch in [`sammelbestellung_lcsc_warenkorb.csv`](sammelbestellung_lcsc_warenkorb.csv).
**Falls sie mit den Platinen bestellt wurden, die ersten zehn Zeilen aus der CSV löschen.** Nur für die Lokpuffer reicht
[`lokpuffer_lcsc_warenkorb.csv`](../lokpuffer/hardware/fertigung/lokpuffer_lcsc_warenkorb.csv). Immer nur **eine** der drei Listen hochladen, sonst sind die Teile doppelt.

| LCSC | Teil | Hersteller-Nr. | Wofür | Bedarf | Bestellen | $ | Hinweis |
|---|---|---|---|---|---|---|---|
| C14663 | 100n | 100n | Lokpuffer C1 | 11 | **100** | 0.42 |  |
| C427756 | 100µ/20V | 20TQC100MD2 | Lokpuffer C2 C3 C4 C5 | 44 | **44** | 47.89 |  |
| C8598 | B5819W | B5819W | Lokpuffer D1 | 11 | **20** | 0.47 |  |
| C173428 | BZT52C13 | BZT52C13 | Lokpuffer D2 | 11 | **50** | 0.78 |  |
| C167883 | 22µH | FNR4030S220MT | Lokpuffer L1 | 11 | **20** | 1.11 |  |
| C52801 | BC817-40 | BC817-40 | Lokpuffer Q1 | 11 | **50** | 0.68 |  |
| C35218 | 100R 1W | 100R 1W | Lokpuffer R1 | 11 | **20** | 0.68 |  |
| C25804 | 10k | 10k | Lokpuffer R2 | 11 | **100** | 0.14 |  |
| C17414 | 10k 0805 | 0805W8F1002T5E | Lokpuffer R3 | 11 | **100** | 0.32 | Pflicht, Handlötung |
| C84007 | DC-005C-20A | DC-005C-20A | Rev M J1 | 1 | **5** | 1.17 |  |

## Teil B: Trägerplatine Rev M, UPDI-Kabel, Adapterplatine (5,57 $)

Ersetzt die Reichelt-Liste in [`aufbau.md`](../teststand/hardware/traeger_module/docs/aufbau.md).

| LCSC | Teil | Hersteller-Nr. | Wofür | Bedarf | Bestellen | $ | Hinweis |
|---|---|---|---|---|---|---|---|
| C2564 | P-MOSFET TO-220 | IRF4905PBF | Rev M Q1 | 1 | **1** | 0.60 |  |
| C369102 | PTC 1,6 A / 30 V, RM 5,1 | JK30-160 | Rev M F1 | 1 | **2** | 0.12 | statt PFRA 160 |
| C7498001 | Z-Diode 15 V 0,5 W DO-35 | BZX55C15PF-M | Rev M D1 | 1 | **5** | 0.09 | statt ZF 15 |
| C2474 | Schottky DO-41 | 1N5819 | Rev M D3 | 1 | **5** | 0.19 |  |
| C85161 | LED 3 mm gelbgrün | 204-10SYGD/S530-E3 | Rev M D2 | 1 | **5** | 0.18 | Standard-LED, bei 1,5–2 mA schwächer als Low-Current |
| C598476 | Duo-LED 3 mm rot/grün, 2-polig | L-937EGW | Rev M D4 | 1 | **2** | 0.65 | genau der Typ aus der Stückliste |
| C110134 | Elko 470 µF 25 V, 10 × 16, RM 5 | 25YXF470MEFC10X16 | Rev M C3 | 1 | **2** | 0.34 | Rubycon, 105 °C, 120 mΩ |
| C112509 | Elko 100 µF 25 V, 6,3 × 11, RM 2,5 | ERS1EM101E11OT | Rev M C1 | 1 | **2** | 0.06 | 25 V statt 16 V |
| C2896143 | Kerko 100 nF 50 V, RM 5 | CCT104K85X7RF5FH5A0 | Rev M C2 C4 C5 | 3 | **10** | 0.41 |  |
| C2169639 | Kerko 47 nF 50 V, RM 2,5 | K473K15X7RF5TL2 | Rev M C6 | 1 | **2** | 0.28 | Beine auf RM 5 biegen; höchstens 5 mm hoch einbauen; nur 95 auf Lager |
| C2903232 | 10 kΩ Metallschicht | MF1/4W-10K±1%-ST52 | Rev M R1 R3 R4 R5 | 4 | **20** | 0.19 |  |
| C714012 | 6,8 kΩ Metallschicht | MF1/4W-6.8KΩ±1%T52 | Rev M R2 | 1 | **10** | 0.11 |  |
| C119339 | 4,7 kΩ Metallschicht | MF1/4W-4.7KΩ±1% T | Rev M R6 R8 | 2 | **10** | 0.12 |  |
| C2903245 | 1 kΩ Metallschicht | MF1/4W-1K±1%-ST52 | Rev M R7 | 1 | **10** | 0.10 |  |
| C46595976 | Buchsenleiste 1×12, 8,5 mm | PM254V-11-12-H85 | Rev M U2 | 2 | **3** | 0.41 |  |
| C2832270 | Buchsenleiste 1×7, 8,5 mm | PM254V-11-07-H85 | Rev M A2 | 2 | **3** | 0.27 |  |
| C2832269 | Buchsenleiste 1×6, 8,5 mm | PM254V-11-06-H85 | Rev M A1 | 1 | **2** | 0.15 |  |
| C2895846 | Stiftleiste 1×40 | PZ254V-11-40P | Rev M J3 J4 U1 | 1 | **1** | 0.27 | 4 + 5 + 4 Stifte abbrechen |
| C480516 | Schraubklemme 2-pol RM 5,08 | 1715721 | Rev M J2 | 1 | **1** | 0.51 | Phoenix, passt genau zum Footprint MKDS 1,5 |
| C157929 | JST-PH 3-pol 90° | S3B-PH-K-S(LF)(SN) | Rev M J5 | 1 | **2** | 0.08 |  |
| C265393 | JST-PH Gehäuse 3-pol | PHR-3 | UPDI-Kabel | 1 | **2** | 0.03 |  |
| C111515 | JST-PH Crimpkontakt | SPH-002T-P0.5S | UPDI-Kabel | 3 | **20** | 0.14 |  |
| C99772 | LED 3 mm rot | 204-10SURD/S530-A3 | Adapter D1–D4 (optional) | 4 | **5** | 0.18 | an Rev M ohne Funktion |
| C119317 | 470 Ω Metallschicht | MF1/4W-470Ω±1% T | Adapter R1–R4 (optional) | 4 | **10** | 0.11 | an Rev M ohne Funktion |

## Nicht bei LCSC gefunden

| Teil | Menge | Hinweis |
|---|---|---|
| LM2596-Modul, einstellbar | 1 | Reichelt DEBO DCDC DOWN 1; Lochbild mit dem Footprint vergleichen |
| Molex Mini-SPOX Stiftleiste 10-pol 90°, 22-05-7105 | 2 | Rev M J6 und Adapter J1; Reichelt [MOLEX 22057105](https://www.reichelt.de/de/de/shop/produkt/molex_stiftleiste_-_mini-spox_-_1x10-polig_-_stecker-445529) |
| Molex Mini-SPOX Gehäuse 10-pol, 50-37-5103 | 2 | Kabel Pult ↔ Halterung; Reichelt [MOLEX 50375103](https://www.reichelt.de/de/de/shop/produkt/molex_crimpgehaeuse_-_mini-spox_-_1x10-polig_-_buchse-445552) |
| Molex Crimpkontakt 5263, 08-70-1040 | 25 | Kabel, Bedarf 20; Reichelt [MOLEX 8701040](https://www.reichelt.de/de/de/shop/produkt/molex_crimpkontakt_-_mini-spox_-_buchse-185737) |
| Bananenbuchse 4 mm rot / schwarz | je 1 | Reichelt BB 4 RT / BB 4 SW |
| Abstandsbolzen M2,5 × 11 mm + 4 Schrauben M2,5 × 5 | 2 | Stütze für den INA219; Länge vorher nachmessen |
| Senkschraube M2 × 6 | 4 | Flash-Halterung |
| Litze, mehrere Farben | – | Gleisadern 0,22 mm² (AWG 24), Mini-SPOX-Kontakte fassen 0,08–0,35 mm² (AWG 28–22, Isolierung höchstens 1,9 mm), PH-Kontakte 0,05–0,22 mm² |

Lötösen (RLP 100) sind nicht nötig: Litzen direkt in TP1, TP2, TP6, TP7, TP10 und TP11 löten, an den übrigen Testpunkten direkt messen.

## Laut Unterlagen vorhanden, bitte kurz nachsehen

- T-Display S3, Pololu DRV8876, INA219, KY-040, Netzteil 12–15 V
- 2 Drucktaster 7 mm (für Gleis EIN/AUS), 5 Pogo-Pins P75-B1, 8 Magnete 5 × 1 mm
- M3-Schrauben und Einschmelzmuttern
- Crimpzange für offene Crimphülsen (Mini-SPOX, JST PH), AWG 28–20: steht nur als „optional“ in der alten Liste, wird aber gebraucht.
  Hinweise in [`flash-halterung/README.md`](../flash-halterung/README.md#kabel-zum-pult).
