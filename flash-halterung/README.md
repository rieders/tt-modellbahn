# Flash-Halterung

Halterung mit Pogo-Pins zum Programmieren und Testen von Platinen, konstruiert in OpenSCAD (parametrisch).

**Status:** Wagendecoder-Halterung konstruiert und in OpenSCAD geprüft (noch nicht gedruckt, Maße vorläufig – Layout Rev 1 steht noch aus)

## Inhalt

- `gehaeuse/` – 3D-Druck-Teile (OpenSCAD), Bauraum max. 220 × 220 mm
- `docs/` – Dokumentation, Fotos, Aufbauanleitung

## Wagendecoder-Halterung

Datei: [`gehaeuse/flash_halterung_wagendecoder.scad`](gehaeuse/flash_halterung_wagendecoder.scad)

Ein Nadelbett: Die Platine liegt mit den Testpads nach unten im Fach der Basis, zwei Passstifte richten sie aus.
Fünf Pogo-Pins (P75) kontaktieren von unten 2 Gleispads und 3 UPDI-Pads (UPDI, GND, VCC).
Der Klappdeckel drückt die Platine auf die Pins, zwei Magnete halten ihn zu.
Vorn sitzen 4 Test-LEDs, hinten geht das Kabel zum Programmierpult (Lok-Teststand) ab.

![Zusammenbau mit geöffnetem Deckel](docs/zusammenbau.png)

*Zusammenbau, Deckel geöffnet (Platzhalter-Layout)*

![Druckplatte: Basis, Deckel, Boden](docs/druckplatte.png)

*Druckteile in Druckposition: Basis aufrecht, Deckel mit der Oberseite nach unten, Boden flach*

### Kopplung an das Layout

Platinenmaße, Passlöcher, Pad-Positionen und Bauteilzonen stehen **nur** in
[`wagendecoder/hardware/wagendecoder_mass.scad`](../wagendecoder/hardware/wagendecoder_mass.scad).
Die Halterung bindet diese Datei ein und passt Fach, Pins, Passstifte und Deckelaussparungen automatisch an.
Liegen die Pads auf der Oberseite (`pads_unten = false`), wird die Platine gewendet eingelegt und die Halterung spiegelt die Positionen.

> Die Werte dort sind **vorläufig**. Nach dem KiCad-Layout die echten Koordinaten eintragen (KiCad-y nach unten → `y = platine_b - y_kicad`).
> Empfehlung fürs Layout: Passlöcher und Testpads an die Platinenenden, außerhalb der Bauteilzone, damit der Deckel dort gegendrücken kann.

### Teile ausgeben

In OpenSCAD die Variable `teil` setzen (oder im Customizer wählen):

| `teil` | Inhalt |
|---|---|
| `zusammenbau` | Vorschau mit Platine, Pins und LEDs; `deckel_winkel` klappt den Deckel auf |
| `druckplatte` | Basis, Deckel, Boden in Druckposition |
| `basis`, `deckel`, `boden` | Einzelteile als STL |
| `lochprobe` | Probeleiste mit Bohrungen 0,9–1,3 mm für den Pogo-Presssitz |

Basismaße bei den Standardwerten: ca. 72 × 39 × 19 mm (+ 6 mm Deckel, + 2 mm Boden).

### STL-Dateien

Solange die Maße Platzhalter sind, werden keine STLs der Halterung eingecheckt (siehe `.gitignore` in diesem Ordner).
Ausnahme: [`gehaeuse/flash_halterung_lochprobe.stl`](gehaeuse/flash_halterung_lochprobe.stl), sie hängt nicht vom Layout ab.
Die übrigen STLs selbst aus OpenSCAD exportieren (`teil` setzen, F6, Export).

### Prüfungen

Die Datei bricht mit einer Fehlermeldung ab, wenn z. B. ein Pad oder Passloch außerhalb der Platine liegt,
die Pin-Führung zu kurz wird, der Magnet nicht in die Decke passt oder ein Teil größer als das Druckbett ist.
Geprüft mit OpenSCAD 2021.01: alle Teile rendern ohne Warnungen und sind geschlossen (manifold);
Deckel und Basis überschneiden sich weder geschlossen noch beim Öffnen (60°, 100°, 120°),
die Platine passt ins Fach und kollidiert nicht mit dem Deckel.

### Stückliste

| Anzahl | Teil | Hinweis |
|---|---|---|
| 5 | Pogo-Pin P75 (z. B. P75-E2 oder P75-B1) | Länge 16,5 mm; optional Hülsen R75 (dann `pogo_bohrung = 1.7`) |
| 4 | Neodym-Magnet 5 × 2 mm | je 2 in Basis und Deckel, Polung beachten |
| 4 | LED 3 mm | Vorwiderstände im Pult |
| 4 | Senkschraube M2 × 6 | Boden |
| 1 | Stück 1,75-mm-Filament, ca. 75 mm | Scharnierstift, Enden anschmelzen |
| 1 | Kabel ca. Ø 6 mm, mind. 10 Adern | 2 × Gleis, 3 × UPDI, 4 × LED, 1 × LED-Masse; Kabelbinder als Zugentlastung |

### Aufbau

1. `lochprobe` drucken, Pin in die Bohrungen stecken, passenden Wert als `pogo_bohrung` übernehmen.
2. Basis aufrecht drucken (keine Stützen nötig), Deckel mit der Oberseite nach unten, Boden flach.
3. Pogo-Pins von oben einpressen, bis die Spitze ca. `pogo_ueberstand` (1,5 mm) über dem Fachboden steht; von unten mit einem Tropfen Sekundenkleber sichern.
4. Magnete einkleben (Polung prüfen: Deckel muss anziehen), LEDs von unten einsetzen.
5. Kabel durch den Ausgang führen, mit Kabelbinder durch die Schlitze im Boden sichern, Litzen an Pins und LEDs löten.
6. Deckel einsetzen, Filamentstift durchstecken, Enden leicht anschmelzen. Boden anschrauben.

### Offene Punkte

- Maße mit dem echten Wagendecoder-Layout abgleichen.
- Erst probedrucken: Passstifte (Ø ca. 1 mm) sind filigran; alternativ Stahlstifte vorsehen.
- Belegung der Test-LEDs mit dem Programmierpult festlegen (`led_texte`).
