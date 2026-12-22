# Flash-Halterung

Halterung mit Pogo-Pins zum Programmieren und Testen von Platinen, konstruiert in OpenSCAD (parametrisch).

**Status:** Wagendecoder-Halterung konstruiert und gegen das Layout Rev 1 geprüft (noch nicht gedruckt). Umbau auf eine Adapterplatine statt Presssitz der Pogo-Pins folgt (Block 6).

## Inhalt

- `gehaeuse/` – 3D-Druck-Teile (OpenSCAD), Bauraum max. 220 × 220 mm
- `tools/pruefe.py` – Kollisionsprüfung gegen die echten Bauteile des Layouts, STL-Export
- `docs/` – Dokumentation, Fotos, Aufbauanleitung

## Wagendecoder-Halterung

Datei: [`gehaeuse/flash_halterung_wagendecoder.scad`](gehaeuse/flash_halterung_wagendecoder.scad)

Ein Nadelbett: Die Platine liegt mit den Testpads nach unten im Fach der Basis, zwei Passstifte richten sie aus.
Fünf Pogo-Pins (P75) kontaktieren von unten 2 Gleispads und 3 UPDI-Pads (UPDI, GND, VCC).
Der Klappdeckel drückt die Platine auf die Pins, zwei Magnetpaare halten ihn zu. Die Magnete sitzen verdeckt hinter 0,4 mm Wand (Einbau per Druckpause).
Optional gibt es rastende Schnapphaken links und rechts (`schnapper = true`), falls die Magnetkraft gegen die fünf Pogo-Pins nicht reicht.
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
| `lochprobe` | Probeleiste mit Bohrungen 1,2–1,9 mm für den Pogo-Presssitz, zweireihig: volle Führungslänge (11 mm) und flache Stufe (3 mm) |
| `magnetprobe` | Probeleiste mit offenen Magnettaschen Ø 5,2–5,6 mm (`magnet_d` + 0,2 … 0,6), Tiefe wie in Basis/Deckel, Lochabstand 8 mm |

Basismaße bei den Standardwerten: ca. 72 × 39 × 19 mm (+ 6 mm Deckel, + 2 mm Boden).

### STL-Dateien

Die Maße stammen jetzt aus dem Layout Rev 1. STLs werden trotzdem erst eingecheckt, wenn die Basis auf die
Adapterplatine umgebaut ist (Block 6); bis dahin `python -I tools/pruefe.py --stl` (schreibt basis, deckel, boden, druckplatte nach `gehaeuse/`).
Ausnahme: [`gehaeuse/flash_halterung_lochprobe.stl`](gehaeuse/flash_halterung_lochprobe.stl), sie hängt nicht vom Layout ab.

### Prüfungen

Die Datei bricht mit einer Fehlermeldung ab, wenn z. B. ein Pad oder Passloch außerhalb der Platine liegt,
die Pin-Führung zu kurz wird, die Magnettasche nicht in Decke oder Deckel passt, die Rastnase zu tief für die Wand ist oder ein Teil größer als das Druckbett ist.
Geprüft mit OpenSCAD 2021.01: alle Teile rendern ohne Warnungen und sind geschlossen (manifold);
Deckel und Basis überschneiden sich weder geschlossen noch beim Öffnen (60°, 100°, 120°),
die Platine passt ins Fach und kollidiert nicht mit dem Deckel. Mit Schnapphaken: geschlossen kein Überschnitt, die Nasen greifen in die Nuten.
Magnettaschen: Hohlraum und 0,4-mm-Wand in Basis und Deckel nachgemessen.

Kollisionsprüfung mit dem echten Layout (`python -I tools/pruefe.py`): Die Teile `kollision_deckel` und
`kollision_basis` schneiden Deckel bzw. Basis mit der Platine und den Bauteilquadern aus
`wagendecoder/hardware/wagendecoder_bauteile.scad` (Courtyard und größte Bauhöhe je Teil, erzeugt von
`wagendecoder/hardware/rev1/tools/pruefe_mass.py`). Stand 2026-12-22: beide ohne Schnittvolumen.
An den Panel-Stegen (x = 14,1 und 44,5 mm, beide Längskanten) hat das Fach Freistiche von 0,4 mm für Stegreste.

### Pogo-Pins

| Parameter | Standard | Bedeutung |
|---|---|---|
| `pogo_laenge` | 16,5 | Gesamtlänge P75 |
| `pogo_bohrung` | 1,3 | Bohrung für den Presssitz; Erfahrungswert P75-B1 aus der Lochprobe (PLA, senkrecht gedruckt). Mit Hülse R75 ca. 1,7 |
| `pogo_ueberstand` | 1,5 | Überstand der Spitze über dem Fachboden (genutzter Federweg) |
| `pogo_schwanz` | 4,0 | Freies Ende unten zum Anlöten |

### Magnete und Schnapphaken

| Parameter | Standard | Bedeutung |
|---|---|---|
| `magnet_d` | 5,0 | Magnetdurchmesser |
| `magnet_h` | 2,0 | Höhe je Tasche (zwei gestapelte 5 × 1 mm) |
| `magnet_zugabe_d` | 0,4 | Zugabe auf den Taschendurchmesser (FDM-Untermaß) → Tasche Ø 5,4 mm; Wert per `magnetprobe` ermitteln |
| `magnet_zugabe_h` | 0,1 | Zugabe auf die Taschenhöhe → Tasche 2,1 mm tief |
| `magnet_wand` | 0,4 | Wand zur Trennfläche (2 Lagen à 0,2 mm); `0` = offene Tasche zum Einkleben |
| `schnapper` | false | Rastende Schnapphaken an beiden Seiten des Deckels |
| `schnapper_d` / `schnapper_nase` | 1,2 / 0,6 | Armstärke und Rasttiefe – bestimmen die Haltekraft |

Die Schnapphaken haben 45°-Flanken: Sie rasten beim Schließen ein und lassen sich durch Anheben des Deckels ohne Werkzeug öffnen.
Ist die Rastung zu stramm, `schnapper_nase` verkleinern oder `schnapper_d` dünner machen.

![Schnapphaken (schnapper = true)](docs/schnapphaken.png)

*Option `schnapper = true`: Arm mit Rastnase greift in eine Nut in der Seitenwand*

### Stückliste

| Anzahl | Teil | Hinweis |
|---|---|---|
| 5 | Pogo-Pin P75 (z. B. P75-E2 oder P75-B1) | Länge 16,5 mm; optional Hülsen R75 (dann `pogo_bohrung = 1.7`) |
| 8 | Neodym-Magnet 5 × 1 mm | je Tasche 2 gestapelt (4 Taschen), Polung beachten |
| 4 | LED 3 mm | Vorwiderstände im Pult |
| 4 | Senkschraube M2 × 6 | Boden |
| 1 | Stück 1,75-mm-Filament, ca. 75 mm | Scharnierstift, Enden anschmelzen |
| 1 | Kabel ca. Ø 6 mm, mind. 10 Adern | 2 × Gleis, 3 × UPDI, 4 × LED, 1 × LED-Masse; Kabelbinder als Zugentlastung |

### Aufbau

1. `lochprobe` drucken, Pin in die Bohrungen stecken, passenden Wert als `pogo_bohrung` übernehmen.
   Erfahrungswert: P75-B1 sitzt bei **1,3 mm** im Presssitz (Lochprobe 2026-12-08, PLA, Bohrung senkrecht gedruckt) – das ist der Standardwert.
   Gedruckte Löcher unter 2 mm fallen 0,2–0,4 mm kleiner aus als konstruiert. Passt der Pin in der flachen Reihe (3 mm), aber nicht in der hohen (11 mm),
   liegt es an der Führungslänge, nicht am Durchmesser. Alternativ die Bohrungen der Basis mit einem 1,0- oder 1,1-mm-Bohrer (Stiftenklöbchen, von Hand) nachbohren.
2. `magnetprobe` drucken, zwei gestapelte Magnete einsetzen; die kleinste Tasche, in die sie ohne Gewalt ganz hineingehen, bestimmt `magnet_zugabe_d` (Tasche minus 5,0 mm).
3. Basis aufrecht drucken (keine Stützen nötig), Deckel mit der Oberseite nach unten, Boden flach.
   Magnete per **Druckpause** einlegen (OpenSCAD meldet die Höhen im Konsolenfenster, Standardwerte):
   Basis bei Z = 18,4 mm, Deckel bei Z = 5,6 mm (Tasche Ø 5,4 × 2,1 mm) – jeweils vor der ersten Lage über der Tasche (in der Slicer-Vorschau prüfen).
   Die Pausenhöhen hängen nur von `magnet_wand` und der Bauteilhöhe ab, nicht vom Taschendurchmesser.
   Je Tasche zwei 5 × 1 mm gestapelt; Polung so wählen, dass Deckel und Basis sich anziehen (Magnete vorher aneinander markieren).
4. Pogo-Pins von oben einpressen, bis die Spitze ca. `pogo_ueberstand` (1,5 mm) über dem Fachboden steht; von unten mit einem Tropfen Sekundenkleber sichern.
5. LEDs von unten einsetzen.
6. Kabel durch den Ausgang führen, mit Kabelbinder durch die Schlitze im Boden sichern, Litzen an Pins und LEDs löten.
7. Deckel einsetzen, Filamentstift durchstecken, Enden leicht anschmelzen. Boden anschrauben.

### Offene Punkte

- Lötpads oben liegen außerhalb der Deckel-Aussparung: Decoder vor dem Anlöten der Litzen flashen
  (oder Deckel später an den Enden aussparen).
- Erst probedrucken: Passstifte (Ø ca. 1 mm) sind filigran; alternativ Stahlstifte vorsehen.
- Belegung der Test-LEDs mit dem Programmierpult festlegen (`led_texte`).
