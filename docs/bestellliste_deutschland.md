# Bestellliste Bauteile – Händler in Deutschland

Stand 2026-12-25. Das Pult (Trägerplatine Rev M) und die Adapterplatine kommen komplett von **Reichelt**.
Für die Lokpuffer gibt es keinen deutschen Händler, der alles hat, siehe Teil 2.
Alternative mit nur einem Anbieter, aber Versand aus China: [`bestellliste_bauteile.md`](bestellliste_bauteile.md).

Reichelt lässt keine automatische Abfrage zu. Preise und Bezeichnungen stammen aus [`aufbau.md`](../teststand/hardware/traeger_module/docs/aufbau.md)
(21.12.2026), der älteren Stückliste und der Websuche. **Bestand und Preis im Warenkorb prüfen.**

## 1. Reichelt: Pult und Adapterplatine

Bekannte Preise zusammen **21,54 €**, dazu 2 Positionen ohne Preis (mit „?“, zusammen wenige Euro) und Versand.

| Reichelt | Menge | Bezeichner | Teil | € | Hinweis |
|---|---|---|---|---|---|
| PFRA 160 | **1** | F1 | PTC 1,6 A / 30 V | 0,45 |  |
| IRF 4905 | **1** | Q1 | P-MOSFET TO-220 | 1,12 |  |
| ZF 15 | **2** | D1 | Z-Diode 15 V, bedrahtet | 0,06 |  |
| 1N 5819 | **2** | D3 | Schottky-Diode | 0,10 |  |
| LED 3MM 2MA GN | **1** | D2 | LED 3 mm grün, 2 mA | 0,20 | Bezeichnung prüfen |
| LED 3 RG | **1** | D4 | Duo-LED rot/grün, 2-polig | ? | [Artikel](https://www.reichelt.com/de/en/duo-led-2-pin-3-mm-red-green-led-3-rg-p10229.html) |
| FM-A 470U 25A | **1** | C3 | Elko 470 µF 25 V low ESR | 0,55 |  |
| GA-A 100U 16 | **1** | C1 | Elko 100 µF 16 V | 0,47 |  |
| KERKO 100N | **5** | C2, C4, C5 | Kerko 100 nF, RM 5 | 0,20 |  |
| KERKO 47N | **2** | C6 | Kerko 47 nF, RM 5 | 0,10 | Bezeichnung prüfen; höchstens 5 mm hoch |
| METALL 10,0K | **5** | R1, R3, R4, R5 | 10 kΩ | 0,35 |  |
| METALL 6,80K | **2** | R2 | 6,8 kΩ | 0,14 | Bezeichnung prüfen |
| METALL 4,70K | **3** | R6, R8 | 4,7 kΩ | 0,21 | Bezeichnung prüfen |
| METALL 1,00K | **2** | R7 | 1 kΩ | 0,14 | Bezeichnung prüfen |
| BKL 10120951 | **2** | U2 | Buchsenleiste 1×12, 8,5 mm | 1,86 |  |
| FIS MK 01 7G | **2** | A2 | Buchsenleiste 1×7 | 2,60 | gerade Ausführung prüfen |
| BKL 10120948 | **1** | A1 | Buchsenleiste 1×6 | 0,47 |  |
| SL 1X40G 2,54 | **1** | J3, J4, U1 | Stiftleiste 1×40 | 0,20 | Bezeichnung prüfen |
| AKL 101-02 | **1** | J2 | Klemme 2-pol, RM 5,08 | 0,26 |  |
| DC-BU 072752 | **1** | J1 | DC-Buchse 2,1 mm, Print 90° | ? | **Lochbild vergleichen**, siehe unten; [Artikel](https://www.reichelt.com/de/en/dc-socket-2-1-6-3mm-pcb-type-90--dc-bu-072752-p208069.html) |
| DEBO DCDC DOWN 1 | **1** | U1 | LM2596-Modul | 2,80 | Lochbild vergleichen |
| BB 4 RT | **1** | TP1 | Bananenbuchse rot | 0,50 |  |
| BB 4 SW | **1** | TP2 | Bananenbuchse schwarz | 0,50 |  |
| JST PH3P ST90 | **1** | J5 | JST-PH 3-pol, 90° | 0,24 | UPDI |
| JST PH3P BU | **1** | Kabel zu J5 | JST-PH Gehäuse 3-pol | 0,05 |  |
| JST PH CKS | **10** | Kabel zu J5 | JST-PH Crimpkontakt | 0,20 | Bedarf 3 |
| MOLEX 22057105 | **2** | J6 und Adapter J1 | Molex Mini-SPOX 22-05-7105, 10-pol, 90° | 0,98 | statt JST S10B-XH-A-1, siehe unten; [Artikel](https://www.reichelt.de/de/de/shop/produkt/molex_stiftleiste_-_mini-spox_-_1x10-polig_-_stecker-445529) |
| MOLEX 50375103 | **2** | Kabel Pult ↔ Halterung | Mini-SPOX Gehäuse 50-37-5103, 10-pol | 0,54 | [Artikel](https://www.reichelt.de/de/de/shop/produkt/molex_crimpgehaeuse_-_mini-spox_-_1x10-polig_-_buchse-445552) |
| MOLEX 8701040 | **25** | Kabel Pult ↔ Halterung | Crimpkontakt 5263, 08-70-1040 | 6,25 | Bedarf 20; ohne führende Null suchen; [Artikel](https://www.reichelt.de/de/de/shop/produkt/molex_crimpkontakt_-_mini-spox_-_buchse-185737) |

### Molex Mini-SPOX statt JST-XH

Reichelt führt die gewinkelte JST-XH-Buchse nicht 10-polig. Die Molex Mini-SPOX 22-05-7105 passt ohne Änderung in das Lochbild beider Platinen
(Raster 2,5 mm, Pin Ø 0,7 mm, Bohrung 0,95 mm). Artikel und Preise am 2026-12-26 auf reichelt.de abgefragt, alle drei ab Lager.

- **Einbau:** Steckseite zur Platinenkante. Pin 1 liegt dann auf dem eckigen Pad (Gleis A).
- **Kabel 1:1**, an beiden Enden Mini-SPOX (XHP-10 passt nicht). Belegung, Zugentlastung und Crimpzange: [`flash-halterung/README.md`](../flash-halterung/README.md#kabel-zum-pult).
- **Litze:** AWG 28–22 (0,08–0,35 mm²), Isolierung höchstens 1,9 mm. Für die Gleisadern 0,22 mm² (AWG 24).
- An der Rev M sind Pin 6–9 nicht angeschlossen. Ohne die Test-LEDs reichen die Adern 1–5 und 10, also 12 Kontakte.

### DC-Buchse

Das Lochbild der DC-BU 072752 ist nicht geprüft. Die Platine braucht Schlitze 1,6 × 0,9 mm: Plus und Minus 6,65 mm auseinander, der dritte Pin 4,7 mm seitlich
versetzt und 2,55 mm vor dem Pluspin. Im Datenblatt auf der Artikelseite vergleichen. Passt sie nicht: Einbaubuchse 5,5/2,1 mm mit zwei Litzen an J1 anlöten.

### Nicht kaufen

- Lötösen: Litzen direkt in die Bohrungen löten.
- Abstandsbolzen M2,5 × 11: Hülsen drucken, dazu 2 Schrauben M2,5 × 16 mit Mutter.
- Laut Unterlagen vorhanden: 2 Drucktaster 7 mm, Pogo-Pins, Magnete, Netzteil, M3-Schrauben und Einschmelzmuttern, T-Display, Pololu, INA219, KY-040.

Bei Bedarf dazulegen: Litze 0,14 mm² (AWG 26) und 0,22 mm² (AWG 24) für die Gleisadern, Senkschrauben M2 × 6 (4 Stück),
Crimpzange für offene Crimphülsen AWG 28–20 (Mini-SPOX, JST PH).

## 2. Lokpuffer: auf mehrere Händler verteilt

Mengen je Puffer; für 11 Puffer mal 11.

| Teil | je Puffer | Händler | Artikel | Bemerkung |
|---|---|---|---|---|
| C2–C5 POSCAP 20TQC100MD2 | 4 | RS Components | [240-3743](https://uk.rs-online.com/web/p/tantalum-capacitors/2403743P) | Preis nur bei RS UK gefunden: 50 Stück 75,70 £ netto; Preis, Bestand und Packungsgröße in Deutschland prüfen |
| R1 100 Ω 1 W 2512 | 1 | Voelkner | Weltron CR-12JL4--100R | ca. 0,10 €; Artikelseite nicht gefunden, nur Erwähnung |
| D1 Schottky SOD-123 | 1 | Reichelt | [1N5819HW-7-F](https://www.reichelt.com/de/en/shop/product/schottky_40v_1a_sod123_450mw-382908) | statt B5819W, 40 V / 1 A |
| D2 Z-Diode 13 V | 1 | Reichelt | SMD ZF 13 | MiniMELF statt SOD-123, liegt noch ca. 0,5 mm je Seite auf den Pads |
| L1 Drossel 22 µH | 1 | Reichelt | [Bourns SRN4018-220M](https://www.reichelt.com/de/en/shop/product/inductor_smd_4018_ferrite_22_h-245607) | 0,9 A, 348 mΩ, 1,8 mm hoch; Anschlussmaße prüfen |
| **R3 10 kΩ 0805 (Pflicht)** | 1 | Reichelt | Bezeichnung nicht geprüft | Handlötung; bei nur 1 Kondensator bedrahtet, 1/8 W |
| Q1 BC817-40, R2 10 kΩ 0603, C1 100 nF 0603 | je 1 | Reichelt | Bezeichnung nicht geprüft | Standardteile |

- **RS** richtet sich laut AGB an Gewerbekunden, hat aber auch AGB für Verbraucher. Ob Privatbestellungen angenommen werden, vorher klären.
- **Kosten:** 44 Kondensatoren für 11 Puffer kosten bei LCSC ca. 48 $. Ein geprüfter Preis aus Deutschland liegt für den 20-V-Typ nicht vor.
- **Nicht als Ersatz nehmen:** normale Tantal-Kondensatoren wie KEMET T495D107M016 (Reichelt). Der Puffer lädt bis ca. 13,5 V, das ist für 16-V-Typen
  mit Mangandioxid zu knapp; sie können bei einem Defekt brennen. Außerdem sind andere Bauhöhen möglich.
