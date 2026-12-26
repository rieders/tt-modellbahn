# Adapterplatine Flash-Halterung (Rev 1)

Kleine Platine in der Basis der [Flash-Halterung](../README.md): Sie trägt die fünf Pogo-Pins, die Test-LEDs und die
10-polige Buchse (Molex Mini-SPOX) zum Programmierpult. Nur THT, unbestückt bestellt, selbst gelötet.

| | |
|---|---|
| Platine | 55 × 34,8 mm, 1,6 mm, 2 Lagen |
| P1–P5 | Pogo-Pins P75, eingelötet, Bohrung 1,20 mm, Lage aus [`wagendecoder_mass.scad`](../../wagendecoder/hardware/wagendecoder_mass.scad) |
| J1 | Molex Mini-SPOX 10-polig 90° (22-05-7105, Reichelt MOLEX 22057105), sitzt im JST-XH-Footprint; Belegung wie J6 der Trägerplatine Rev M |
| D1–D4, R1–R4 | Test-LEDs 3 mm mit 470 Ω, **optional** |
| S1, S2 | Lötaugen für Stahlstifte Ø 1,0 mm statt der gedruckten Passstifte, optional |
| H1–H4 | 2,7 mm für die Zapfen der Bodenplatte |

| Oberseite | Unterseite (gespiegelt) |
|---|---|
| ![Oberseite](docs/layout_oben.png) | ![Unterseite](docs/layout_unten.png) |

Schaltplan: [`flash_adapter_schaltplan.pdf`](flash_adapter_schaltplan.pdf) · Teile: [`fertigung/flash_adapter_tht_selbst.csv`](fertigung/flash_adapter_tht_selbst.csv)

## Belegung J1 (Kabel 1:1 zum Pult)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | Gleis A | 6 | LED 1 |
| 2 | Gleis B | 7 | LED 2 |
| 3 | UPDI | 8 | LED 3 |
| 4 | GND | 9 | LED 4 |
| 5 | VCC (3,3 V) | 10 | GND (LED-Masse) |

**Einbaulage:** Steckseite zur Platinenkante, Pin 1 auf dem eckigen Pad. Andersherum passt die Buchse zwar in die Löcher, zeigt dann aber zur Platinenmitte.
Die Löcher (0,95 mm) lassen dem 0,7-mm-Pin etwas Spiel: erst einen Pin anlöten, ausrichten, dann den Rest.

Das Kabel verbindet Pin 1 mit Pin 1 usw. ([Aufbau, Zugentlastung, Crimpzange](../README.md#kabel-zum-pult)). **Vor dem ersten Einstecken durchmessen:** Vertauscht läge Gleisspannung (12–15 V) auf UPDI, VCC oder den LED-Pins.

## Festlegungen

- **Bohrung 1,20 mm:** Das Rohr des P75-B1 misst 1,05 mm (nachgemessen 2026-12-23).
  JLCPCB fertigt durchkontaktierte Löcher mit +0,13/−0,08 mm. 1,20 mm ergibt 1,12–1,33 mm, der Pin passt also immer. Pad 1,9 mm, Restring 0,35 mm.
- **LEDs:** Die Trägerplatine Rev M steuert sie nicht an (J6 Pin 6–9 offen), sie bleiben dort ohne Funktion.
  Rev A hat 270 Ω auf der Trägerplatine; zusammen mit 470 Ω fließen dann ca. 1,8 mA (Low-Current-LED).
- **Leiterbahnen:** Gleis 1,0 mm, VCC 0,5 mm, Signale 0,3 mm, GND-Fläche beidseitig.

## Prüfstand (2026-12-23)

| Prüfung | Ergebnis |
|---|---|
| ERC | 0 Fehler, 0 Warnungen |
| Netzliste ↔ `tools/schaltung.py` | 33 Pins, 0 Abweichungen |
| DRC mit Schaltplanabgleich | 0 Fehler, 0 offene Verbindungen; 12 Warnungen: Bestückungsdruck von J1 ragt über die Kante (gewollt) |
| Einbau in die Halterung (`../tools/pruefe.py`) | keine Kollision |

## Aufbau

1. Widerstände R1–R4 (optional) und J1 löten.
2. **Pogo-Pins mit der Lötlehre:** Pins mit der Spitze nach unten in `flash_halterung_loetlehre.stl` stecken, Platine mit der
   Oberseite nach unten auflegen, auf der Unterseite löten. So stehen alle Spitzen gleich hoch. Kurz löten, der Pin darf innen kein Zinn ziehen.
3. LEDs lose einstecken (kurzes Bein = Kathode ans eckige Pad), Platine von unten in die Basis setzen,
   LEDs bis zum Kragen in die Bohrungen schieben, dann löten und Beine kürzen.
4. Durchgang J1 ↔ Pogo-Pins messen, Kurzschluss zwischen benachbarten Pins ausschließen. Bodenplatte anschrauben.

## Erzeugung

```
python tools\gen.py                                                            Schaltplan, Footprints, Projekt
python tools\pruefe.py                                                         Netzliste gegen schaltung.py
"C:\Program Files\KiCad\10.0\bin\python.exe" -I tools\platine.py --neu         Platine, Leiterbahnen, adapter_mass.scad
python fertigung.py                                                            Gerber, Schaltplan-PDF, Stückliste
python -I tools\layout_bilder.py                                               Bilder
```

`adapter_mass.scad` ist die Schnittstelle zur Halterung (Kontur, Pins, LEDs, Bauteilquader).
Ändern sich die Testpads des Decoders, bricht OpenSCAD ab, bis `platine.py --neu` gelaufen ist.
