# Flash-Halterung

Halterung mit Pogo-Pins zum Programmieren und Testen von Platinen, konstruiert in OpenSCAD (parametrisch).

**Status:** Wagendecoder-Halterung mit Adapterplatine konstruiert und gegen das Layout Rev 1 geprüft (noch nicht gedruckt, Platine noch nicht bestellt).

## Inhalt

- `gehaeuse/` – 3D-Druck-Teile (OpenSCAD), Bauraum max. 220 × 220 mm
- [`hardware/`](hardware/README.md) – Adapterplatine (Pogo-Pins, LEDs, Buchse zum Pult)
- `tools/pruefe.py` – Kollisionsprüfung gegen die echten Bauteile des Layouts, STL-Export
- `docs/` – Dokumentation, Fotos, Aufbauanleitung

## Wagendecoder-Halterung

Datei: [`gehaeuse/flash_halterung_wagendecoder.scad`](gehaeuse/flash_halterung_wagendecoder.scad)

Ein Nadelbett: Die Platine liegt mit den Testpads nach unten im Fach der Basis, zwei Passstifte richten sie aus.
Fünf Pogo-Pins (P75) kontaktieren von unten 2 Gleispads und 3 UPDI-Pads (UPDI, GND, VCC). Sie sind in die [Adapterplatine](hardware/README.md)
eingelötet, die Basis führt nur ihre Köpfe. Die Adapterplatine steht auf Säulen der Bodenplatte.
Der Klappdeckel drückt die Platine auf die Pins, zwei Magnetpaare halten ihn zu. Die Magnete sitzen verdeckt hinter 0,4 mm Wand (Einbau per Druckpause).
Optional gibt es rastende Schnapphaken links und rechts (`schnapper = true`), falls die Magnetkraft gegen die fünf Pogo-Pins nicht reicht.
Vorn sitzen 4 Test-LEDs (optional), hinten die 10-polige Buchse (Molex Mini-SPOX) für das Kabel zum Programmierpult (Lok-Teststand).

**Flashen mit angelöteten Litzen:** Der Deckel ist über den Lötpads beider Enden ausgespart (2,5 mm hoch). Die Litzen von A1–A4
und GlB laufen nach vorn, die von GlA, VS, GND und V+ nach links heraus. Litzen vor dem Schließen flach in diese Richtungen legen.

![Zusammenbau mit geöffnetem Deckel](docs/zusammenbau.png)

*Zusammenbau, Deckel geöffnet*

![Druckplatte: Basis, Deckel, Boden](docs/druckplatte.png)

*Druckteile in Druckposition: Basis aufrecht, Deckel mit der Oberseite nach unten, Boden flach*

### Kopplung an das Layout

Platinenmaße, Passlöcher, Pad-Positionen und Bauteilzonen stehen **nur** in
[`wagendecoder/hardware/wagendecoder_mass.scad`](../wagendecoder/hardware/wagendecoder_mass.scad).
Die Halterung bindet diese Datei ein und passt Fach, Pins, Passstifte und Deckelaussparungen automatisch an.
Die Adapterplatine liest dieselbe Datei. Sie setzt Testpads auf der Unterseite voraus (`pads_unten = true`).

### Teile ausgeben

In OpenSCAD die Variable `teil` setzen (oder im Customizer wählen):

| `teil` | Inhalt |
|---|---|
| `zusammenbau` | Vorschau mit Platine, Pins und LEDs; `deckel_winkel` klappt den Deckel auf |
| `druckplatte` | Basis, Deckel, Boden in Druckposition |
| `basis`, `deckel`, `boden` | Einzelteile als STL |
| `loetlehre` | Block, der die Pogo-Pins beim Einlöten auf gleicher Höhe hält |
| `lochprobe` | Probeleiste mit Bohrungen 1,2–1,9 mm für die Pogo-Führung, zweireihig: volle Führungslänge (11 mm) und flache Stufe (3 mm) |
| `magnetprobe` | Probeleiste mit offenen Magnettaschen Ø 5,2–5,6 mm (`magnet_d` + 0,2 … 0,6), Tiefe wie in Basis/Deckel, Lochabstand 8 mm |

Basismaße bei den Standardwerten: ca. 72 × 39 × 19 mm (+ 6 mm Deckel, + 2 mm Boden).

### STL-Dateien

In `gehaeuse/` liegen `flash_halterung_basis.stl`, `_deckel.stl`, `_boden.stl`, `_loetlehre.stl` und `_lochprobe.stl`.
Neu erzeugen: `python -I tools/pruefe.py --stl`.

### Prüfungen

Die Datei bricht mit einer Fehlermeldung ab, wenn z. B. ein Pad oder Passloch außerhalb der Platine liegt,
die Adapterplatine nicht zu Testpads, LEDs oder Rückwand passt, die Magnettasche nicht in Decke oder Deckel passt, die Rastnase zu tief für die Wand ist oder ein Teil größer als das Druckbett ist.
Geprüft mit OpenSCAD 2021.01: alle Teile rendern ohne Warnungen und sind geschlossen (manifold);
Deckel und Basis überschneiden sich weder geschlossen noch beim Öffnen (60°, 100°, 120°),
die Platine passt ins Fach und kollidiert nicht mit dem Deckel. Mit Schnapphaken: geschlossen kein Überschnitt, die Nasen greifen in die Nuten.
Magnettaschen: Hohlraum und 0,4-mm-Wand in Basis und Deckel nachgemessen.

Kollisionsprüfung (`python -I tools/pruefe.py`), Stand 2026-12-23 alle ohne Schnittvolumen:

- Deckel und Basis ↔ Decoder mit den echten Bauteilquadern aus `wagendecoder/hardware/wagendecoder_bauteile.scad`
- Deckel ↔ Lötstellen (1,5 mm hoch) und Litzen (Ø 1 mm)
- Basis und Boden ↔ bestückte Adapterplatine mit Pogo-Pins, LEDs und Lötstellen; Basis ↔ Boden

An den Panel-Stegen (x = 14,1 und 44,5 mm, beide Längskanten) hat das Fach Freistiche von 0,4 mm für Stegreste.

### Pogo-Pins

| Parameter | Standard | Bedeutung |
|---|---|---|
| `pogo_laenge` | 16,5 | Gesamtlänge P75 |
| `pogo_bohrung` | 1,6 | Führungsbohrung im Fachboden, der Pin muss leicht gleiten (Presssitz laut Lochprobe: 1,3 mm in PLA) |
| `pogo_ueberstand` | 1,5 | Überstand der Spitze über dem Fachboden (genutzter Federweg) |
| `pogo_loet` | 1,0 | Überstand des Pin-Endes unter der Adapterplatine |
| `litze_h` | 2,5 | Höhe der Deckelaussparungen über den Lötpads |
| `passstift_stahl` | false | `true`: Stahlstifte Ø 1,0 × 17 mm in S1/S2 der Adapterplatine statt gedruckter Passstifte |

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
| 1 | Adapterplatine mit Buchse Molex Mini-SPOX 22-05-7105 | siehe [`hardware/`](hardware/README.md) |
| 5 | Pogo-Pin P75-B1 | in die Adapterplatine gelötet |
| 8 | Neodym-Magnet 5 × 1 mm | je Tasche 2 gestapelt (4 Taschen), Polung beachten |
| 4 | LED 3 mm, 4 × 470 Ω | optional (Rev M steuert sie nicht an) |
| 4 | Senkschraube M2 × 6 | Boden |
| 1 | Stück 1,75-mm-Filament, ca. 75 mm | Scharnierstift, Enden anschmelzen |
| 1 | Kabel 10-adrig, 2 × Molex 50-37-5103, 20 × Crimpkontakt 08-70-1040 | 1:1 belegt, siehe [Kabel zum Pult](#kabel-zum-pult) |

### Kabel zum Pult

Verbindet J1 der Adapterplatine mit J6 der Trägerplatine Rev M. An beiden Enden sitzt das Mini-SPOX-Gehäuse 50-37-5103.

- **Belegung 1:1:** Kontakt 1 an Kontakt 1 usw., nach der eingeprägten „1“ am Gehäuse. Vor dem ersten Einstecken durchmessen:
  Vertauscht läge Gleisspannung auf UPDI oder VCC. An der Rev M sind Pin 6–9 offen, ohne Test-LEDs reichen die Adern 1–5 und 10.
- **Litze:** AWG 28–22 (0,08–0,35 mm²), Isolierung höchstens 1,9 mm. Gleisadern 0,22 mm² (AWG 24).
- **Zugentlastung nötig:** Ab 9 Polen hat das Gehäuse keine Rastnasen (Molex-Zeichnung SD-5264-N), der Stecker hält nur durch Reibung.
  Kabel an beiden Enden abfangen, z. B. mit Kabelbinder oder Schelle, und beim Ziehen am Gehäuse anfassen, nicht an den Litzen.
- **Crimpzange nötig** für offene Crimphülsen (Leiter- und Isolationscrimp). Zangen für Aderendhülsen oder isolierte Kabelschuhe gehen nicht.
  Original ist die Molex 63811-5200 (AWG 28–22, abisolieren 3,3–3,8 mm). Eine einfache Zange für JST/Dupont AWG 28–20 sollte reichen,
  für diesen Kontakt aber nicht belegt: erst Probecrimps machen und kräftig daran ziehen.
- **Lage in der Halterung:** Die Öffnung passt unverändert. Die Buchse sitzt 1 mm hinter der Außenwand, der Stecker steht 4 mm heraus.

### Aufbau

1. Lochprobe bei Bedarf drucken: Der Pin muss in `pogo_bohrung` (1,6 mm) leicht gleiten. Gedruckte Löcher unter 2 mm fallen 0,2–0,4 mm kleiner aus;
   sonst Wert erhöhen oder nachbohren.
2. `magnetprobe` drucken, zwei gestapelte Magnete einsetzen; die kleinste Tasche, in die sie ohne Gewalt ganz hineingehen, bestimmt `magnet_zugabe_d` (Tasche minus 5,0 mm).
3. Basis aufrecht drucken (die Decke ist innen eine Brücke von ca. 35 mm; je nach Drucker Stützen setzen), Deckel mit der Oberseite nach unten, Boden flach.
   Magnete per **Druckpause** einlegen (OpenSCAD meldet die Höhen im Konsolenfenster, Standardwerte):
   Basis bei Z = 18,4 mm, Deckel bei Z = 5,6 mm (Tasche Ø 5,4 × 2,1 mm) – jeweils vor der ersten Lage über der Tasche (in der Slicer-Vorschau prüfen).
   Die Pausenhöhen hängen nur von `magnet_wand` und der Bauteilhöhe ab, nicht vom Taschendurchmesser.
   Je Tasche zwei 5 × 1 mm gestapelt; Polung so wählen, dass Deckel und Basis sich anziehen (Magnete vorher aneinander markieren).
4. Adapterplatine bestücken, Pogo-Pins mit der Lötlehre einlöten ([Anleitung](hardware/README.md#aufbau)).
5. Adapterplatine auf die Zapfen der Bodenplatte setzen, Basis darüberschieben (Pins gleiten in die Führungen), mit 4 × M2 verschrauben.
6. Probe: Die Spitzen stehen 1,5 mm über dem Fachboden und federn frei.
7. Deckel einsetzen, Filamentstift durchstecken, Enden leicht anschmelzen.

### Offene Punkte

- Erst probedrucken: Passstifte (Ø ca. 1 mm) sind filigran; alternativ `passstift_stahl = true`.
- Belegung der Test-LEDs mit dem Programmierpult festlegen (`led_texte`).
