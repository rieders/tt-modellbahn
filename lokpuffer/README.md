# Lokpuffer für Döhler & Haass-Decoder

Pufferspeicher für D&H-Lokdecoder in Spur TT. Er überbrückt kurze Stromunterbrechungen (Schmutz, Weichenherzstücke) mit Polymer-Tantal-Kondensatoren. Die Funktionen orientieren sich an D&H SP16A: Drossel, Ladestrombegrenzung mit Entladediode, Spannungsbegrenzung.

**Status:** Rev A – Schaltplan, Layout (DRC sauber), Panel und Gerber fertig zur Review. Wird unbestückt bestellt und von Hand gelötet ([Aufbau](docs/aufbau.md)).

## Inhalt

- `hardware/` – KiCad-10-Projekt; Schaltplan und Layout werden per Skript erzeugt (siehe [Platine](#platine-rev-a))
- `hardware/lokpuffer_schaltplan.pdf` – Schaltplan
- `hardware/fertigung/` – Gerber (Einzelplatine und Panel), LCSC-Warenkorb
- [`docs/aufbau.md`](docs/aufbau.md) – Lötreihenfolge, Kürzen, Prüfung; später Fotos und Messergebnisse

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
               │            │          │          └── an den Trennlinien auf 3/2/1 Kondensatoren kürzbar
               │       R2 10 k / D2 13 V      └── R3 10 k ── GND (Pflicht, Handlötung)
               └────────◄── D1 B5819W ─┘   (Entladen: VCAP → Decoder)
```

| Funktion | Umsetzung | Zweck |
|---|---|---|
| **Entkopplung** | Drossel L1 22 µH (SWPA4030, 1,3 A, 0,29 Ω) | Hält schnelle Vorgänge von den Kondensatoren fern: DCC-Flanken, Motor-PWM, ABC-/Asymmetrie-Erkennung des Decoders. Begrenzt außerdem den Rippelstrom in den Kondensatoren. |
| **Ladestrombegrenzung** | R1 100 Ω / 1 W (2512) | Ladestrom höchstens ca. 160 mA. Die Zentrale sieht beim Aufgleisen keinen Kurzschluss. |
| **Entladediode** | D1 B5819W (Schottky 1 A) | Umgeht R1 und Q1 beim Entladen: Der Puffer speist den Decoder mit nur ca. 0,3–0,4 V Verlust. |
| **Spannungsbegrenzung** | Q1 BC817-40 als Emitterfolger, Z-Diode D2 BZT52C13, R2 10 k, C1 100 nF | VCAP = U_Z − U_BE ≈ **12,3 V typisch, höchstens ca. 13,1 V** (bei 60 °C ca. 13,5 V). Die 20-V-Kondensatoren bleiben damit unter 80 % ihrer Nennspannung (16 V). |
| **Entladewiderstand (Pflicht)** | R3 10 k von VCAP nach GND, auf Rev A von Hand nachgelötet ([Aufbau](docs/aufbau.md#3-oberseite)) | Leitet den Sperrstrom von D1 ab (laut Kennlinie ca. 5 µA bei 25 °C, ca. 60 µA bei 75 °C). Q1 kann keinen Strom aufnehmen; ohne R3 könnte VCAP deshalb bis fast auf VS steigen. |
| **Kürzbar** | Trennlinien zwischen C2…C5 | 4, 3, 2 oder 1 Kondensator je nach Platz in der Lok |

**Warum die Spannungsbegrenzung auch beim Programmieren hilft:** Liegt VS über VCAP + 0,3 V, sperrt D1. Der Puffer liefert dann keinen Strom, weder zum ACK-Impuls des Decoders (60 mA für 6 ms) noch in die Asymmetrie-Messung. Er springt erst ein, wenn VS wirklich einbricht.

Das funktioniert nur, solange VS deutlich über der Begrenzung liegt: VS ≥ ca. 13,5 V, also Gleisspannung ≥ ca. 15 V. Bei niedrigerer Gleisspannung folgt VCAP der Spannung VS, und der Puffer kann ACK-Impulse abschwächen. Mit der 13-V-Z-Diode reicht dafür die übliche Gleisspannung von 16–18 V; den ACK trotzdem im Testablauf prüfen.

### Rechnung

| Größe | Wert |
|---|---|
| VCAP (BZT52C13: 12,35–13,65 V bei 5 mA, U_BE ≈ 0,55–0,65 V) | 11,7–13,1 V, bei 60 °C bis ca. 13,5 V. Bei nur 0,1–0,4 mA Z-Strom typ. ca. 12,3 V |
| Belastung der Kondensatoren | max. ca. 13,1 V von 20 V (66 %), warm 13,5 V (68 %), typ. 12,3 V (62 %) |
| Ladestrom (VS 16 V, Puffer leer) | 16 V / 100 Ω = 160 mA, sinkt exponentiell |
| Ladezeit (4 Kondensatoren, 400 µF) | τ = 100 Ω · 400 µF = 40 ms, voll nach ca. 0,2 s |
| Energie in R1 je Ladung | ½ · C · U² ≈ 30 mJ (400 µF). Für einen 2512-Widerstand mit 1 W unkritisch. |
| Strom der Z-Diode im Betrieb | (VS − U_Z) / 10 k ≈ 0,1–0,3 mA, Ruheverlust dadurch ca. 2–5 mW |
| Strom durch R3 | 12,3 V / 10 k ≈ 1,2 mA, 15 mW in R3, aus VS ca. 20 mW. Einfluss auf die Überbrückungszeit unter 3 % (ab 50 mA Last) |

**Überbrückungszeit:** t ≈ C · (VCAP − U_D1 − U_min) / I_Decoder. Dabei ist VCAP ≈ 12,3 V, U_D1 ≈ 0,4 V und U_min ≈ 7 V (angenommene Mindestspannung, wird im Test ermittelt).

| Kondensatoren | Kapazität | 50 mA | 100 mA | 200 mA |
|---|---|---|---|---|
| 1 | 100 µF | 10 ms | 5 ms | 2 ms |
| 2 | 200 µF | 20 ms | 10 ms | 5 ms |
| 3 | 300 µF | 29 ms | 15 ms | 7 ms |
| 4 | 400 µF | 39 ms | 20 ms | 10 ms |

Gegenüber der 15-V-Z-Diode sind das etwa 25 % weniger – dafür bleiben die Kondensatoren weiter unter ihrer Nennspannung, und der Puffer stört den ACK schon ab ca. 15 V Gleisspannung nicht mehr.

## Platine Rev A

| | |
|---|---|
| Maße | 48,5 × 6,5 mm, 0,8 mm, 2 Lagen. Kürzbar auf 38,5 / 28,7 / 18,9 mm (3 / 2 / 1 Kondensator) |
| Bauhöhe | Oberseite: Drossel 3,0 mm, Kondensatoren 1,9 mm; Unterseite (nur unter Drossel und C2): bis 1,35 mm. Gesamt ca. 5,2 mm am Anschlussende, 2,7 mm ab C3 |
| Oben | Lötpads VS (+) / GND (–) 2 × 2 mm, Drossel L1, C2…C5 in Längsrichtung (Pluspol links) |
| Unten | Begrenzungsstufe R1, Q1, D1, D2, R2, C1 (unter L1 und C2, wird also nie abgeschnitten) |
| Footprints | handlötfreundlich: KiCad-HandSolder-Varianten, SOD-123 und Drossel mit um 0,4 mm verlängerten Pads |
| Leiterbahnen | Sammelschienen VCAP (oben) und GND (unten) 0,8 mm entlang der Kanten; Leistungsnetze 0,4 mm, nach dem Routing auf mind. 0,3 mm verbreitert – Ausnahme ein 3,6 mm langes VS_L-Stück mit 0,2 mm zwischen zwei Vias unter C2 (kein Pad); GND-Flächen beidseitig |
| Bestellung | unbestückt als Panel 6 × 1 (48 × 63 mm, Randleisten 5 mm, Mousebites mittig unter C3 und C5) |

![Bestückungsplan](hardware/docs/bestueckungsplan.png)

Layout: [Oberseite](hardware/docs/layout_oben.png) · [Unterseite](hardware/docs/layout_unten.png) · [Panel](hardware/docs/panel_oben.png)

Prüfungen: ERC 0, Netzliste ohne Abweichung, DRC 0 Verstöße / 0 Warnungen mit Schaltplanabgleich,
`tools/trennpruefung.py`: an jeder Trennlinie gekürzt bleiben alle Verbindungen erhalten.

Erzeugen (aus `hardware/`; KiCad-Python = `"C:\Program Files\KiCad\10.0\bin\python.exe"`):

```
python -I tools\gen.py                     Schaltplan, Bibliothek, Projekt (ERC: kicad-cli sch erc)
python -I tools\pruefe.py [--lcsc]          Netzliste gegen schaltung.py, LCSC-Teile über die JLCPCB-API
KiCad-Python -I tools\route.py              Platine neu (platine.py) + Freerouting, bis DRC und Trennprüfung sauber
KiCad-Python -I tools\panel.py              Panel 6 × 1
python -I fertigung.py [--panel]            Gerber, Schaltplan-PDF, LCSC-Warenkorb
python -I tools\layout_bilder.py            Bilder (--pcb panel\lokpuffer_panel.kicad_pcb), tools\bestueckungsplan.py
```

## Bauteile (JLCPCB/LCSC, über die Teile-API geprüft)

Der Lokpuffer wird unbestückt bestellt; die Teile kommen über den LCSC-Warenkorb [`hardware/fertigung/lokpuffer_lcsc_warenkorb.csv`](hardware/fertigung/lokpuffer_lcsc_warenkorb.csv) (nur LCSC-Nummer und Menge; 11 Puffer = 10 + 10 %, auf LCSC-Mindestmengen aufgerundet, ca. 53 USD ohne Versand, Stand 2026-12-31). Lagerstand unten: JLCPCB-Teile-API, 2026-12-22, neue Teile 2026-12-31.

| Bauteil | Typ | LCSC | Gehäuse | Lager | Klasse |
|---|---|---|---|---|---|
| Pufferkondensator 100 µF / 20 V, Polymer-Tantal | Panasonic POSCAP 20TQC100MD2 | C427756 | 7343-20 (7,3 × 4,3 × 1,9 mm) | 5 016 | Ext |
| Drossel 22 µH, 1,3 A | Sunlord SWPA4030S220MT | C83472 | 4 × 4 × 3 mm | 33 649 | Ext |
| Ladewiderstand 100 Ω 1 W | Uniroyal 25121WF1000T4E | C35218 | 2512 | 27 645 | Ext |
| Längstransistor NPN | Nexperia BC817-40,215 | C52801 | SOT-23 | 382 881 | Ext |
| Z-Diode 13 V | BZT52C13 | C173428 | SOD-123 | 70 396 | Ext |
| Schottky-Diode 1 A / 40 V (Entladung) | B5819W | C8598 | SOD-123 | 1,84 M | **Basic** |
| 10 k | 0603WAF1002T5E | C25804 | 0603 | 49 M | **Basic** |
| **10 k für R3 (Pflicht, Handlötung)** | 0805W8F1002T5E | C17414 | 0805 | 22 M | – |
| 100 nF X7R 50 V | CC0603KRX7R9BB104 | C14663 | 0603 | 33 M | **Basic** |

Zur Auswahl:

- **Kondensator:** 20TQC100MD2 statt 16TQC100MYF (Entscheidung 2026-12-31). VCAP kann ca. 13,5 V erreichen, beim 16-V-Typ wären bei 80 % nur 12,8 V zulässig.
  Kapazität, Grundfläche und Höhe (1,9 mm) sind gleich, der höhere ESR (100 statt 50 mΩ) spielt hier keine Rolle.
  Alternativen, beide mit gleicher Grundfläche, aber **2,8 mm statt 1,9 mm hoch** (Größe D3L):
  20TQC100MYF (C139578, 100 µF / 20 V, günstiger) und 25TQC68MYF (C147772, nur 68 µF / 25 V, also ca. 32 % weniger Überbrückungszeit).
- **Z-Diode:** BZT52C13 statt C15 (Entscheidung 2026-12-22): Reserve bei den POSCAPs und ACK schon ab ca. 15 V Gleisspannung ungestört, dafür ca. 25 % weniger Energie. Bleibt auch mit den 20-V-Kondensatoren.
- **Drossel:** Im Schaltplan steht Sunlord SWPA4030S220MT (C83472); die war bei LCSC am 2026-12-22 nicht abrufbar (JLCPCB: auf Lager).
  Im LCSC-Warenkorb deshalb der baugleiche Ersatz **Cjiang FNR4030S220MT (C167883)**: 22 µH, 1,2 A, 292 mΩ, 4 × 4 × 3 mm, 40 680 auf Lager.
  Flachere Option: **FNR4020S220MT (C167838)**, 4 × 4 × 2 mm, 0,87 A, 455 mΩ – senkt die Bauhöhe am Anschlussende von 5,2 auf 4,2 mm.
  Beide passen auf den Footprint (4 × 4 mm, zwei Pads wie SWPA); Anschlussmaße vor der Bestellung im Datenblatt gegenprüfen.

## Testablauf am Teststand

Voraussetzung: Teststand mit 18 V Eingang, Lok auf dem Rollenprüfstand bzw. dem Programmiergleis.

1. **Puffer allein prüfen (vor dem Einbau)**
   - Mit dem Multimeter: kein Kurzschluss zwischen VS–GND und VCAP–GND (Kondensatoren laden sich beim Messen langsam auf).
   - VS/GND an ein Labornetzteil anschließen, 16 V, Strombegrenzung 300 mA. Erwartet: VCAP 11,7–13,1 V (typ. ca. 12,3 V, gemessen am Pluspol von C2), der Ladestrom-Stoß klingt in < 0,5 s ab.
   - R3 prüfen: ca. 10 kΩ zwischen VCAP und GND, und VCAP darf nach 5 Minuten nicht weiter gestiegen sein ([Aufbau](docs/aufbau.md#4-prüfen-vor-dem-einbau)).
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
5. **Ergebnis** mit Decodertyp, Anzahl der Kondensatoren, Kapazität und Gleisspannung in `docs/messungen.md` eintragen.

Die Abschaltfunktion mit einstellbarer Dauer gehört in die Teststand-Firmware (privat, `tt-firmware`).

## Entscheidungen (2026-12-22)

- BZT52C13 statt BZT52C15; Variante a mit 4 Kondensatorplätzen (kürzbar), keine Variante b / Nachrüstpads.
- Lötpads 2 × 2 mm; unbestückt bestellen, handlötfreundliche Footprints, Rohplatinen als Panel.

## Entscheidungen (2026-12-31)

- C2–C5: Panasonic 20TQC100MD2 (100 µF / 20 V, C427756) statt 16TQC100MYF. D2 bleibt BZT52C13.
- Entladewiderstand R3 10 k ist Pflicht. Die Platinen Rev A sind bestellt, dort wird er von Hand nachgelötet.

## Offen

- Nach dem Aufbau: Überbrückungszeit und ACK am Teststand messen (`docs/messungen.md`).

## TODO nächste Platinen-Revision (Rev B)

- [ ] **Entladewiderstand R3 (10 kΩ, VCAP → GND) ins Layout aufnehmen**, auch in `tools/schaltung.py`. Unterseite bei der Begrenzungsstufe (unter L1/C2),
      damit er beim Kürzen auf 1 Kondensator erhalten bleibt. Danach `HANDTEILE` in `fertigung.py`, die R3-Zeichnung in `tools/bestueckungsplan.py`
      und den Handlöt-Schritt in `docs/aufbau.md` entfernen.
