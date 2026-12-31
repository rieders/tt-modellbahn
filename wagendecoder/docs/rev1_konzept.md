# Wagendecoder Rev 1 – Konzept (Phase 1)

**Stand:** 2026-12-21, Entwurf zur Freigabe. Die Bauteile wurden über die JLCPCB-Teile-API abgefragt (Lager, Basic/Extended, Preis für 1 Stück in USD).

Ziel: Funktionsdecoder für TT-Personenwagen mit flackerfreier Innenbeleuchtung und Schlusslicht.
- DCC über NmraDcc, Standardadresse 9001 (lange Adresse).
- Programmierung per UPDI (Flash-Halterung am Teststand) und per DCC (Service Mode und POM).
- RailCom erst ab Rev 2.

Bindend sind die Festlegungen in [`../README.md`](../README.md):
- 3,3 V bei höchstens 10 MHz.
- Das VCC-Testpad liegt an der 3,3-V-Schiene.
- Rückspeisung in den Regler muss möglich sein.
- Beim Flashen über VCC fließen höchstens ca. 50 mA.

Ebenso bindend ist [`../hardware/wagendecoder_mass.scad`](../hardware/wagendecoder_mass.scad).

## Blockschaltbild

```
 Gleis A ●──┬──────────────────────────┐
            │  DCC-Abgriff              │
            │  R 33 k ─┬─► PA6 (DCC, Interrupt)
            │          R 10 k → GND     │
            │                           ▼
            │                 ┌───────────────────┐
 Gleis B ●──┼────────────────►│ Brückengleichrichter│  4 × B5819WS
            │                 └─────────┬─────────┘
            │                           │ VR (gleichgerichtet, 10–20 V)
            │      ┌────────────────────┼───────────────┬────────────────┬──────────────┐
            │      │                    │               │                │              │
            │  Puffer-Pads         HT7533-1 (LDO)   ACK-Last         LED-Plus „V+“   R 100 k/10 k
            │  VS / GND            3,3 V, 30 V      150 Ω + AO3400A  (Lötpad)        → PA1 (ADC, U-Messung)
            │  (Lokpuffer-Platine       │               │ ◄─ PA7
            │   oder Begrenzer +        ▼
            │   Kondensator)     B5819WS (Rückspeiseschutz)
            │                           │ 3V3 (≈ 3,0 V)
            │                   ┌───────┴────────┐
            │                   │  ATtiny1616    │◄── UPDI-Pad ── 4,7 k ── PA0
            │                   │  VQFN-20 3×3   │◄── VCC-Pad (3,3 V vom Teststand)
            │                   └─┬──┬──┬──┬─────┘
            │                    PB0 PB1 PA3 PA4  (TCA0, PWM)
            │                     │  │  │  │   je AO3400A Low-Side, 100 k Gate→GND
            │                    A1 A2 A3 A4  (Lötpads, gegen V+)
            │                Innen SL-l SL-r Res.
```

GND ist der Minuspol des Gleichrichters. Die LED-Vorwiderstände sitzen extern, wie gefordert.

## Bauteilwahl

| Funktion | Teil | Gehäuse | LCSC | Klasse | Lager | Preis | Begründung |
|---|---|---|---|---|---|---|---|
| MCU | ATtiny1616-MNR | VQFN-20 3 × 3 | C507118 | Ext | 5 765 | 1,24 | SOIC-20 ist mit Anschlüssen 10,3 mm breit und passt nicht auf 8 mm. Damit ist VQFN gesetzt. |
| LDO 3,3 V | HT7533-1 | SOT-89-3 | C14289 | **Basic** | 228 351 | 0,13 | 30 V Eingang, 100 mA, Ruhestrom 2,5 µA, Höhe 1,5 mm |
| Rückspeiseschutz | B5819WS | SOD-323 | C64886 | Ext/**pref** | 348 240 | 0,024 | Schottky in Reihe zum LDO-Ausgang (siehe unten) |
| Gleichrichter | 4 × B5819WS | SOD-323 | C64886 | Ext/**pref** | | 4 × 0,024 | 1 A / 40 V. Kleiner als B5819W (SOD-123), siehe Frage 3 |
| Ausgänge A1–A4 | 4 × AO3400A | SOT-23 | C20917 | **Basic** | 1,35 M | 4 × 0,078 | 30 V. U_GS(th) 1,45 V, 48 mΩ bei 2,5 V, bei 3,0 V Gate also sicher durchgesteuert |
| ACK-Schalter | AO3400A | SOT-23 | C20917 | **Basic** | | 0,078 | wie oben |
| ACK-Last | 150 Ω 1 % 0,25 W | 1206 | C17917 | Ext | 184 079 | 0,005 | siehe Rechnung. 180 Ω (C17924) wäre „pref“ ohne Zusatzgebühr, ist aber bei 12 V knapp. |
| LDO-Eingang | 1 µF 50 V X5R | 0603 | C15849 | **Basic** | 12 M | 0,009 | |
| LDO-Ausgang | 10 µF 10 V X5R | 0603 | C19702 | **Basic** | 8 M | 0,014 | |
| Abblockkondensator MCU | 100 nF 16 V | 0402 | C1525 | **Basic** | 28 M | 0,002 | |
| DCC-Teiler | 33 k / 10 k | 0402 | C25779 / C25744 | **Basic** | | | |
| U-Messung | 100 k / 10 k | 0402 | C25741 / C25744 | **Basic** | | | VR bis 20 V → 1,8 V am ADC |
| Gate-Pulldown | 5 × 100 k | 0402 | C25741 | **Basic** | | | Ausgänge und ACK bleiben aus, bis die Firmware läuft (Flashen über VCC) |
| UPDI-Serienwiderstand | 4,7 k | 0402 | C25900 | **Basic** | | | wie Teststand |

**Nicht** auf der Platine (Begründung unter „Puffer“): POSCAP 20TQC100MD2, Drossel SWPA4030, 100 Ω / 1 W, BC817-40, BZT52C15. Diese Teile kommen aus der Lokpuffer-Liste.

Extended-Teile mit Ladegebühr (je ca. 3 USD pro Auftrag): **nur der ATtiny1616 und der 150-Ω-Widerstand.**

### 3,3-V-Regler

| Kandidat | U_IN max | Ruhestrom | Urteil |
|---|---|---|---|
| **HT7533-1** (SOT-89) | 30 V | 2,5 µA | **gewählt:** Basic, billig, 1,5 mm hoch, genug Reserve über 20 V |
| HT7533-1 (SOT-23-5, C135539) | 30 V | 2,5 µA | Ext, kleiner, nur 3 010 Stück auf Lager. Ausweichteil, falls der Platz nicht reicht |
| TPS70933 (SOT-23-5, C89347) | 30 V | 1,4 µA | Ext, 0,33 USD. Technisch gut, bringt hier aber nichts zusätzlich |
| MCP1703A | **16 V** | 2 µA | scheidet aus: Eingang zu niedrig (Gleis bis 20 V) |
| XC6206 | 6 V | | scheidet aus |

**Rückspeisung über das VCC-Pad:** HT7533 und TPS709 nennen keinen Rückstromschutz. Bei einem CMOS-LDO würde Strom aus der Halterung über die Body-Diode in VR fließen. Er würde den Eingangskondensator und eine angeschlossene Pufferstufe laden und das 50-mA-Budget des T-Display überschreiten.

Deshalb sitzt eine **B5819WS in Reihe zum LDO-Ausgang**, wie in der README vorgesehen:
- Die MCU läuft mit ca. 3,0–3,05 V (Spannungsfall ca. 0,25–0,3 V bei 5 mA).
- 10 MHz brauchen nach dem Datenblatt ≥ 2,7 V. Das ist erfüllt.
- Mit Strom von außen über VCC liegen 3,3 V an der MCU. UPDI ist in beiden Fällen ohne Pegelwandler kompatibel.

## Puffer: auf der Platine oder extern?

| | Puffer auf der Platine (1 × POSCAP + Begrenzer) | **Extern über Pads VS/GND (empfohlen)** |
|---|---|---|
| Höhe | POSCAP 1,9 mm (D2-Gehäuse) > 1,8 mm Bauteilzone, Drossel 3 mm | nur flache Teile, ≤ 1,5 mm |
| Fläche | +ca. 70 mm² (POSCAP 32 mm², 2512 25 mm², BC817, Z-Diode, Diode, R, C). Passt nicht in 50 × 8 mm zusätzlich zu Logik und Ausgängen. | nur 2 Lötpads |
| Kapazität | 100 µF: mit 100 mA Licht ca. 7–10 ms. Für flackerfreies Licht zu wenig. | frei wählbar. Lokpuffer Variante a: 200–400 µF. Variante b: Elko 470–2200 µF. |
| Teile | 6 zusätzliche Extended-Teile | – |

**Vorschlag:**
- Der Wagendecoder bekommt **zwei Lötpads VS (= VR) und GND** und keine eigene Pufferstufe.
- Gepuffert wird mit der **Lokpuffer-Platine**: schmal, 6,5 mm, mit Begrenzung auf ≤ 15 V, Ladestrombegrenzung und Entladediode. Sie wird gleich angeschlossen wie an einen D&H-Decoder.
- Damit sind die gemeinsamen Teile **dieselbe Platine**. Beide Platinen können in einen gemeinsamen JLCPCB-Auftrag.
- Im Wagen findet sich unter dem Dach oder im Boden meist mehr Platz als auf dem Decoder.

Folgen für die Schaltung:
- LDO, ACK-Last und LED-Plus hängen an VR. Bei einer Unterbrechung speist der Puffer VR über seine Entladediode.
- Die Gleichrichterdioden sperren zum Gleis. Die ACK-Last zieht ihren Strom vom Gleis, der Puffer hält sich dabei heraus (siehe Lokpuffer-README).
- Zusätzlich misst die Firmware VR über den ADC (100 k / 10 k). Fällt VR, dimmt sie das Innenlicht kurz ab. So reicht die Pufferzeit länger, und das Licht flackert nicht, es wird nur kurz etwas dunkler.

## Platzierungsskizze (50 × 8 mm, Draufsicht Oberseite)

```
 x [mm]  0    3      6         15                                     43    47  50
         ┌──────────────────────────────────────────────────────────────────────┐ 8
         │ ○  │ GlA  VS  GND │ Brücke  LDO  B5819  │ ATtiny │ 4 × AO3400A │ V+ A1 │
         │    │ Lötpads oben │ 4×SOD-323 SOT-89   │ VQFN   │ + ACK-FET   │ A2 A3 │ ○
         │ ○  │ (flach)      │ C 1µ/10µ  ACK 150Ω │ R/C 0402│ 100 k       │ A4 GlB│
         └──────────────────────────────────────────────────────────────────────┘ 0
 Unterseite: Passloch 2,5 │ Gleis A 5,5 │ UPDI 8,5 / GND 11,04 / VCC 13,58 │ … │ Gleis B 44,5 │ Passloch 47,5
```

- **Unterseite:** Testpads und Passlöcher bleiben wie in der Maßdatei. Die Flash-Halterung passt also ohne Änderung.
- **Oberseite, Enden (0–15 und 43–50 mm):** nur flache Lötpads für Litzen. Dort drückt der Deckel der Halterung gegen die Pogo-Pins.
- **Bauteilzone 15–43 mm** (bisher 16–42): Schätzung ca. 190 mm² Bauteilfläche mit Courtyard auf 28 × 7,4 mm = 207 mm².
  - Das ist **knapp**. Dicht gepackt auf 2 Lagen sollte es gehen, aber erst das Layout bestätigt es.
  - Reserve: der LDO im SOT-23-5 spart ca. 10 mm², das Zusammenfassen der Gate-Pulldowns ebenfalls etwas.
- Die Ausgangs-Lötpads sind ca. 1,5 × 1,8 mm groß, in 2 Reihen am rechten Ende.

## Pinbelegung (Vorschlag, in Phase 2 gegen das megaTinyCore-Pinout prüfen)

| Pin | Funktion | Begründung |
|---|---|---|
| PA0 | UPDI | fest |
| PA6 | DCC-Eingang | voll asynchroner Pin, Interrupt auf beide Flanken |
| PB0, PB1, PA3, PA4 | A1–A4 PWM | TCA0 im Split-Modus (WO0, WO1, WO3, WO4). TCD0 bleibt für millis(). |
| PA7 | ACK | |
| PA1 | U-Messung VR (AIN1) | |
| PB2 / PB3 | frei für RailCom (USART0 TX/RX), Rev 2 | |
| PA2, PA5, PB4, PB5, PC0–PC3 | frei | |

## DCC-Eingang

- Teiler **33 k / 10 k** von Gleis A gegen GND.
  - Gleis A positiv: 12 V → 2,8 V, 20 V → begrenzt durch die interne Klemmdiode.
  - Gleis A negativ: ca. −0,4 V (untere Brückendiode).
- Schaltschwelle V_IH = 0,7 × 3,0 V = 2,1 V. Sie wird ab ca. 9 V Gleisspannung sicher erreicht.
- Klemmstrom bei 20 V: (20 − 3,3) / 33 k ≈ 0,5 mA. Das liegt unter der Grenze von ca. 1 mA, die Microchip für Klemmströme angibt; vor der Freigabe des Schaltplans prüfe ich das im Datenblatt nach.
- Eine externe Klemmdiode (BAT54S) spare ich aus Platzgründen. Siehe Frage 4.

## ACK (Service Mode)

ACK-Last ist **150 Ω an VR** (VR = Gleis − 0,8 V), geschaltet mit AO3400A:

| Gleis | VR | I_ACK | Pulsleistung (6 ms) |
|---|---|---|---|
| 12 V | 11,2 V | 75 mA | 0,84 W / 5 mJ |
| 15 V | 14,2 V | 95 mA | 1,34 W / 8 mJ |
| 18 V | 17,2 V | 115 mA | 2,0 W / 12 mJ |

- Die ACK-Schwelle des Teststands liegt bei 60 mA. Mit 180 Ω wären es bei 12 V nur 62 mA, das ist zu knapp.
- 1206 mit 0,25 W: Einzelpulse von 6 ms sind laut üblicher Impulsbelastbarkeit unkritisch.
- Beim Bit-Lesen kommt etwa alle 50–70 ms ein ACK. Das ergibt im Mittel ≤ 0,2 W bei 18 V. Die Firmware hält die Pulsdauer auf 6 ms und keine Wiederholungen ohne Anforderung.
- Der Programmiergleis-Strom bleibt mit Decoder (ca. 5 mA) unter den 250 mA des Teststands.

## Strom- und Wärmebilanz (Gleis 15 V, VR ≈ 14,2 V)

| Verbraucher | Strom | Verlust auf der Platine |
|---|---|---|
| ATtiny1616, 10 MHz, 3,0 V aktiv | ca. 3–4 mA | – |
| LDO HT7533 (Ruhestrom 2,5 µA) | – | (14,2 − 3,3) V × 4 mA ≈ **45 mW**; bei 20 V Gleis ≈ 65 mW |
| DCC-Teiler, U-Messung | ca. 0,3 + 0,13 mA | < 5 mW |
| A1 Innenlicht | ≤ 100 mA | AO3400A: 0,1² × 0,05 Ω = 0,5 mW (die Wärme entsteht in den externen Vorwiderständen) |
| A2/A3 Schlusslicht | je ca. 5–10 mA | vernachlässigbar |
| A4 Reserve | ≤ 100 mA | 0,5 mW |
| Gleichrichter (2 Dioden leiten) | Summe ≤ 220 mA | 2 × 0,4 V × 0,22 A ≈ **180 mW**, also 90 mW je SOD-323 (Nenn-Verlustleistung typ. 200–400 mW) |
| ACK | 95 mA für 6 ms | siehe oben |

- **Summe Dauerbetrieb:** ca. 0,23 W bei Volllast, sonst unter 0,1 W.
- Der SOT-89-LDO (ca. 150–200 K/W auf kleiner Platine) erwärmt sich um ca. 10 K.
- Grenze für die Summe aller Ausgänge: **200 mA**, wegen der Gleichrichter-Erwärmung. Das trägt die Firmware nicht ab, es steht als Hinweis in der Doku.

## Fertigung und Kosten bei JLCPCB

**Panel nötig:** Die bestückte Platine muss bei „Economic PCBA“ mindestens 10 × 10 mm groß sein; Standard-PCBA verlangt 70 × 70 mm. Die Platine ist 8 mm breit und unterschreitet das. Vorschlag:
- Eigenes Panel aus **6 × 1** Platinen untereinander, Abstand 2 mm mit Mousebites.
- 5-mm-Randleisten oben und unten mit Passermarken und 2-mm-Werkzeuglöchern.
- Ergibt ca. 60 × 60 mm. 2 Panels = 12 Decoder.
- Erzeugt wird das Panel per Skript in `fertigung.py`, ohne Plugin.

Schätzung für 2 Panels (12 Decoder), Economic PCBA, Preise in USD laut Abfrage:

| Posten | ca. |
|---|---|
| Bauteile je Decoder (ohne Puffer) | 1,95 |
| Bauteile 12 Decoder | 23 |
| Leiterplatten (5 Panels Mindestmenge, 0,8 mm, 2 Lagen) | 5–8 |
| Bestückung: Rüstgebühr, Schablone | 8 + 1,5 |
| Ladegebühr Extended-Teile (ATtiny1616, 150 Ω) | 2 × 3 |
| Lötstellen | < 1 |
| **Summe ohne Versand** | **ca. 45–50** (ca. 4 USD je Decoder) |
| Versand (DHL/Global) | ca. 15–25 |

**Gemeinsam mit dem Lokpuffer:**
- Eine Bestellung, ein Versand.
- Die Ladegebühren für Extended-Teile fallen nach meinem Stand je Bestückungsauftrag an, also je Platinendesign. Sie lassen sich damit nicht teilen.
- Der Lokpuffer selbst braucht 5 Extended-Teile (ca. 15 USD Gebühr) und wartet noch auf seine Freigabe und sein Layout.

## Werkzeuge (übernommen aus `teststand/hardware/traeger_tdisplay`)

- `tools/schaltung.py` → `gen.py`: Schaltplan aus Python.
- `pruefe.py`: Netzliste und LCSC-Abfrage.
- `platine.py`, `route.py` (Freerouting), `nacharbeit.py`, `gnd_naehen.py`, `pruefe_layout.py`, `beschriftung.py`.
- `fertigung.py`: Gerber, Bohrdaten, BOM/CPL nur SMD, Drehungskorrektur wie bei Rev A.
- `layout_bilder.py`.
- Neu dazu kommen:
  - **Panelisierung** in `fertigung.py`.
  - Ein Skript, das die Pad- und Passlochlagen aus dem Layout in `wagendecoder_mass.scad` schreibt, nach dem Muster von `pcb_mass_module.py`.
  - Danach der Export der Flash-Halterung und ihre Kollisionsprüfung.

## RailCom (Rev 2)

- Ein RailCom-Sender braucht während der Austastlücke eine eigene Stromquelle ans Gleis: zwei Schalttransistoren, Widerstände und den Bezug auf die Pufferspannung.
- Auf 50 × 8 mm ist das neben Rev 1 nicht seriös unterzubringen.
- Vorschlag: In Rev 1 **nur PB2/PB3 freihalten** und als Testpad auf die Unterseite legen. Keine DNP-Footprints, siehe Frage 5.

## Offene Fragen zur Freigabe

1. **Puffer:** extern über die Pads VS/GND mit der Lokpuffer-Platine (Vorschlag)? Oder doch ein eigener Begrenzer mit POSCAP auf dem Decoder? Das würde die Platine auf ca. 60 mm verlängern und die Höhe auf 1,9 mm anheben.
2. **ACK-Last:** 150 Ω (Extended, +3 USD einmalig, sicher ab ca. 10 V Gleis) oder 180 Ω („pref“, ohne Gebühr, erst ab ca. 12,5 V sicher)?
3. **Gleichrichter:** B5819WS (SOD-323, platzsparend, „pref“) statt der B5819W aus der gemeinsamen Teileliste (SOD-123, Basic)? Die Lokpuffer-Liste bleibt davon unberührt.
4. **DCC-Eingang:** nur die interne Klemmdiode (≈ 0,5 mA bei 20 V) oder zusätzlich BAT54S (SOT-23, +9 mm², Extended)?
5. **RailCom Rev 2:** nur Pins freihalten (Vorschlag) oder DNP-Footprints auf Kosten von Platz und Länge?
6. **Überspannungsschutz:** Eine TVS-Diode am Gleiseingang (z. B. SMF18A, SOD-123F) ist nicht vorgesehen. Gewünscht?
7. **Bauteilzone:** Darf sie in der Maßdatei auf 15–43 mm wachsen? Die Enden bleiben frei für Deckeldruck und Lötpads.
8. **Panel:** 6 × 1 Nutzen mit Mousebites, 12 Decoder in 2 Panels bestückt. Passt das, oder lieber 10 Decoder in 2 Panels zu 5?
