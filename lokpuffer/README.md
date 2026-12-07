# Lokpuffer für Döhler & Haass-Decoder

Pufferspeicher für D&H-Lokdecoder in Spur TT. Er überbrückt kurze Stromunterbrechungen (Schmutz, Weichenherzstücke) mit Polymer-Tantal-Kondensatoren. Die Funktionen orientieren sich an D&H SP16A: Drossel, Ladestrombegrenzung mit Entladediode, Spannungsbegrenzung.

**Status:** Konzept und Schaltplan Rev A (Entwurf), wartet auf Freigabe. Layout folgt danach.

## Inhalt

- `hardware/` – KiCad-10-Projekt; der Schaltplan wird aus [`hardware/tools/schaltung.py`](hardware/tools/schaltung.py) erzeugt
- `hardware/lokpuffer_schaltplan.pdf` – Schaltplan
- `docs/` – Fotos und Messergebnisse (folgt)

## Anschlussplan

> **Nur an VS (+) und GND (–) des Decoders anschließen** (laut D&H-Anleitung).
> **Nie** an die Gleisanschlüsse (rot/schwarz) und **nie** an die Motoranschlüsse (orange/grau). Dort zerstört der Puffer den Decoder oder arbeitet nicht.

```
   D&H-Decoder                          Lokpuffer
 ┌──────────────┐                    ┌──────────────────────────────┐
 │  Gleis  ●  ● │  nicht verwenden   │                              │
 │  Motor  ●  ● │  nicht verwenden   │                              │
 │              │                    │                              │
 │  VS (+)  ●───┼──── Litze rot ─────┼─● VS     L1 ─ R1/Q1 ─┬─ C ─┐ │
 │  GND (–) ●───┼──── Litze schwarz ─┼─● GND ──────────────┴─────┘ │
 └──────────────┘                    └──────────────────────────────┘
```

- Die Lage von VS und GND ist je nach Decoder verschieden. Bitte immer in der Anleitung des jeweiligen D&H-Decoders nachsehen. Viele Decoder haben dafür beschriftete Lötpads auf der Unterseite.
- Litzen: 0,1–0,14 mm², so kurz wie möglich. Den Puffer gegen Kurzschluss zum Lokgehäuse isolieren (Schrumpfschlauch oder Kapton).
- Beim Programmieren auf dem Programmiergleis bleibt der Puffer angeschlossen. Ob das klappt, prüft der Testablauf unten.

## Funktion

```
VS ──L1 22 µH──┬──R1 100 Ω──Q1 (C→E)──┬── VCAP ──┬── C2…C5 (4 × 100 µF) ── GND
               │            │          │          ├── C6, C7 Nachrüstpads (unbestückt)
               │       R2 10 k / D2 15 V          └── EXT+ / EXT– (externer Elko, Variante b)
               └────────◄── D1 B5819W ─┘   (Entladen: VCAP → Decoder)
```

| Funktion | Umsetzung | Zweck |
|---|---|---|
| **Entkopplung** | Drossel L1 22 µH (SWPA4030, 1,3 A, 0,29 Ω) | Hält schnelle Vorgänge von den Kondensatoren fern: DCC-Flanken, Motor-PWM, ABC-/Asymmetrie-Erkennung des Decoders. Begrenzt außerdem den Rippelstrom in den Kondensatoren. |
| **Ladestrombegrenzung** | R1 100 Ω / 1 W (2512) | Ladestrom höchstens ca. 160 mA. Die Zentrale sieht beim Aufgleisen keinen Kurzschluss. |
| **Entladediode** | D1 B5819W (Schottky 1 A) | Umgeht R1 und Q1 beim Entladen: Der Puffer speist den Decoder mit nur ca. 0,3–0,4 V Verlust. |
| **Spannungsbegrenzung** | Q1 BC817-40 als Emitterfolger, Z-Diode D2 BZT52C15, R2 10 k, C1 100 nF | VCAP = U_Z − U_BE ≈ **14 V typisch, höchstens 15,0 V**. Damit sind die 16-V-Kondensatoren geschützt. |
| **Nachrüstpads** | C6, C7 (7343, unbestückt), EXT+/EXT– | Weitere Polymer-Tantal-Kondensatoren von Hand oder ein externer Elko |

**Warum die Spannungsbegrenzung auch beim Programmieren hilft:** Liegt VS über VCAP + 0,3 V, sperrt D1. Der Puffer liefert dann keinen Strom, weder zum ACK-Impuls des Decoders (60 mA für 6 ms) noch in die Asymmetrie-Messung. Er springt erst ein, wenn VS wirklich einbricht.

Das funktioniert nur, solange VS deutlich über der Begrenzung liegt: VS ≥ ca. 15,5 V, also Gleisspannung ≥ ca. 17 V. Bei niedrigerer Gleisspannung folgt VCAP der Spannung VS, und der Puffer kann ACK-Impulse abschwächen. → Den Teststand mit 18 V betreiben und den ACK im Testablauf prüfen.

### Rechnung

| Größe | Wert |
|---|---|
| VCAP (BZT52C15: 13,8–15,6 V bei 5 mA, U_BE ≈ 0,65 V) | 13,1–15,0 V. Bei nur 0,1–0,4 mA Z-Strom typ. ca. 14 V |
| Belastung der Kondensatoren | max. 15,0 V von 16 V (94 %), typ. 14 V (88 %) |
| Ladestrom (VS 16 V, Puffer leer) | 16 V / 100 Ω = 160 mA, sinkt exponentiell |
| Ladezeit (Variante a, 400 µF) | τ = 100 Ω · 400 µF = 40 ms, voll nach ca. 0,2 s |
| Energie in R1 je Ladung | ½ · C · U² = 39 mJ (400 µF) bzw. 0,25 J (zusätzlich 2200 µF extern). Für einen 2512-Widerstand mit 1 W unkritisch. |
| Strom der Z-Diode im Betrieb | (VS − U_Z) / 10 k ≈ 0,1–0,3 mA, Ruheverlust des Puffers ca. 2–5 mW |

**Überbrückungszeit:** t ≈ C · (VCAP − U_D1 − U_min) / I_Decoder. Dabei ist VCAP ≈ 14 V, U_D1 ≈ 0,4 V und U_min ≈ 7 V (angenommene Mindestspannung, wird im Test ermittelt).

| Variante | Kapazität | 50 mA | 100 mA | 200 mA |
|---|---|---|---|---|
| a, 2 × 100 µF | 200 µF | 26 ms | 13 ms | 7 ms |
| a, 4 × 100 µF | 400 µF | 53 ms | 26 ms | 13 ms |
| a, 4 + 2 nachgerüstet | 600 µF | 79 ms | 40 ms | 20 ms |
| b, externer Elko 1000 µF | 1000 µF | 130 ms | 66 ms | 33 ms |

## Varianten

| | **a) schmal** | **b) externer Elko** |
|---|---|---|
| Breite | ca. 6,5 mm (Kondensator 4,3 mm + Rand) | ca. 6,5 mm |
| Länge | ca. 13 mm Begrenzungsteil + 8 mm je Kondensator. Mit 4 Kondensatoren ca. 45 mm. Zwischen den Kondensatoren gibt es Trennlinien, so lässt sich die Platine auf 3, 2 oder 1 Kondensator kürzen. | ca. 16 mm |
| Bestückung | C2–C5 bestückt, C6/C7 unbestückt | C2–C5 unbestückt (optional 1 × bestückt), Elko an EXT+/EXT– |
| Elko | – | ≥ 16 V, empfohlen 25 V, z. B. 470–2200 µF je nach Platz |

Der Schaltplan ist für beide Varianten gleich. Sie unterscheiden sich nur in Layout und Bestückung (DNP). `fertigung.py` erzeugt im Layout-Schritt je Variante eine eigene JLCPCB-BOM.

## Bauteile (JLCPCB/LCSC, über die Teile-API geprüft)

Diese Teile gelten auch für den **Wagendecoder** (Pufferstufe und Gleichrichter-Dioden). So ist eine gemeinsame JLCPCB-Bestellung möglich, siehe [`../wagendecoder/README.md`](../wagendecoder/README.md).

| Bauteil | Typ | LCSC | Gehäuse | Lager | Klasse |
|---|---|---|---|---|---|
| Pufferkondensator 100 µF / 16 V, Polymer-Tantal | Panasonic POSCAP 16TQC100MYF | C109085 | 7343-20 (7,3 × 4,3 × 1,9 mm) | 14 629 | Ext |
| Drossel 22 µH, 1,3 A | Sunlord SWPA4030S220MT | C83472 | 4 × 4 × 3 mm | 33 649 | Ext |
| Ladewiderstand 100 Ω 1 W | Uniroyal 25121WF1000T4E | C35218 | 2512 | 27 645 | Ext |
| Längstransistor NPN | Nexperia BC817-40,215 | C52801 | SOT-23 | 382 881 | Ext |
| Z-Diode 15 V | BZT52C15 | C2104 | SOD-123 | 107 123 | Ext |
| Schottky-Diode 1 A / 40 V (Entladung) | B5819W | C8598 | SOD-123 | 1,84 M | **Basic** |
| 10 k | 0603WAF1002T5E | C25804 | 0603 | 49 M | **Basic** |
| 100 nF X7R 50 V | CC0603KRX7R9BB104 | C14663 | 0603 | 33 M | **Basic** |

Zur Auswahl:

- **Kondensator:** Als Polymer-Tantal mit 16 V und 100 µF ist bei JLCPCB nur der POSCAP 16TQC100MYF gut lieferbar. Die Höhe von 1,9 mm (D2) laut Panasonic-Datenblatt prüfe ich vor dem Layout.
  - Alternative für mehr Spannungsreserve: 25TQC68MYF (C147772, 68 µF / 25 V, gleiche Bauform, 5195 Stück auf Lager).
- **Z-Diode:** BZT52C14 ist bei JLCPCB nicht auf Lager. Mit BZT52C13 (C173428, 12,35–13,65 V) läge VCAP bei 11,7–13,0 V. Das schont die Kondensatoren mehr, liefert aber ca. 25 % weniger Energie.

## Testablauf am Teststand

Voraussetzung: Teststand mit 18 V Eingang, Lok auf dem Rollenprüfstand bzw. dem Programmiergleis.

1. **Puffer allein prüfen (vor dem Einbau)**
   - Mit dem Multimeter: kein Kurzschluss zwischen VS–GND und VCAP–GND (Kondensatoren laden sich beim Messen langsam auf).
   - VS/GND an ein Labornetzteil anschließen, 16 V, Strombegrenzung 300 mA. Erwartet: VCAP 13,1–15,0 V (typ. ca. 14 V), der Ladestrom-Stoß klingt in < 0,5 s ab.
   - Netzteil abschalten. Der Puffer muss sich über eine Last (z. B. 1 k) entladen, D1 leitet.
2. **Einbau:** Puffer an VS und GND des Decoders löten (Anschlussplan oben), isolieren, Lok zusammenbauen.
3. **CV lesen mit Puffer (Programmiergleis, max. 250 mA)**
   - CV1, CV7, CV8 lesen, je 3-mal. Ergebnis und Lesedauer notieren.
   - Zum Vergleich einmal ohne Puffer lesen (Litze VS ablöten oder nicht anschließen).
   - Schlägt das Lesen mit Puffer fehl: Eingangsspannung prüfen (18 V) und Ergebnis in `docs/` festhalten.
4. **Überbrückungszeit messen (Rollenprüfstand)**
   - Lok auf mittlere Fahrstufe stellen, Licht an.
   - Der Teststand schaltet die Endstufe für eine feste Zeit ab: nSLEEP aus, Ausgänge hochohmig, keine Kurzschlussbremse. Die Zeit steigt in Stufen: 10, 20, 50, 100, 200, 500 ms.
   - Für jede Stufe notieren, ob der Motor weiterläuft, ob das Licht flackert und ob der Decoder neu startet (Fahrstufe weg / Licht kurz aus).
   - Mit dem Oszilloskop an VS: Entladekurve aufnehmen, die Spannung beim Neustart des Decoders gibt U_min.
   - Der Teststand misst nach dem Wiedereinschalten den Nachladestrom über INA180/I_SENSE. Spitze ≤ ca. 160 mA plus Fahrstrom.
   - **Überbrückungszeit** = längste Unterbrechung ohne Neustart und ohne Motorstopp. Mit der Rechnung oben vergleichen.
5. **Ergebnis** mit Decodertyp, Variante, Kapazität und Gleisspannung in `docs/messungen.md` eintragen.

Die Abschaltfunktion mit einstellbarer Dauer gehört in die Teststand-Firmware (privat, `tt-firmware`).

## Offene Punkte zur Freigabe

1. **Spannungsgrenze:** BZT52C15 ergibt typ. 14 V / max. 15,0 V (deine Vorgabe „ca. 15 V“). Die Alternative BZT52C13 ergibt max. 13,0 V, das schont die Kondensatoren, liefert aber weniger Energie.
2. **Anzahl der Kondensatoren in Variante a:** 4 Plätze mit Trennlinien (45 mm, kürzbar) oder fest 2 bzw. 3 Plätze? Alternativ beidseitige Bestückung bei halber Länge, das kostet bei JLCPCB mehr.
3. **Lötpads:** 2 × 2 mm für Litzen an einem Ende, Variante b zusätzlich EXT+/EXT– am anderen Ende.
