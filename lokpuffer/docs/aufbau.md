# Lokpuffer Rev A – Aufbau

Die Platinen kommen unbestückt als Panel (6 Stück, 48 × 63 mm). Alle Teile sind SMD mit verlängerten Pads,
mit einem normalen Lötkolben gut zu löten. Lageplan: [`../hardware/docs/bestueckungsplan.png`](../hardware/docs/bestueckungsplan.png).

![Bestückungsplan](../hardware/docs/bestueckungsplan.png)

## Werkzeug und Material

- Lötkolben mit feiner Meißelspitze (1–1,5 mm), ca. 330 °C; für Drossel und Kondensatoren ruhig 360 °C
- Lötzinn 0,5 mm mit Flussmittelseele, zusätzlich Flussmittel (Gel oder Stift), Entlötlitze
- Pinzette, Lupe, Multimeter
- Feine Säge oder Cutter und Feile (Panel trennen, Platine kürzen)
- Litze 0,1–0,14 mm² rot und schwarz, Schrumpfschlauch (passend für ca. 7 × 6 mm)

## Teile je Puffer

| Seite | Bez. | Teil | Gehäuse | Polung |
|---|---|---|---|---|
| unten | C1 | 100 nF | 0603 | – |
| unten | R2 | 10 kΩ | 0603 | – |
| unten | D2 | BZT52C13 (Z-Diode) | SOD-123 | **Kathodenring** zeigt von den Lötpads weg (siehe Plan) |
| unten | D1 | B5819W (Schottky) | SOD-123 | **Kathodenring** zeigt von den Lötpads weg (siehe Plan) |
| unten | Q1 | BC817-40 | SOT-23 | zwei Beine (B, E) zeigen von den Lötpads weg, das einzelne Bein (C) zu R1 |
| unten | R1 | 100 Ω 1 W | 2512 | – |
| oben | C2–C5 | 100 µF/20 V POSCAP (Panasonic 20TQC100MD2, LCSC C427756) | 7343, 1,9 mm hoch | **Pluspol links** (zu den Lötpads); beim POSCAP markiert der Strich den **Pluspol** |
| oben | L1 | 22 µH (SWPA4030S220MT oder Ersatz FNR4030S220MT / flach FNR4020S220MT) | 4 × 4 mm | – |
| oben | **R3** | **10 kΩ, 1/8 W – Pflicht**, kein eigener Platz auf Rev A, siehe [Schritt 7](#3-oberseite) | 0805 | – |

Achtung Verwechslungsgefahr: Bei den Dioden markiert der Ring die **Kathode**, beim POSCAP der Strich den **Pluspol (Anode)**.

## 1. Panel trennen und Länge festlegen

1. Platinen an den Stegen herausbrechen (Stege sitzen mittig unter C3 und C5). Reste der Mousebites mit der Feile glätten.
2. Anzahl der Kondensatoren nach dem Platz in der Lok wählen. Die Platine an der gestrichelten Trennlinie kürzen,
   **bevor** bestückt wird (Cutter beidseitig mehrfach anritzen und brechen oder sägen, dann entgraten):

   | Kondensatoren | Länge | Kapazität | auf der Unterseite beschriftet |
   |---|---|---|---|
   | 4 | 48,5 mm | 400 µF | – |
   | 3 | 38,5 mm | 300 µF | „3×“ |
   | 2 | 28,7 mm | 200 µF | „2×“ |
   | 1 | 18,9 mm | 100 µF | „1×“ |

   Die Trennlinie liegt mitten in der Fuge zwischen zwei Kondensatoren; die Sammelschienen an den Kanten dürfen mit durchtrennt werden.
   Nach dem Kürzen die Schnittkante prüfen: keine Kupfergrate zwischen VCAP-Schiene (oben) und GND-Schiene (unten).

## 2. Unterseite (flache Teile zuerst)

Reihenfolge von klein nach groß, damit die Platine beim Löten flach aufliegt:

1. **C1, R2** (0603): ein Pad vorverzinnen, Teil mit der Pinzette anheften, zweites Pad löten, erstes nachlöten.
2. **D2** BZT52C13 – Kathodenring beachten.
3. **D1** B5819W – Kathodenring beachten. D1 und D2 nicht vertauschen (Aufdruck prüfen: B5819W bzw. Z-Diode „13“/„W2“ o. ä.).
4. **Q1** BC817-40 – das einzelne Bein (Kollektor) zeigt zu R1, die beiden anderen von den Lötpads weg.
5. **R1** 100 Ω 2512 – breite Pads, etwas mehr Hitze.

Sichtprüfung mit Lupe: keine Brücken, alle Lötstellen glänzend.

## 3. Oberseite

6. **C2 … C5**: Pluspol (Strich) links zu den Lötpads. Erst ein Pad vorverzinnen, Kondensator anlegen, festlöten,
   dann das zweite Pad. Die großen Pads hängen an den Sammelschienen und brauchen etwas mehr Hitze.
7. **R3 (10 kΩ, 0805) – Pflicht, nicht weglassen!** Entladewiderstand zwischen VCAP und GND.
   Ohne ihn lädt der Sperrstrom von D1 die Kondensatoren langsam über die Begrenzung hinaus, im ungünstigsten Fall bis fast auf VS.
   - **Platz:** in der Lücke zwischen **C2 und C3**. Dort liegen der Minuspol von C2 (rechtes Pad, **GND**) und der Pluspol von C3
     (linkes Pad, **VCAP**) nur 1,1 mm auseinander, genau die Länge für einen 0805. Einbaurichtung egal.
   - Erst C2 und C3 fertig löten, mit wenig Zinn an den beiden Innenseiten. Flussmittel in die Lücke, R3 flach und mittig auf die beiden
     Pads legen, ein Ende anheften, das andere löten, das erste nachlöten. Die Spitze seitlich vom Platinenrand her in die Lücke führen.
   - R3 bleibt niedriger als die Kondensatoren und liegt über der Trennlinie: also erst kürzen, dann bestücken.
   - Nur der Lack trennt R3 von der Massefläche darunter. Nicht daran kratzen.
   - **Gekürzt auf 1 Kondensator** (C3 fehlt): bedrahteten 10 kΩ 1/8 W seitlich neben C2 legen, ein Draht ans Pluspol-Pad (links),
     einer ans Minuspol-Pad (rechts) von C2. Drähte isolieren, der linke darf L1 nicht berühren.
8. **L1** zuletzt (höchstes Teil, nimmt viel Wärme auf): Flussmittel auf beide Pads, mit reichlich Zinn löten.

## 4. Prüfen vor dem Einbau

1. Multimeter (Durchgang/Widerstand): kein Kurzschluss zwischen J1 (+) und J2 (–) und zwischen dem Pluspol von C2 und J2.
   Die Kondensatoren laden sich beim Messen langsam auf – der Wert steigt, das ist normal.
2. **R3 prüfen:** rote Messspitze an den Pluspol von C2, schwarze an J2 (–). Nach dem Aufladen muss das Messgerät bei **ca. 10 kΩ** stehen bleiben.
   Steigt der Wert deutlich darüber, fehlt R3 oder hat keinen Kontakt. Dann nicht einbauen.
3. Labornetzteil an J1 (+) / J2 (–): 16 V, Strombegrenzung 300 mA. Erwartet: am Pluspol von C2 **11,7–13,1 V**
   (typ. ca. 12,3 V); der Ladestrom-Stoß (max. ca. 160 mA) klingt in < 0,5 s ab, danach ca. 1,5 mA (davon ca. 1,2 mA durch R3).
   Nach 5 Minuten noch einmal messen: Die Spannung darf nicht weiter steigen.
4. Netzteil abschalten: Spannung an J1 bleibt kurz stehen und sinkt über eine Last (1 kΩ) ab – D1 leitet.
5. Netzteil verpolt? Nicht anschließen – Kondensatoren und Q1 vertragen keine Verpolung.

## 5. Einbau in die Lok

1. Litzen an J1 (+, rot) und J2 (–, schwarz) löten, so kurz wie möglich.
2. **Nur** an VS (+) und GND (–) des D&H-Decoders anschließen (siehe [README](../README.md#anschlussplan)), nie an Gleis oder Motor.
3. Puffer mit Schrumpfschlauch isolieren (Unterseite hat Bauteile und Lötstellen), gegen Verrutschen mit Kapton fixieren.
4. Testablauf am Teststand: [README → Testablauf](../README.md#testablauf-am-teststand). Ergebnis in `messungen.md` eintragen.
