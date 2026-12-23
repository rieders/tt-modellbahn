# Licht- und Soundknoten BiDiB – Rev 1 (v1.0)

Adapterplatine 160 × 100 mm: Arduino Nano (BiDiB-Knoten am BiDiBus) und ESP32 DevKit (Effekte, Sound).
Unverändert aus dem ursprünglichen Rev-1-Paket übernommen, **ohne Firmware** (die ist nicht öffentlich).

**Status:** im Aufbau, elektrisch noch nicht getestet. Rev 2 folgt erst nach Aufbau und Test
([Konzept](../../docs/rev2_konzept.md)).

## Inhalt

- `KiCad/` – Layout (KiCad 7) und eigene Footprints. Einen KiCad-Schaltplan gibt es für Rev 1 nicht; maßgeblich sind Übersicht und Netzliste in `docs/`.
- `Gerber/` – Fertigungsdaten als ZIP
- `docs/` – Schaltungsübersicht, Netzliste, Stückliste, Ansichten beider Seiten

Laut Originalunterlagen: DRC ohne offene Verbindungen und Abstandsfehler, übrige Meldungen betreffen nur die Beschriftung.

## Platine bestellen

`Gerber/TT_Lichtknoten_BiDiB_Gerber.zip`: 2 Lagen, 1,6 mm, HASL bleifrei, 1 oz. Bestückung von Hand.

## Aufbau

1. PCA9685 (TSSOP-28, Pin 1 = Punkt oben links), dann SOT-23 (Q1–Q4, D3), dann 0805.
2. U1 (MAX3085), U2/U3 (74AHCT125), Dioden, LEDs, Elkos (Polung!), Klemmen, RJ45, Buchsenleisten.
3. **ESP32:** Die rechte Pinreihe gibt es doppelt (22,86 und 25,4 mm Abstand). Buchsenleiste in die Reihe löten, die zum Board passt (DOIT ESP32 DevKit V1, 30 Pin; Beschriftung vergleichen).
4. **DFPlayer:** Nur Pinreihe 1–8 (VCC … SPK2) steckt in der Buchsenleiste, die andere Reihe ragt in Freilöcher.
5. **TERM-Jumper** nur stecken, wenn der Knoten am Ende des BiDiBus sitzt.

## Anschlüsse

| Klemme | Belegung |
|---|---|
| J3 | 5 V Netzteil (+ / −), max. 4 A |
| S1 … S8 | WS2812: 1 = +5 V, 2 = Daten, 3 = GND |
| L1 … L8 (unten), L9 … L16 (rechts) | Einzel-LEDs gegen +5 V (Klemme 9 = gemeinsame Anode), 1 kΩ auf der Platine |
| Lautsprecher Schmiede / Bahnhof | 8 Ω, 0,5–3 W; Brückenausgang, nicht mit GND verbinden |
| Nebler / Lüfter | 1 = +5 V, 2 = geschaltet (max. ca. 2 A) |
| BiDiBus IN / OUT | RJ45 1:1 durchgeschleift; Bus-VCC wird nicht benutzt |

Status-LEDs: grün = 5 V vorhanden, gelb = BiDiB-Status.
