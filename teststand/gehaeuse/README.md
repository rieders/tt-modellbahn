# Pult-Gehäuse Lok-Teststand

Parametrisches Pult-Gehäuse (OpenSCAD) für die [Trägerplatine T-Display S3](../hardware/traeger_tdisplay/README.md).
Die Platine liegt parallel zur schrägen Front.

![Zusammenbau](../docs/pult_zusammenbau.png)

| Datei | Inhalt |
|---|---|
| `pult.scad` | Gehäuse: Wanne, Deckel, Druckstifte, Knopf; Kollisions- und Druckbett-Prüfung |
| `traeger_mass.scad` | **erzeugt** aus der `.kicad_pcb`: Kontur, Löcher, T-Display-Lage, Bauteil-Hüllquader, Stecker- und LED-Positionen |
| `tools/pcb_mass.py` | erzeugt `traeger_mass.scad` (KiCad-Python) |
| `tools/pruefe.py` | Kollisionsprüfung, PNG-Vorschauen, STL-Export |
| `pult_module.scad` | Gehäuse für die [Trägerplatine Rev M](../hardware/traeger_module/README.md) (Modulvariante), abgeleitet von `pult.scad` |
| `traeger_module_mass.scad` | **erzeugt** aus `traeger_module.kicad_pcb` |
| `pult_module_kabel.scad` | nur Prüfung: gesteckte Stecker und Kabel zwischen Pult Rev M und angedockter Flash-Halterung |
| `flash_halterung_teile.scad` | reicht die Druckteile der Flash-Halterung an `pult_module_kabel.scad` weiter |
| `tools/pcb_mass_module.py` | erzeugt `traeger_module_mass.scad` (KiCad-Python), Bauteilhöhen mit gesteckten Modulen in `HOEHEN` |

## Ablauf nach Layoutänderungen

```
"C:\Program Files\KiCad\10.0\bin\python.exe" -I tools\pcb_mass.py
python -I tools\pruefe.py --bilder      # Kollisionen + PNGs nach ../docs/
python -I tools\pruefe.py --stl         # STLs nach stl/ (nicht im Repo)
```

Die Positionen von Klemmen, DC-Buchse, JST-Steckern (Flash-Halterung, UPDI, Qwiic, Encoder), LEDs und DRV8874 kommen direkt aus dem Layout.
Das Gehäuse zieht beim Routen also automatisch nach.
Bauteilhöhen stehen in `HOEHEN` in `pcb_mass.py`. Sie sind Datenblatt- oder Schätzwerte; beim Bestellen prüfen.

## Aufbau

- **Wanne:** Boden waagrecht, Wände rechtwinklig zur Platine. Dadurch stehen Buchsen und Klemmen rechtwinklig zur Wand.
  - 4 Dome mit M3-Einschmelzmuttern für H1–H4.
  - Stützsäule ohne Schraube unter der Ecke links vorn. Sie fängt den Druck auf BOOT/KEY ab.
  - 2 Deckeldome vorn.
  - Öffnungen: USB-C 14 × 8 mm links, DC-Buchse und 3 Schraubklemmen hinten, Flash und UPDI rechts, Qwiic vorn.
  - Rechts angesetzt: Andockmulde für die [Flash-Halterung](../../flash-halterung/) mit Kabelauslass nach hinten und Griffmulde.
- **Deckel:** Display-Fenster (aktive Fläche + 0,5 mm + Lagetoleranz ±0,3 mm), Druckstifte BOOT/KEY in Führungsrohren, Drehencoder EC11 (M7, Verdrehnase), Lichtschächte für die 3 LEDs, Schraubendreher-Löcher über den Klemmen, Lüftungsschlitze über dem DRV8874, eingeprägte Beschriftung.
- **Verschraubung:**
  - Vorn: 2 × M3 Senkkopf in die Deckeldome.
  - Hinten: 2 × M3 lang durch Deckel und H1/H2 in die Einschmelzmuttern der Platinendome. Die Deckelrohre drücken dabei die Platine an.
  - H3/H4: kurze M3 von oben.

## Wichtige Parameter (`pult.scad`)

| Parameter | Standard | Bedeutung |
|---|---|---|
| `neigung` | 17,5° | Neigung von Front und Platine (15–20°) |
| `buchsenleiste_h` | 8,5 mm | Höhe der Buchsenleisten unter dem T-Display (**nachmessen**) |
| `td_rueckseite` | 3,5 mm | höchstes Bauteil auf der T-Display-Rückseite |
| `td_tol` | 0,3 mm | Lagetoleranz T-Display |
| `taste_x` | 4,0 mm | Tastenmitte BOOT/KEY ab USB-Kante (nachgemessen 2026-12-10) |
| `taste_quer` | `td_b / 2 - 2.5` ≈ 10,26 mm | Tastenmitte ab Board-Mitte; 2,5 mm bis zur Längskante (nachgemessen) |
| `stift_d` / `stift_loch` | 2,3 / 2,9 mm | Druckstift und Führungsbohrung: 0,3 mm FDM-Untermaß, gedruckt ca. 0,3 mm Luft |
| `rohr_d` | 4,6 mm | Führungsrohr außen; `assert` prüft Längskante und Displayglas |
| `enc_bohrung` / `taster_loch` | 7,6 / 7,4 mm | Bohrungen für M7-Drehgeber und 7-mm-Taster, inkl. FDM-Untermaß |
| `usb_b` × `usb_h` | 14 × 8 mm | USB-Öffnung |
| `enc_pos` | (80,5, 32,5) | Achse Drehgeber KY-040, Lötseite frei von J9 |
| `ky_dreh` | 90° | KY-040-Stiftleiste nach links (nach vorn träfe der Stecker den Lichtschacht von D16) |
| `einsatz_d` / `einsatz_t` | 4,0 / 6,0 mm | Bohrung für M3-Einschmelzmutter |

## Prüfungen

- **Druckbett 220 × 220 mm:** Die Wanne misst mit Andockmulde 152 × 99 × 47 mm, der Deckel 107 × 88 mm. `assert` in `pult.scad` bricht ab, wenn ein Teil nicht passt.
- **Kollisionen (`tools/pruefe.py`):** Geprüft werden Deckel, Wanne, Encoder und Druckstifte gegen Platine und Bauteile, außerdem Deckel ↔ Wanne und Flash-Halterung ↔ Wanne.
  - Flächige Berührung zählt nicht.
  - Stand: **keine Kollision**.
- Vorschauen: [Zusammenbau](../docs/pult_zusammenbau.png), [hinten](../docs/pult_hinten.png), [Schnitt](../docs/pult_schnitt.png), [Wanne](../docs/pult_wanne.png), [Druckplatte](../docs/pult_druckplatte.png).

## Drucken

PETG oder PLA, 0,2 mm Schicht.
- Den Deckel mit der Sichtseite nach unten drucken. Die eingeprägte Schrift liegt dann auf dem Bett.
- Die Wanne auf dem Boden drucken.
- Den Knopf kopfüber drucken.
- Einschmelzmuttern M3 × 5,7 mit dem Lötkolben setzen.

## Offen

- `buchsenleiste_h`: Die Buchsenleiste mit 8,5 mm Höhe wird bestellt, danach nachmessen.
- `td_rueckseite`: Höhe des JST-Steckers auf der T-Display-Rückseite nachmessen.
- Probedruck: Passung von USB-Öffnung, Display-Fenster und Druckstiften.

## Variante Rev M: `pult_module.scad`

Für die [Trägerplatine Rev M](../hardware/traeger_module/README.md). Folgendes ist gleich wie bei `pult.scad`:
- Platinengröße, Befestigungslöcher und Neigung (17,5°)
- Lage des T-Display mit Display-Fenster und Druckstiften BOOT/KEY
- Knopf, Verschraubung und Andockmulde für die Flash-Halterung

| | |
|---|---|
| Vorschau | [Zusammenbau](../docs/pult_module_zusammenbau.png), [hinten](../docs/pult_module_hinten.png), [Schnitt](../docs/pult_module_schnitt.png), [Wanne](../docs/pult_module_wanne.png), [Druckplatte](../docs/pult_module_druckplatte.png) |
| Größe | Wanne 152 × 117 × 47 mm (mit Andockmulde), Deckel 107 × 107 × 26 mm; Flash-Halterung 72 × 39,4 mm. Jedes Teil passt auf 220 × 220 mm, Wanne und Deckel aber nicht zusammen auf eine Platte |
| Kollisionen Gehäuse | keine, einschließlich Gleistaster (`python -I tools/pruefe.py --modul`, Stand 2026-12-24) |
| Kabel zur angedockten Flash-Halterung | **kollidiert**, siehe [unten](#kabel-zur-flash-halterung-offen) |

**Abweichungen von Rev A:**
- **Frontstreifen 30 mm** statt 11 mm (`rand_v`). Darin sitzen:
  - **Drehgeber KY-040**: Modul am Deckel, Stiftleiste nach links, Dupont-Kabel zu J4.
  - **Bananenbuchsen A (rot) und B (schwarz)** im Abstand 19,05 mm, mit Litzen zu den Lötösen TP1/TP2.

  - **Gleistaster EIN (grün) und AUS (rot)**, siehe unten.

  Die Lichttest-Taster F0/F1 entfallen.
- **Gleistaster PBS-110 (M7):** links vorn, EIN links, AUS rechts daneben (Abstand 18,5 mm), Beschriftung darunter.
  - Sie sitzen auf 6,5 mm hohen Sockeln. Die Front fällt nach vorn ab; ohne Sockel wären dort nur ca. 16 mm Tiefe frei,
    der Taster braucht 20 mm. Mit Sockel bleiben 2,1 mm zwischen Lötfahnen und Boden (`assert` ≥ 2 mm).
  - Die Sockel sind innen hohl (Ø 14,4 mm, Mutter SW 10 mit Steckschlüssel), die Wand an der Bohrung bleibt 2,5 mm. Das ca. 8 mm lange Gewinde reicht also.
  - Bohrung `taster_loch` 7,4 mm wie in `pult.scad`. Abstand Tastermitte → Mitte der nächsten Bananenbuchse 14,4 mm.
  - Hüllkörper: Mutter/Körper Ø 11,6 × 14 mm, Lötfahnen Ø 8 bis 20 mm Tiefe, 5 mm Litzenbogen nach hinten. Gewinde und Körper am Teil nachmessen.
  - Verdrahtung: [`aufbau.md`](../hardware/traeger_module/docs/aufbau.md#gleistaster-grün--gleis-ein-rot--gleis-aus).
  - „A“ und „B“ stehen jetzt seitlich neben den Bananenbuchsen.
- **Taschen und Hauben** über Bauteilen, die höher sind als die Deckelunterseite (16,7 mm). Die Entscheidung fällt automatisch aus der Höhe:
  - Tasche (Deckel innen ausgedünnt, mindestens 0,8 mm Rest): C3 (17,5 mm) und LM2596-Modul (16,5 mm, Elkos 14 mm).
  - Haube (aufgesetzt): Q1 stehend (19 mm) und J4 mit Dupont-Stecker zum KY-040 (22,5 mm einschließlich Litzenbogen).
  - Keine Haube über J3: Die I2C-Stiftleiste ist im Pult eine Reserve ohne gesteckten Stecker (8,5 mm, Entscheidung 2026-12-22).
    Wer sie nutzt, braucht einen flachen Stecker oder einen angepassten Deckel.
  - Q1 liegend (ohne Haube) geht ohne Layout-Umbau nicht: Die Beinchen stehen in einer Reihe quer zur Platine, umgelegt
    läge das Gehäuse entweder über der Hinterkante oder auf F1 (13 mm) und D1/R1.

  Die Lage des Displays bleibt dadurch wie bei Rev A. Das LM2596-Modul steht 2,6 mm neben der T-Display-Platine und ca. 1 mm über der Displayoberfläche; die Tasche liegt außerhalb des Fensters.
- **LEDs (THT 3 mm):** Power (D2) und Gleis (D4, Duo-LED). Der Lichtschacht greift 2,5 mm über die LED-Kuppe. Beschriftung „POWER“ und „Gleis“.
- **Rückwand:** DC-Buchse „12–15 V“ und eine Gleisklemme „GLEIS“. Rechts Flash (Molex Mini-SPOX, Öffnung 28,5 mm breit, ab 0,5 mm unter der Platinenoberseite) und UPDI (JST-PH). Keine Qwiic-Öffnung.
- **Lüftung** über dem Pololu DRV8876.
- **Kleine Löcher** = Nennmaß + `fdm_plus` (0,3 mm):

  | Loch | Nennmaß | gedruckt |
  |---|---|---|
  | Schraube M3 | 3,2 mm | 3,5 mm |
  | Senkkopf | 6,0 mm | 6,3 mm |
  | LED-Schacht | 3,0 mm + 0,3 Luft | 3,6 mm |
  | Druckstift-Führung | 2,3 mm + 0,3 Luft | 2,9 mm |
  | Drehgeber M7 | 7,0 mm + 0,3 Luft | 7,6 mm |
  | Bananenbuchse | 6,0 mm | 6,3 mm |

  Die Bohrungen für die Einschmelzmuttern bleiben bei 4,0 mm.

**Ablauf nach Layoutänderungen an Rev M:**
```
"C:\Program Files\KiCad\10.0\bin\python.exe" -I tools\pcb_mass_module.py
python -I tools\pruefe.py --modul --bilder
python -I tools\pruefe.py --modul --stl      # STLs pult_module_*.stl nach stl/
```

### Kabel zur Flash-Halterung (offen)

Stecker an J6 und J1: Molex Mini-SPOX 22-05-7105 mit Gehäuse 50-37-5103 (seit 2026-12-26 statt JST-XH). Kabel 1:1, mit Zugentlastung,
weil das 10-polige Gehäuse nicht rastet; Aufbau und Crimpzange: [`flash-halterung/README.md`](../../flash-halterung/README.md#kabel-zum-pult).

Geprüft mit gesteckten Steckern nach Molex-Zeichnung und JST-Datenblatt und 8 mm Biegebereich der Litzen, gegen die echte Halterung statt des
Quaders 72 × 39 × 25 mm. Angenommene Lage: J1 der Halterung zeigt vom Pult weg.

![Draufsicht](../docs/pult_module_kabel_draufsicht.png)

[Schrägansicht](../docs/pult_module_kabel_schraeg.png)

| Prüfung (Ist-Zustand) | Ergebnis |
|---|---|
| Mini-SPOX an J6 | steht 0,9 mm aus der Wand: frei; in der Öffnung 0,55 mm Luft je Seite und 0,7 mm darunter |
| PHR-3 an J5 | steht 2,0 mm über die Buchse, 1,4 mm versenkt: frei |
| PHR-3 in der Wandöffnung | nur **0,1 mm** Luft je Seite in der Breite (8,0 zu 7,8 mm), gedruckt zu eng |
| Litzen an J6 (8 mm) ↔ Halterung | **Kollision**, 5,4 mm Überschneidung (Spalt 3,5 mm, Bedarf 8,9 mm) |
| Litzen an J5 (8 mm) ↔ Halterung | **Kollision**, 3,1 mm Überschneidung |
| Mini-SPOX an J1 ↔ Halterung, Muldenrand | frei, 4,8 mm über dem Rand; steht 4 mm aus der Halterung |
| Rundkabel Ø 6, Radius innen 10 mm | **Kollision**: braucht 16,9 mm vor der Pultwand, vorhanden sind 3,5 mm |
| Kabelauslass hinten | 10 mm breit und nach oben offen: reicht für Rundkabel, nicht für flach liegendes Flachkabel (ca. 12,7 mm). Er liegt aber an der Schmalseite, an der keine Buchse sitzt, und hilft daher nicht |
| Halterung in der Mulde | Halterung 39,4 mm, Mulde 39,4 mm: **kein Spiel** in der Breite; in der Länge 0,2 mm je Seite |

Varianten (`python -I tools/pruefe.py --modul --varianten`), noch nicht umgesetzt:

| Variante | Luft am Kabel | Wanne | Hinweis |
|---|---|---|---|
| a) Kanal 15 mm | −1,9 mm (Kollision) | 164 × 117 mm | zu schmal für Radius 10 mm |
| a) Kanal 18 mm | 1,1 mm (eng) | 167 × 117 mm | reichte nur für den kürzeren JST-XH-Stecker |
| a) Kanal 19,5 mm ([Bild](../docs/pult_module_kabel_variante_a.png), [schräg](../docs/pult_module_kabel_variante_a_schraeg.png)) | 2,6 mm | 168 × 117 mm | Weg 143 mm um die Halterung; rechts stehen Stecker und Kabel 17 mm über die Mulde hinaus |
| b) gedreht, Kanal 21 mm | 0,1 mm (Litzen, eng) | 170 × 117 mm | reichte nur für den kürzeren JST-XH-Stecker |
| b) gedreht, Kanal 23,5 mm ([Bild](../docs/pult_module_kabel_variante_b.png), [schräg](../docs/pult_module_kabel_variante_b_schraeg.png)) | 2,6 mm (Litzen) | 172 × 117 mm | Weg 37 mm, Radius innen nur 6,8 mm: lose Litzen statt Mantelkabel |
| b) gedreht, Kanal 23 mm, Mulde 24 mm nach hinten | 2,1 mm (Litzen) | 172 × 117 mm | Weg 21 mm, Radius innen 8,5 mm |

Variante c) (Kabel innen) ist nicht modelliert: J6 sitzt an der Platinenkante, für Stecker und Bogen müsste die Pultwand selbst ca. 16–18 mm nach rechts.
Wanne und Deckel würden entsprechend breiter.

Bei b) geht der Klappdeckel bei 60°, 100° und 120° frei auf. Die Pinreihen liegen sich dort gespiegelt gegenüber, das 1:1-Kabel macht also eine halbe Drehung.

**Offen (Rev M):**
- Entscheidung zur Kabelvariante; dabei auch die Wandöffnung für J5 (J6 ist erledigt) und die Muldenbreite um je ca. 0,3–0,5 mm je Seite vergrößern.
- Gleistaster nachmessen (Gewinde, Körper, Tiefe).
- `banane_loch`: Einbauloch der Bananenbuchsen laut Datenblatt bzw. nachmessen.
- Bauteilhöhen in `tools/pcb_mass_module.py` nachmessen, wenn die Teile da sind: Lötösen, PTC, Q1, Dupont-Stecker.
- Für die LEDs gilt eine Kragenhöhe von ca. 5,8 mm über der Platine (`led_kuppe_w`).

