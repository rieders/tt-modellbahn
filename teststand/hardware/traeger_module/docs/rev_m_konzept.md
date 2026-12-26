# Trägerplatine Rev M (Modulvariante) – Konzept

**Stand:** Phase 1 freigegeben am 2026-12-21. Phase 2 (Schaltplan, Layout, Fertigungsdaten) siehe [`../README.md`](../README.md).
Rev A ([`../traeger_tdisplay/`](../../traeger_tdisplay/README.md)) bleibt unverändert.

## Entscheidungen bei der Freigabe

Diese Punkte gehen dem Entwurf unten vor:

1. **Platine 100 × 72 mm**, Befestigungslöcher genau wie Rev A: (4|4), (96|4), (4|41,5), (96|68). Damit bleiben Pult-Gehäuse und Dome. Die Skizze unten zeigt noch den Entwurf mit 94 mm; die endgültige Platzierung steht in `tools/platine.py` (Tabelle `PLATZ`).
2. **Antenne:** nur kupferfrei auf beiden Lagen, keine Fräsung.
3. **Flash-Halterung TLED1–4** bleiben offen. GPIO10 bleibt für RailCom reserviert und ist nur als Testpunkt herausgeführt.
4. **Kein Qwiic.** Stattdessen eine Stiftleiste 1×4 mit 3,3 V, GND, SDA (44) und SCL (43).
5. **UPDI-VCC:** Lötbrücke JP1 ist standardmäßig **geschlossen**, der Wagendecoder in der Halterung wird also über VCC versorgt. Die Folgen sind im [Wagendecoder-README](../../../../wagendecoder/README.md) festgehalten.
6. **Bananenbuchsen** über Lötösen und Litze.
7. **Power-LED:** Low-Current 3 mm (2 mA), Vorwiderstand 6,8 kΩ.
8. **KY-040:** Stiftleiste 1×5 für Dupont-Kabel.
9. **INA219:** zwei Bohrungen Ø 2,7 mm für M2,5-Abstandsbolzen unter den hinteren Modullöchern.
10. DC-Buchse, XH-10 und Buchsenleisten sind noch nicht vorhanden und stehen deshalb in der Bestellliste ([`aufbau.md`](aufbau.md)). Sie lassen sich zusammen mit Rev A bestellen.

Übernommen:
- IRF4905 mit 15-V-Z-Diode
- Pull-down an EN, Pull-up an SW
- LM2596 auf 5,2 V einstellen
- PTC PFRA 160
- Lötösen statt Faston

**Pinlage Pololu geklärt:** Laut Pinout-Foto 0J11427 auf pololu.com liegt bei Draufsicht auf die Bauteilseite und dem VM/VIN-Ende hinten:
- links die Reihe VM, GND, EN, PH, PMODE, SLEEP, VREF
- rechts die Reihe VIN, GND, OUT1, OUT2, IMODE, FAULT, CS

**LM2596-Langlöcher (nach Review):** Pad 2,8 × 3,4 mm mit Langloch 1,4 × 2,2 mm in Querrichtung: quer ± 0,5 mm, längs ± 0,25 mm Spiel je Loch (Stiftdiagonale 0,9 mm). Ein Kreuzloch aus zwei überlagerten Pads hätte im DRC keinen Restring (0 mm).

**Nach Review ergänzt:** CS-Tiefpass R7 1 kΩ / C6 47 nF direkt am GPIO1; LM2596 und INA219 1,5 mm nach hinten, damit 2,6 mm zwischen LM2596-Modul und T-Display-Platine bleiben.

## Ziel

Der erprobte Steckbrett-Aufbau (Env `steckbrett_module`, Abschnitt „Steckbrett mit Modulen“ in
[`prototyp_tdisplay_s3.md`](../../../docs/prototyp_tdisplay_s3.md)) wird zu einer 2-Lagen-Platine:

- nur THT und Buchsenleisten, alles selbst bestückt
- JLCPCB liefert nur die Rohplatine: FR-4, 1,6 mm, 1 oz, HASL bleifrei
- **94 × 72 mm**

Die Module werden gesteckt. Nur das LM2596-Modul wird über vier Stifte eingelötet, weil seine
Lochabstände je nach Hersteller schwanken.

Die GPIO-Belegung ist dieselbe wie im Env `steckbrett_module`. Die Firmware braucht in Phase 4 nur ein
eigenes Env `pult_module` mit denselben Pins.

## Blockschaltbild

```
                                  V_IN 12–15 V
 DC 5,5/2,1 ─► F1 PTC 1,6 A ─► Q1 P-FET (Verpolschutz) ─┬──────────────┬──► LED Power (grün, 4,7 k)
   (J1)          PFRA 160        IRF4905, Z 15 V G–S    │              │
                                                        │              ▼
                                                        │        A2 INA219 VIN+ ─(Shunt 0,1 Ω)─ VIN− ──┐
                                                        │        (0x40, misst nur den Pololu-Zweig)    │
                                                        │                                              ▼
                                                        │                        C1 470 µF/25 V + 100 nF ─► A3 Pololu VIN
                                                        ▼                                                   DRV8876 #4037
                                              U1 LM2596 IN+ ─► OUT+ 5,0 V ─► D2 1N5819 ─► +5V_TD              │ OUT1 / OUT2
                                                                             C5 100 µF       │                ▼
                                                                                             │   GLEIS_A / GLEIS_B ─┬─► J2 Klemme RM 5,08
 ┌──────────────── T-Display S3 (Buchsenleisten 2 × 1×12) ───────────────┐   │                      ├─► Lötösen rot/schwarz
 │ P2-1 +5V ◄────────────────────────────────────────────────────────────────┘                      │   (Bananenbuchsen)
 │ P2-12 / P1-1 3V3 ──► +3V3: INA219 VCC, Pololu SLP, Pull-ups, KY-040 +, (UPDI-VCC über JP1)    └─► J3 XH-10 Pin 1/2
 │ GPIO12 ──► Pololu EN  (10 k Pull-down)        GPIO13 ──► Pololu PH                                   (Flash-Halterung)
 │ GPIO11 ◄── Pololu FLT (10 k Pull-up 3V3)      GPIO1  ◄── Pololu CS (2,5 V/A, Testpunkt)
 │ GPIO44/43 ═ I2C ═► INA219 SDA/SCL  ═► J6 Qwiic (optional)
 │ GPIO16/21/2 ◄── J5 KY-040 CLK/DT/SW (SW 10 k Pull-up)
 │ GPIO17 ──[4,7 k]──┬── UPDI ──► J4 PH-3, J3 XH-10 Pin 3
 │ GPIO18 ◄──────────┘
 └──────────────────────────────────────────────────────────────────────────┘
 Pololu: PMODE fest GND, SLP fest 3V3, IMODE und VREF offen, VM nur Testpunkt.
```

## Platzierung (Draufsicht)

![Platzierung](platzierung_rev_m.png)

Erzeugt von [`../tools/skizze.py`](../tools/skizze.py). Die Tabelle `TEILE` dient in Phase 2 als Platzierungsvorgabe.

- **Anordnung wie bei Rev A:**
  - Hinten (hohe Kante des Pults) liegen der Leistungsteil und die hohen Teile: DC-Buchse, Klemme, Elko, TO-220, INA219, Pololu und das LM2596-Modul (14 mm).
  - Vorn links sitzt das T-Display quer, USB-C an der linken Kante.
  - Vorn rechts liegen die Anschlüsse: Flash-Halterung (XH-10 an der rechten Kante), UPDI, KY-040, Testpunkte und die Power-LED.
- **Antenne:** Das Antennenende des T-Display liegt bei x ≈ 61,5. Im Bereich x 52–65,5, y 44–72 ist auf beiden Lagen kein Kupfer. Eine Ausfräsung wie bei Rev A ist nicht nötig (siehe offene Fragen).
- **Leistungspfad:** J1 → F1 → Q1 → INA219 → Pololu → J2 liegt an der Hinterkante, kurz und gerade, mit Leiterbahnen ≥ 1,5 mm (1 oz). Der Abzweig zum LM2596 ist 1,0 mm breit.
- **Befestigung:** 4 × M3, angeordnet wie bei Rev A: H1/H2 in den hinteren Ecken, H3 links hinter dem T-Display, H4 vorn rechts.
  Koordinaten (3,5|3,5), (90,5|3,5), (3,5|40,0), (90,5|68,5).
- **Höhen:** Das T-Display sitzt 8,5 mm über der Platine, wie bei Rev A. LM2596 (14 mm), Elko (16 mm) und Q1 stehend (ca. 19 mm) liegen hinten unter dem hohen Teil des Pults. Das wird in Phase 3 mit `pcb_mass.py` geprüft.

## Module: Maße und Quellen

| Modul | Platine | Anschlüsse | Quelle |
|---|---|---|---|
| **LilyGO T-Display S3** V1.2, Nicht-Touch | 61,05 × 25,51 mm, USB-C steht 3,5 mm über | 2 × 1×12, RM 2,54, Reihenabstand 22,86 mm, Pin 1 24,00 mm ab USB-Kante; Antenne ab y ≈ 52 mm frei | [`prototyp_tdisplay_s3.md`](../../../docs/prototyp_tdisplay_s3.md) (am Board nachgemessen), Footprint aus Rev A `lib/traeger.pretty/T-Display-S3_Buchsenleisten.kicad_mod` |
| **Pololu DRV8876 (QFN) #4037** | 15,2 × 17,8 mm (0,6″ × 0,7″), 1,02 mm dick, Bauteile 1,8 mm | 2 × 1×7, RM 2,54, **Reihenabstand 12,70 mm**, Pins 1,27 mm von allen Kanten, Bohrung Ø 1,02 mm; **keine Befestigungslöcher** | Pololu-Maßzeichnung „md41b“ (14.04.2022), [pololu.com/product/4037](https://www.pololu.com/product/4037) |
| **Adafruit INA219 #904** (STEMMA QT) | 25,4 × 20,32 mm (1,0″ × 0,8″), Eckradius 2,54 mm | 1×6 RM 2,54 an der Längskante, 2,54 mm von der Kante, x = 6,35 … 19,05 mm; 4 Löcher Ø 2,5 mm im Raster 20,32 × 15,24 mm (0,1″ von den Kanten); Schraubklemme an der gegenüberliegenden Kante (ungenutzt), STEMMA-QT-Buchsen links und rechts | Adafruit-Fab-Print, Eagle-Datei `Adafruit INA219 STEMMA QT.brd` ([GitHub](https://github.com/adafruit/Adafruit-INA219-Current-Sensor-PCB)) |
| **LM2596-Modul** | 43,2 × 21,1 mm, Bauhöhe 14 mm | 4 Ecklöcher; Footprint auf 39,75 × 17,5 mm, Langlöcher 1,2 × 2,2 mm in beiden Richtungen (± 0,5 mm), Bohrung 1,2 mm, Pads 2,4 × 3,2 mm | Vorgabe, aus D-SUN-Zeichnung 39,50 × 17,15 / GrabCAD 40,0 × 17,8 / eigene Messung 39,96 × 17,60 |

**Pinbelegung der Module** (Draufsicht auf die Trägerplatine)

- **T-Display:** mit dem Rev-A-Footprint abgeglichen. Deine Liste beginnt oben, also am Antennenende. Von USB her gezählt ist sie identisch mit der verbindlichen Tabelle.
  - P1: 3V3, GND, GND, NC, 16, 21, 17, 18, 44, 43, GND, GND
  - P2: 5V, GND, NC, NC, 13, 12, 11, 10, 3, 2, 1, 3V3
  - 5V liegt rechts unten (P2-1, USB-Seite).
- **Pololu:** Laut isometrischer Ansicht der Maßzeichnung hat die eine Reihe VIN, GND, OUT1, OUT2, IMODE, FLT, CS und die andere VM, GND, EN, PH, PMODE, SLP, VREF.
  VIN und VM liegen am selben Ende. Das passt zu deiner Angabe vom Steckbrett.
  Den Footprint lege ich nach der Zeichnung an. Am Modul prüfe ich vor dem Layout noch einmal, auf welcher Seite VIN und VM liegen.
- **INA219:** Der Aufdruck von links lautet VIN, GND, SCL, SDA, VIN−, VIN+ (Blick auf die Bauteilseite, Leiste unten). Deine Reihenfolge ist dieselbe, von rechts gelesen. Der Pin heißt auf dem Modul „VIN“ (3–5 V), nicht VCC.
- **LM2596:** Beschriftung wie der Modulaufdruck: IN links, OUT rechts, + oben.

## Schaltung – Festlegungen und Begründungen

### Verpolschutz: P-MOSFET IRF4905 statt Schottky SB540

| | SB540 (Schottky) | IRF4905 (P-FET, R_DS(on) 20 mΩ) |
|---|---|---|
| Spannungsverlust bei 1,5 A | ca. 0,45 V | 0,03 V |
| Verlustleistung bei 1,5 A | ca. 0,7 W (DO-201, warm) | 0,05 W, kein Kühlkörper |
| Teile | 1 | 3 (FET, 10 k Gate → GND, Z-Diode 15 V Gate–Source) |
| Reichelt | SB 540, 0,16 € | IRF 4905 1,12 € + ZF 15 0,03 € + 10 k 0,07 € |

**Entscheidung: P-MOSFET.**

- **Mehr Spannung für den Analogbetrieb:** An einem 12-V-Netzteil bleiben mit der Schottky-Diode nur noch ca. 11,5 V (dazu der Spannungsabfall am PTC). Die Standard-Maximalspannung von 12 V wäre damit nicht erreichbar.
- **Weniger Wärme im Gehäuse.**
- **Erprobt:** Rev A arbeitet mit derselben Schaltung.

Die Z-Diode begrenzt U_GS auf 15 V, der IRF4905 verträgt ±20 V. So bleibt der Schutz auch bei einem 18-V-Netzteil und bei Spannungsspitzen erhalten.
Q1 steht senkrecht (TO-220). Ist das im Pult zu hoch, wird er liegend montiert (Footprint mit Bohrung für die Lasche, entscheidet Phase 3).

### Versorgung

- **F1 PTC:** Auf 1,5 A Haltestrom gibt es bei Reichelt nichts. Ich nehme **PFRA 160** (Haltestrom 1,6 A, Auslösestrom 3,2 A, 30 V).
  - PFRA 135 (1,35 A) könnte bei 1,1 A Gleisstrom plus Logik im warmen Gehäuse zu früh auslösen.
  - Den Kurzschlussschutz übernehmen DRV8876 und Firmware. F1 schützt vor Fehlern im Eingangsteil (Elko, LM2596, Verdrahtung).
- **INA219 nur im Pololu-Zweig:** Der LM2596 hängt vor dem INA219. Der INA219 misst also wie am Steckbrett den Strom der Endstufe samt Eigenverbrauch des Pololu. Firmware und Doku stimmen damit weiter.
- **C1:** Elko 470 µF/25 V low ESR, Panasonic FM-A, 10 × 16 mm, plus 100 nF direkt an Pololu VIN/GND. Bei 15 V hat er genug Reserve.
- **5 V für das T-Display:**
  - LM2596 OUT+ geht über D2 (1N5819) an P2-1, dazu C5 100 µF/16 V.
  - D2 verhindert, dass ein USB-Kabel am T-Display den LM2596-Ausgang rückwärts speist.
  - Der Spannungsabfall an D2 beträgt bei ca. 150–300 mA etwa 0,3–0,35 V. **Empfehlung: den LM2596 vor dem ersten Einstecken auf 5,2 V einstellen.** Dann kommen am Pin ca. 4,9 V an.
- **3,3 V:** vom T-Display, wie am Steckbrett. Belastet wird er nur mit wenigen mA: INA219 ca. 1 mA, Pull-ups, KY-040, SLP.
  Anders als Rev A gibt es keinen eigenen LDO, weil keine Logik auf der Platine sitzt.
- **Power-LED:** 3 mm grün an V_IN über 4,7 kΩ, ca. 2,7 mA bei 15 V. Sie zeigt das Netzteil an, auch wenn das T-Display nur über USB läuft.

### Endstufe und Messung

Wie am Steckbrett, mit drei kleinen Ergänzungen:

- **R4 10 kΩ Pull-down an EN:** Beim Reset und während des Flashens ist GPIO12 hochohmig. Der DRV8876 hat zwar selbst Pull-downs, ein externer Widerstand macht den Zustand „aus“ aber störsicher.
- **R3 10 kΩ Pull-up an FLT** nach 3,3 V, wie vorgegeben.
- **CS direkt an GPIO1:** kein zusätzlicher Filter, die Firmware mittelt selbst. Die ACK-Erkennung braucht Millisekunden-Auflösung.

Außerdem:

- SLP liegt fest an 3,3 V, PMODE fest an GND. IMODE und VREF bleiben offen, auf dem Modul gilt dann: IMODE 20 kΩ, VREF = SLP, ITRIP ≈ 1,3 A.
- VM kommt nur auf einen Testpunkt.

### Gleis

- GLEIS_A = OUT1, GLEIS_B = OUT2. Beide gehen parallel an:
  - J2: Schraubklemme RM 5,08, 2-polig
  - zwei Lötösen (rot = OUT1, schwarz = OUT2) mit Litze zu den 4-mm-Bananenbuchsen im Gehäuse
  - J3: XH-10, Pin 1/2 (Flash-Halterung)
- **Keine Faston-Lösung:** Reichelt führt keine 6,3-mm-Flachstecker zum Einlöten in die Platine. Ich sehe deshalb Lötösen vor (RLP, Loch 1,5 mm).
  Ein Faston-Footprint ginge auch, die Stecker kämen dann aber von einem anderen Händler. Siehe offene Fragen.
- **Ohne Relais:** Es gibt kein Programmiergleis-Relais mehr. Klemme, Bananenbuchsen und Flash-Halterung liegen immer gemeinsam am Gleisausgang.
  Das Programmiergleis ist dasselbe Gleis, nur mit Stromgrenze 250 mA in der Firmware. Diese Grenze ist **reine Software**, die Hardware begrenzt erst bei ca. 1,3 A.
- Leistungspfad mit Leiterbahnen ≥ 1,5 mm.

### Anschlüsse aus Rev A

| Bez. | Stecker | Belegung |
|---|---|---|
| J3 | JST-XH-10, 90°, rechte Kante | 1 Gleis A, 2 Gleis B, 3 UPDI, 4 GND, 5 VCC (über JP1), 6–9 TLED1–4, 10 LED-Masse (GND); wie Rev A und [`flash-halterung/README.md`](../../../../flash-halterung/README.md) |
| J4 | JST-PH-3, 90° | 1 UPDI, 2 GND, 3 VCC (über JP1) |
| JP1 | Lötbrücke | UPDI-VCC an 3,3 V. Standard **offen**, VCC ist dann nur Messleitung. Rev A schaltet VCC per Expander, Rev M hat keinen. |
| R5 | 4,7 kΩ | GPIO17 (UART2 TX) → UPDI; GPIO18 (RX) direkt an UPDI |
| J5 | Stiftleiste 1×5, gerade | Reihenfolge wie am KY-040-Modul: CLK (16), DT (21), SW (2), + (3V3), GND. Damit passt ein Dupont-Kabel 1:1. R6 10 kΩ Pull-up an SW, CLK/DT haben ihre Pull-ups auf dem KY-040. |
| J6 | Qwiic JST-SH-4 (3V3, GND, SDA 44, SCL 43) | **optional**, siehe offene Fragen |
| – | Lichttest-Taster F0/F1 | Rev A liest sie über den TCA9555 (P14/P15). Den gibt es in Rev M nicht, und freie GPIOs reichen nicht. **Entfällt.** |

**Testpunkte (Lötösen):** V_IN, 5 V (hinter D2), 3V3, GND (2×), Gleis A, Gleis B (über die Bananen-Lötösen), CS, VM.

### Pinbelegung T-Display (Rev M)

| GPIO | Leiste | Signal | Beschaltung |
|---|---|---|---|
| 1 | P2-11 | CS | Pololu CS, Testpunkt |
| 2 | P2-10 | ENC_SW | J5, 10 k Pull-up |
| 3 | P2-9 | Reserve | nur Testpad (Strapping-Pin) |
| 10 | P2-8 | Reserve | Testpad (in Rev A RailCom) |
| 11 | P2-7 | nFAULT | Pololu FLT, 10 k Pull-up |
| 12 | P2-6 | DCC_EN | Pololu EN, 10 k Pull-down |
| 13 | P2-5 | DCC_PH | Pololu PH |
| 16 / 21 | P1-5 / P1-6 | ENC_A / ENC_B | J5 |
| 17 / 18 | P1-7 / P1-8 | UPDI_TX / UPDI_RX | R5 4,7 k / direkt |
| 43 / 44 | P1-10 / P1-9 | SCL / SDA | INA219, J6 (Pull-ups auf dem INA219-Modul, 10 k) |
| 5V | P2-1 | +5V_TD | D2 |
| 3V3 | P1-1, P2-12 | +3V3 | Versorgung der Kleinteile |

## Stückliste THT (Reichelt)

Preise brutto inkl. 19 % MwSt., Einzelstück, abgefragt am **2026-12-21** auf reichelt.de. „ungeprüft“ heißt: Bezeichnung oder Preis nicht abgefragt.

| Pos. | Teil | Menge | Reichelt-Bez. | €/Stk | € | Bemerkung |
|---|---|---|---|---|---|---|
| F1 | PTC rückstellend 1,6 A / 30 V, radial | 1 | PFRA 160 | 0,45 | 0,45 | |
| Q1 | P-MOSFET −55 V −74 A, TO-220 | 1 | IRF 4905 | 1,12 | 1,12 | |
| D1 | Z-Diode 15 V 0,5 W | 1 | ZF 15 | 0,03 | 0,03 | |
| D2 | Schottky 40 V 1 A, DO-41 | 1 | 1N 5819 | 0,05 | 0,05 | |
| C1 | Elko 470 µF 25 V, low ESR, 10 × 16, RM 5 | 1 | FM-A 470U 25A | 0,55 | 0,55 | günstiger: RD1E477M1012M128 (0,14 €, 10 × 12,5) |
| C2–C4 | Kerko 100 nF, RM 5 | 3 | KERKO 100N | 0,04 | 0,12 | Pololu VIN, 5 V, 3V3 |
| C5 | Elko 100 µF 16 V, 105 °C, RM 2,5 | 1 | GA-A 100U 16 | 0,47 | 0,47 | 16 V statt 10 V, mehr Reserve |
| R1, R3, R4, R6 | Metallschicht 10 kΩ, 0207 | 4 | METALL 10,0K | 0,07 | 0,28 | |
| R2, R5 | Metallschicht 4,7 kΩ, 0207 | 2 | METALL 4,70K | ca. 0,07 | 0,14 | ungeprüft |
| LED1 | LED 3 mm grün | 1 | LED 3MM GN | 0,07 | 0,07 | **zurzeit ausverkauft**, Ersatz siehe offene Fragen |
| – | Buchsenleiste 1×12, RM 2,54, gerade | 2 | BKL 10120951 | 0,93 | 1,86 | T-Display; Höhe 8,5 mm am Teil prüfen |
| – | Buchsenleiste 1×7, RM 2,54 | 2 | FIS MK 01 7G | 1,30 | 2,60 | Pololu; Bauform (gerade) auf der Seite nicht angegeben |
| – | Buchsenleiste 1×6, RM 2,54, gerade | 1 | BKL 10120948 | 0,47 | 0,47 | INA219 |
| J2 | Anschlussklemme 2-pol, RM 5,08 | 1 | AKL 101-02 | 0,26 | 0,26 | lieferbar ab 19.1.2027 |
| J4 | JST PH 3-pol, 90° | 1 | JST PH3P ST90 | 0,24 | 0,24 | |
| J5 + U1 | Stiftleiste 1×40, RM 2,54 (5 Stifte KY-040, 4 Einzelstifte LM2596) | 1 | SL 1X40G 2,54 | ca. 0,20 | 0,20 | ungeprüft |
| TP | Lötösen für Printmontage, 100er-Pack | 1 | RLP 100 | 1,94 | 1,94 | Testpunkte und Bananen-Litzen |
| – | Bananenbuchse 4 mm, rot / schwarz | 2 | BB 4 RT, BB 4 SW | 0,50 | 1,00 | Gehäuse |
| U1 | LM2596-Modul | 1 | DEBO DCDC DOWN 1 | 2,80 | 2,80 | Maße mit dem Footprint vergleichen (Langlöcher fangen ± 0,5 mm ab) |
| | **Summe Reichelt** | | | | **≈ 14,65 €** | zzgl. Versand |

**Nicht bei Reichelt** (es gab keinen Treffer):

| Teil | Bezugsquelle | ca. |
|---|---|---|
| J1 DC-Buchse 5,5/2,1 für Printmontage (DC-005, Footprint aus Rev A) | LCSC C84007 (DC-005C-20A) oder AliExpress; Reichelt hat nur Einbaubuchsen (HEBL 21) | 0,30 € |
| J3 JST-XH-10, 90° (S10B-XH-A) | LCSC C491718, wie Rev A. Reichelt führt XH-10 nur gerade (JST XH10P ST, 0,28 €). **Ersetzt (2026-12-26):** Molex Mini-SPOX 22-05-7105, Reichelt MOLEX 22057105, gleiches Lochbild. | 0,49 € |
| J6 Qwiic JST-SH-4 (SMD) | LCSC C160404, nur falls bestückt | 0,25 € |

**Schon vorhanden** (laut Rev-A-Stückliste): T-Display, Pololu, INA219, KY-040, Netzteil MW GST25E15 (15 V / 1,66 A), Einschmelzmuttern, M3-Schrauben.

## Kosten JLCPCB (nur Rohplatine)

| Posten | Annahme | ca. |
|---|---|---|
| 5 Platinen 94 × 72 mm, 2 Lagen, 1,6 mm, 1 oz, grün | Sonderpreis bis 100 × 100 mm | 2 $ |
| Aufpreis HASL bleifrei | seit Juli 2026 ist OSP Standard, Aufpreis laut Rechner | 0–2 $ |
| Langlöcher (LM2596) | durchkontaktierte Langlöcher, nach meinem Stand ohne Aufpreis | 0 $ |
| Versand | Global Standard Direct bis DHL Express | 8–25 $ |
| Einfuhrumsatzsteuer 19 % | wird bei EU-Lieferung schon beim Bezahlen erhoben | 2–5 $ |
| **Gesamt** | | **≈ 12–30 € (meist ca. 15 €)** |

Rev A hatte für die Rohplatine ca. 15 € geschätzt (10–25 €). Verbindlich ist der Rechner auf jlcpcb.com.

**Gesamtkosten Rev M:** ca. 15 € Platinen, ca. 15 € Reichelt plus Versand, ca. 1 € LCSC-Kleinteile. Mit Versand sind das **ca. 40 €**, die Module nicht mitgerechnet.

## Offene Fragen

1. **Platinengröße und Befestigung:** 94 × 72 mm mit den Löchern wie oben. Oder genau Rev A (100 × 72 mm, H1–H4 an denselben Stellen)? Dann bleiben die Dome im Pult gleich, die Platine ist aber 6 mm breiter.
2. **Antenne:** Reicht die kupferfreie Zone, oder soll wie bei Rev A ausgefräst werden? Mein Vorschlag ist, nicht zu fräsen: Unter der Antenne liegen keine Bauteile, und das ist einfacher.
3. **Flash-Halterung TLED1–4 (J3 Pin 6–9):** Ohne Expander gibt es keine Treiber dafür. Mein Vorschlag: Die Pins bleiben offen und bekommen Lötpads. Bei Bedarf kommt später ein I2C-Expander über Qwiic dazu. Alternativ TLED1 an GPIO10.
4. **Qwiic J6:** JST-SH gibt es nur als SMD (1 mm Raster, von Hand lötbar). Der T-Display hat auf der Rückseite schon denselben Stecker (G/3V/43/44). Vorschlag: **J6 weglassen**, oder als Ersatz eine Stiftleiste 1×4.
5. **UPDI-VCC (JP1):** Standard offen, also nur Messleitung. Oder soll die Brücke 3,3 V fest auf UPDI-VCC legen, damit ein Wagendecoder auf der Flash-Halterung ohne Gleisspannung geflasht werden kann?
6. **Bananenbuchsen:** Lötösen und Litze (Reichelt) oder Faston-6,3-Flachstecker zum Einlöten (nicht bei Reichelt, z. B. Keystone 1287 von Mouser/LCSC)?
7. **Power-LED:** LED 3MM GN ist ausverkauft. Ersatz: eine andere grüne 3-mm-LED oder eine 2-mA-Low-Current-LED (Vorwiderstand dann 6,8 kΩ)?
8. **KY-040:** 1×5-Stiftleiste mit Dupont-Kabel, wie vorgeschlagen, oder JST-XH-5 mit gecrimptem Kabel (verriegelt, sicherer im Gehäuse)?
9. **INA219 abstützen:** Das Modul steckt nur in einer Buchsenleiste und kann kippeln. Soll ein Bohrloch Ø 2,7 mm für einen M2,5-Abstandsbolzen unter den beiden hinteren Modullöchern dazu (ca. 11 mm hoch, Nylon)?
10. **Q1 stehend oder liegend:** Entscheide ich in Phase 3 mit der Gehäusehöhe. Der Footprint bekommt die Lochreihe für beide Varianten.
11. **Bestand aus Rev A:** Sind DC-Buchse, XH-10 90° und Buchsenleisten aus der Rev-A-Bestellung schon da? Dann fallen sie aus der Liste.

## Quellen

- Pololu DRV8876 (QFN) Carrier, Maßzeichnung md41b: https://www.pololu.com/product/4037 → Resources → „Dimension diagram (PDF)“ (https://www.pololu.com/file/0J1879/drv8876-qfn-single-brushed-dc-motor-driver-carrier-dimensions.pdf)
- Adafruit INA219 #904: https://www.adafruit.com/product/904, Fab-Print im Learn Guide https://learn.adafruit.com/adafruit-ina219-current-sensor-breakout/downloads, Eagle-Datei https://github.com/adafruit/Adafruit-INA219-Current-Sensor-PCB
- Reichelt-Artikel: Suche auf reichelt.de am 2026-12-21 (z. B. IRF 4905 https://www.reichelt.de/de/de/shop/produkt/mosfet_p-ch_-55v_-74a_0_02r_to-220ab-41606, PFRA 160 https://www.reichelt.de/de/de/shop/produkt/rueckstellende_sicherungen_max_40a-30v_8_0s-35213, DEBO DCDC DOWN 1 https://www.reichelt.de/de/de/shop/produkt/entwicklerboards_-_spannungsregler_dc_dc-wandler_lm2596-282577)
- T-Display S3: [`prototyp_tdisplay_s3.md`](../../../docs/prototyp_tdisplay_s3.md)
