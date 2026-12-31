# Aufbau Trägerplatine Rev M (Modulvariante)

Stand 2026-12-21. Alle Teile sind THT und werden von Hand gelötet. Einzige Ausnahme ist die Lötbrücke JP1 (Kupfer, ab Werk geschlossen).
Bestückungsbilder: [`bestueckung_rev_m_oben.png`](bestueckung_rev_m_oben.png), [`bestueckung_rev_m_unten.png`](bestueckung_rev_m_unten.png).
Leiterbahnen: [`layout_rev_m_oben.png`](layout_rev_m_oben.png), [`layout_rev_m_unten.png`](layout_rev_m_unten.png). Schaltplan: [`../traeger_module_schaltplan.pdf`](../traeger_module_schaltplan.pdf).

## Stückliste

Erzeugt aus dem Schaltplan: `fertigung/traeger_module_tht_selbst.csv`. Reichelt-Preise brutto, Einzelstück, abgefragt am 2026-12-21. „prüfen“ heißt: Bestellbezeichnung oder Preis nicht abgefragt.

### Reichelt

| Bezeichner | Teil | Menge | Reichelt | €/Stk | Bemerkung |
|---|---|---|---|---|---|
| F1 | PTC 1,6 A / 30 V, radial | 1 | PFRA 160 | 0,45 | |
| Q1 | P-MOSFET IRF4905, TO-220 | 1 | IRF 4905 | 1,12 | stehend, Lasche nach hinten |
| D1 | Z-Diode 15 V 0,5 W | 1 | ZF 15 | 0,03 | Ring (Kathode) zur Markierung „K“ |
| D3 | Schottky 1N5819 | 1 | 1N 5819 | 0,05 | Ring (Kathode) zur Markierung „K“ (Seite T-Display) |
| D2 | LED 3 mm grün, Low-Current 2 mA | 1 | LED 3MM 2MA GN | ca. 0,20 | prüfen; kurzes Bein (Kathode) ans eckige Pad |
| C3 | Elko 470 µF 25 V low ESR, 10 × 16, RM 5 | 1 | FM-A 470U 25A | 0,55 | + an „+“ |
| C1 | Elko 100 µF 16 V 105 °C, RM 2,5 | 1 | GA-A 100U 16 | 0,47 | + an „+“ |
| C2, C4, C5 | Kerko 100 nF, RM 5 | 3 | KERKO 100N | 0,04 | |
| C6 | Kerko 47 nF, RM 5 | 1 | KERKO 47N | ca. 0,05 | prüfen; CS-Tiefpass, liegt unter dem T-Display: höchstens 5 mm hoch |
| R1, R3, R4, R5 | Metallschicht 10 kΩ | 4 | METALL 10,0K | 0,07 | |
| R2 | Metallschicht 6,8 kΩ | 1 | METALL 6,80K | ca. 0,07 | prüfen; LED 1,5–2 mA bei 12–15 V |
| R6, R8 | Metallschicht 4,7 kΩ, 0,25 W | 2 | METALL 4,70K | ca. 0,07 | prüfen; R8 = Vorwiderstand Gleis-LED |
| D4 | Duo-LED 3 mm rot/grün, 2-polig (antiparallel), Kingbright L-937EGW | 1 | LED 3 RG | prüfen | Gleisanzeige; keine Low-Current-Ausführung als 2-Pin-Duo bei Reichelt gefunden, mit 4,7 kΩ (ca. 2,8 mA) gedämpft hell |
| R7 | Metallschicht 1 kΩ | 1 | METALL 1,00K | ca. 0,07 | prüfen; CS-Tiefpass, liegend unter dem T-Display |
| U2 | Buchsenleiste 1×12 gerade, 8,5 mm | 2 | BKL 10120951 | 0,93 | T-Display; Höhe 8,5 mm am Teil prüfen |
| A2 | Buchsenleiste 1×7 | 2 | FIS MK 01 7G | 1,30 | Pololu; gerade Ausführung prüfen |
| A1 | Buchsenleiste 1×6 gerade | 1 | BKL 10120948 | 0,47 | INA219 |
| J2 | Anschlussklemme 2-pol RM 5,08 | 1 | AKL 101-02 | 0,26 | Kabeleinführung zur Rückwand |
| J5 | JST-PH 3-pol 90° | 1 | JST PH3P ST90 | 0,24 | |
| J6 | Molex Mini-SPOX 10-pol 90°, 22-05-7105 | 1 | MOLEX 22057105 | 0,49 | passt in den JST-XH-Footprint; Steckseite zur rechten Kante, Pin 1 auf dem eckigen Pad |
| J3, J4, U1 | Stiftleiste 1×40 RM 2,54 | 1 | SL 1X40G 2,54 | ca. 0,20 | prüfen; 4 + 5 Stifte, 4 Einzelstifte für das LM2596-Modul |
| TP1–TP11 | Lötösen Printmontage, 100er | 1 | RLP 100 | 1,94 | 9 Testpunkte + 2 für die Bananenbuchsen-Litzen |
| – | Bananenbuchse 4 mm rot / schwarz | je 1 | BB 4 RT / BB 4 SW | 0,50 | im Gehäuse |
| – | Drucktaster PBS-110, M7, Schließer, grün / rot | je 1 | prüfen | – | im Gehäuse, Litzen fertig angelötet; Gleis EIN / Gleis AUS |
| U1 | LM2596-Modul | 1 | DEBO DCDC DOWN 1 | 2,80 | Lochbild mit dem Footprint vergleichen |
| – | Abstandsbolzen M2,5 × 11 mm + 4 Schrauben M2,5 × 5 | 2 | prüfen | – | INA219 hinten abstützen; Länge = Höhe Modul-Unterseite über Platine nachmessen |

### LCSC (gemeinsam mit Rev A, siehe [`bestellung_jlcpcb.md`](bestellung_jlcpcb.md))

| Bezeichner | Teil | LCSC | Bemerkung |
|---|---|---|---|
| J1 | DC-Buchse 5,5/2,1 Print, DC-005C-20A | C84007 | wie Rev A; vor dem Einbau Pin 3 abknipsen (siehe Lötschritt 4) |

### Schon vorhanden

LilyGO T-Display S3, Pololu DRV8876 #4037, Adafruit INA219 #904 (Schraubklemme bleibt leer), KY-040, Netzteil 12–15 V (z. B. MW GST25E15), 4 × M3-Schrauben und Einschmelzmuttern wie Rev A.

## Reihenfolge beim Löten

Von flach nach hoch, damit die Platine beim Löten auf dem Tisch aufliegt:

1. Widerstände R1–R7 (R7 unter dem T-Display, flach aufliegend), Z-Diode D1 (Ring zum „K“), Schottky D3 (Ring zum „K“).
2. Lötösen TP1–TP11 (von oben einstecken, unten verlöten).
3. LEDs D2 und D4 (siehe unten), Kerkos C2, C4, C5, C6 (C6 unter dem T-Display: Körper höchstens 5 mm über der Platine, notfalls schräg legen), PTC F1, LED D2 (kurzes Bein = Kathode ans eckige Pad, Höhe nach Gehäuse).
4. Stiftleisten J3 (1×4) und J4 (1×5), JST J5, Mini-SPOX J6, DC-Buchse J1 (bündig an der Hinterkante).
   **J1: seitliche Lötfahne (Pin 3) der DC-005C vor dem Einbau bündig abknipsen, Pad 3 bleibt leer; Pin 3 ist unbeschaltet.**
   Grund: Auf der bestellten Rev M liegt Pad 3 spiegelverkehrt auf der falschen Seite.
   J6 hat in den 0,95-mm-Löchern etwas Spiel: erst einen Pin anlöten, bündig und parallel zur Kante ausrichten, dann den Rest.
5. Buchsenleisten: 2 × 1×12 (T-Display), 2 × 1×7 (Pololu), 1 × 1×6 (INA219).
   Tipp: Modul einstecken, dann die Leisten löten. Sie stehen dann gerade und im richtigen Abstand.
6. Elkos C1 und C3 (Polung!), Klemme J2, Q1 stehend (Lasche nach hinten, Kühlkörper nicht nötig).
7. **LM2596-Modul:** 4 Einzelstifte (kurze Seite) in die Langlöcher der Trägerplatine löten, Modul aufsetzen, oben verlöten.
   IN+ / IN− / OUT+ / OUT− wie auf Modul und Bestückungsdruck (IN links, OUT rechts, + hinten).
8. INA219: zwei Abstandsbolzen M2,5 in die Bohrungen hinter der 1×6-Leiste, Modul aufstecken und hinten verschrauben.

**LEDs D2 (Power) und D4 (Gleis):** Kragen auf der Platine aufsetzen (Kuppe ca. 5,8 mm über der Platine). Der Lichtschacht im Deckel greift 2,5 mm über die Kuppe. Bei D2 kommt das kurze Bein (Kathode) ans eckige Pad. D4 ist 2-polig antiparallel, die Einbaulage bestimmt nur, welche Farbe zu welcher Richtung gehört.

JP1 (UPDI-VCC = 3,3 V) ist ab Werk geschlossen. Zum Trennen die Kupferbrücke zwischen den Pads mit dem Cutter auftrennen; zum Schließen wieder mit Lötzinn überbrücken.

## Inbetriebnahme

**T-Display, Pololu und INA219 erst in Schritt 4 einstecken, nach dem Einstellen des LM2596.**

1. **Sichtprüfung:** Polung von C1, C3, D1, D3, D2. Keine Lötbrücken zwischen den 2,54-mm-Leisten.
2. **Ohne Module, Netzteil 12–15 V an J1:**
   - Power-LED leuchtet.
   - Testpunkt V_IN ≈ Netzteilspannung (Q1 leitet: weniger als 0,1 V Verlust).
   - Netzteil kurz verpolt anschließen (z. B. über Laborkabel): V_IN bleibt 0 V.
3. **LM2596 auf 5,2 V einstellen:** Spannung am Modulausgang OUT+/OUT− messen und mit dem Poti auf **5,20 V** drehen. Danach muss am Testpunkt „5V“ (hinter D3) ca. 4,9 V anliegen. Das Poti mit einem Tropfen Lack sichern.
4. **Netzteil ab, Module einstecken:**
   - T-Display: USB-C links, Display oben.
   - Pololu: VM/VIN-Ende nach hinten, Bauteilseite oben. Die Beschriftung neben den Leisten zeigt die Pinlage.
   - INA219: Leiste vorn, Schraubklemme hinten.
5. **Einschalten:**
   - Das T-Display startet über 5 V; Testpunkt „3V3“ ≈ 3,3 V.
   - Ein USB-Kabel am T-Display darf gleichzeitig stecken (D3 sperrt die Rückspeisung).
6. **Firmware:** Env `pult_module` (folgt in Phase 4). Die GPIO-Belegung ist dieselbe wie bei `steckbrett_module`, also kann bis dahin diese Firmware zum Testen dienen.
   - Boot-Log prüfen: INA219 auf 0x40 gefunden, CS-Nullwert ca. 0 mV, keine Fehlermeldung.
7. **Gleis:**
   - Rollenprüfstand an J2 oder an den Bananenbuchsen (rot = A = OUT1, schwarz = B = OUT2) anschließen.
   - Danach der Testanleitung `steckbrett_module` folgen.

## Gleisanzeige (Duo-LED D4, „Gleis“)

D4 liegt mit R8 (4,7 kΩ) direkt zwischen Gleis A und B, also hinter der Endstufe und parallel zu Klemme und Bananenbuchsen. Sie zeigt die Spannung am Gleis unabhängig von der Firmware:

| Anzeige | Bedeutung |
|---|---|
| aus | keine Spannung am Gleis (Gleis aus, Not-Aus, Schutzabschaltung) |
| gelb/orange | DCC (oder Programmiergleis): beide Farben wechseln im DCC-Takt |
| rot | Analog, eine Richtung |
| grün | Analog, andere Richtung |

Im Analogbetrieb wird die LED mit dem Tastgrad heller; bei kleinem Tempo ist sie nur schwach zu sehen. Welche Farbe „vorwärts“ ist, hängt von der Einbaulage von D4 ab: einmal ausprobieren und im Deckel vermerken.

## Gleistaster (GRÜN = Gleis EIN, ROT = Gleis AUS)

Zwei Taster (Schließer, nicht rastend) im Deckel, vorn links. Die Platine bleibt unverändert: Beide freien GPIOs liegen
bereits auf Lötösen, am T-Display wird nichts gelötet.

| Taster | Signal | Lötöse (Druck) | Lage auf der Platine x \| y | T-Display |
|---|---|---|---|---|
| ROT „AUS“, Ader 1 | GPIO10 | TP11 („IO10“) | 79,0 \| 41,0 mm | Leiste P2, Pin 8 (U2 Pin 20) |
| ROT „AUS“, Ader 2 | GND | TP7 („GND“) | 83,5 \| 36,5 mm | – |
| GRÜN „EIN“, Ader 1 | GPIO3 | TP10 („IO3“) | 74,5 \| 41,0 mm | Leiste P2, Pin 9 (U2 Pin 21) |
| GRÜN „EIN“, Ader 2 | GND | TP6 („GND“) | 79,0 \| 36,5 mm | – |

Lage: von der linken hinteren Platinenecke, x nach rechts, y nach vorn. Die Lötösen sitzen rechts neben dem LM2596-Modul in zwei Reihen.

| x (mm) | 65,5 | 70,0 | 74,5 | 79,0 | 83,5 |
|---|---|---|---|---|---|
| hintere Reihe (y 36,5) | V_IN | 5V | 3V3 | **GND** (TP6, GRÜN 2) | **GND** (TP7, ROT 2) |
| vordere Reihe (y 41,0) | CS | VM | **IO3** (GRÜN 1) | **IO10** (ROT 1) | – |

- Kein Vorwiderstand und kein Pull-up nötig: Die Firmware schaltet den internen Pull-up ein, gedrückt = LOW.
- Die Adern je Taster verdrillen und ca. 15 cm lang lassen, damit sich der Deckel abnehmen lässt. Nicht neben die Litzen der Bananenbuchsen legen.
- **IO3 liegt direkt vor 3V3 und neben VM (Motorspannung):** vor dem Einschalten durchmessen (offen; gedrückt Durchgang nach GND, nie nach 3V3, VM oder V_IN).
- **Warum ROT an GPIO10:** GPIO3 ist beim ESP32-S3 ein Strapping-Pin (Auswahl der JTAG-Quelle). Er wird nur ausgewertet,
  wenn die eFuse `EFUSE_STRAP_JTAG_SEL` gesetzt ist, was ab Werk nicht der Fall ist. Der wichtigere Taster liegt trotzdem am unkritischen Pin.
  GPIO17 und GPIO18 sind mit UPDI belegt.
- GPIO10 war für RailCom vorgesehen. Rev M hat keinen RailCom-Detektor; kommt er in einer späteren Revision, braucht ROT dort einen anderen Pin.
- **ROT ist ein Bedien-Halt über die Firmware, keine Sicherheitsabschaltung.** Ein abgerissener Draht fällt nicht auf (Schließer).
  Nach dem Einbau und danach ab und zu prüfen: Gleis an, ROT drücken, die Gleis-LED muss ausgehen.

## Messpunkte

| Druck | Netz | Sollwert |
|---|---|---|
| V_IN | hinter Verpolschutz | Netzteilspannung (12–15 V) |
| 5V | hinter D3, 5-V-Pin des T-Display | 4,8 … 5,0 V |
| 3V3 | LDO des T-Display | 3,3 V |
| GND (2×) | Masse | – |
| CS | Strommessung Pololu (2,5 V/A) | 0 V ohne Last |
| VM | Motorspannung hinter dem Verpolschutz des Pololu | ≈ V_IN |
| IO3, IO10 | Gleistaster GRÜN (IO3) und ROT (IO10), siehe „Gleistaster“ | 3,3 V, gedrückt 0 V |
| A rot / B schw. | Gleisausgang | Lötösen für die Litzen zu den Bananenbuchsen |

## Mechanik (für Phase 3, Pult-Gehäuse)

| Teil | Höhe über Platine (ca.) | Lage |
|---|---|---|
| T-Display (Unterkante) | 8,5 mm, Displayoberseite ca. 15 mm | vorn links, wie Rev A |
| LM2596-Modul | 2,5 mm Stiftleisten-Abstand + 14 mm (Elkos) = 16,5 mm, also ca. 1 mm **über** der Displayoberfläche | Mitte links, 2,6 mm neben der T-Display-Platine |
| Q1 stehend | ca. 19 mm | hinten links |
| C3 470 µF | 16 mm + 1 mm | hinten rechts |
| Pololu / INA219 (Oberkante) | ca. 8,5 + 2,5 + 2 mm = 13 mm | hinten |
| DC-Buchse J1, Klemme J2 | 11 mm / 10 mm | Hinterkante (Rückwand) |
| JST J5/J6 | 6 mm | rechte Kante |

Platine 100 × 72 mm, M3-Löcher an denselben Stellen wie Rev A: (4|4), (96|4), (4|41,5), (96|68).
