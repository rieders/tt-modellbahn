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

- Höhe der Buchsenleiste und der JST-Stecker auf der T-Display-Rückseite nachmessen (`buchsenleiste_h`, `td_rueckseite`).
- Lage von BOOT/KEY (`taste_x`, `taste_quer`) am Board nachmessen.
- Probedruck: Passung von USB-Öffnung, Display-Fenster und Druckstiften.
