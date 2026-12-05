# Sound für den Lichtknoten

Klänge für zwei DFPlayer Mini am ESP32 des Lichtknotens. Die beiden DFPlayer sind
**zwei unabhängige Kanäle (A und B)**, die gleichzeitig spielen können.

## Konzept

- **Nur Einzeldateien, nichts vorgemischt.** Was zusammen klingen soll, setzt die
  Firmware zur Laufzeit aus Einzeldateien zusammen – nach Ablaufplänen und Szenen-Regeln.
- **Gruppen mit Varianten:** Gleichartige Klänge (z. B. 13 Vogelrufe, 3 Ausrufe)
  liegen fortlaufend nummeriert in einem Ordner; die Firmware wählt zufällig.
- **Kanal A** – Lautsprecher **in Schmiedenähe** (Schmied-Gag, Feuer der Esse, Vögel).
  **Kanal B** – Bahnhof (Durchsagen, Vögel).
- **Vorrang: Durchsage > Gag > Hintergrund.** Ein Ablauf belegt seine Kanäle für seine
  ganze Dauer. Ein höherer Vorrang gibt nur den Kanal frei, den er selbst braucht – der
  andere Kanal spielt weiter. Hintergrund-Szenen nutzen nur freie Kanäle.
- **Lichtereignisse** (Esse aus, Licht aus …) stehen im selben Ablaufplan wie die Klänge.

## Dateien

| Datei | Inhalt |
|---|---|
| `klaenge.yaml` | Alle Einzeldateien: Gruppen, Varianten, Ordner, empfohlener Kanal |
| `ablauf.yaml` | Ablaufpläne (Kanal, Gruppe, Startversatz in ms, Lichtereignisse), Hintergrund-Szenen, Vorrang, Vorschau |
| `erzeuge.py` | Pipeline: erzeugt alle Dateien, prüft die Abläufe, schreibt Tabellen und Vorschau |
| `klangsynthese.py` | Prozedurale Geräusche: Vögel, Feuer, Amboss, Fehlschlag, Hammer fällt, Tür, Gong |
| `vorschau.py` | Simuliert die Kanalsteuerung und mischt die Stereo-Vorschau |

Sprache kommt aus Piper (Stimme `de_DE-thorsten-medium`, CC0), Geräusche werden
synthetisch erzeugt – keine fremden Aufnahmen, keine Lizenzfragen.

## Ausgabe (`ausgabe/`, nicht eingecheckt)

| Pfad | Inhalt |
|---|---|
| `sd/NN/NNN_name.mp3` | SD-Karten-Inhalt, **auf beide Karten identisch kopieren** |
| `sound_map.csv` | Alle Dateien mit Ordner, Nummer, Länge (ms), empfohlenem Kanal |
| `firmware/sound_map.h` | Dateien und Gruppen als C-Tabellen |
| `firmware/ablauf.h` | Ablaufpläne, Szenen, Vorrang, Lichtereignisse als C-Tabellen |
| `vorschau.wav` | 2 min Stereo zum Probehören: **A = links, B = rechts** |
| `vorschau.txt` | Zeitleiste der Vorschau inkl. Lichtereignissen und Abbrüchen |

Die Header gehören ins **private** Firmware-Repo (`tt-firmware`), nicht hierher.

## Aufruf

Unter Windows/Norton nie die `.exe`-Starter aus `.venv\Scripts\` benutzen, immer `python -m`:

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install piper-tts pyyaml numpy
.venv\Scripts\python.exe -m piper_tts.download_voices --download-dir .cache/stimmen de_DE-thorsten-medium
.venv\Scripts\python.exe erzeuge.py
.venv\Scripts\python.exe erzeuge.py --firmware-ziel ..\..\tt-firmware\lichtknoten\esp32\include
```

Für MP3 muss `ffmpeg` im PATH liegen; sonst schreibt die Pipeline WAV (spielt der DFPlayer auch).

## DFPlayer-Hinweise

- **Startverzögerung ca. 0,1–0,3 s** zwischen Befehl und hörbarem Klang. Die Pipeline
  berücksichtigt das:
  - Startversätze in `ablauf.yaml` meinen den Zeitpunkt des Play-Befehls. Ein neuer
    Befehl bricht die laufende Datei sofort ab – `erzeuge.py` warnt, wenn ein Schritt
    früher als *Vorgänger + Länge + 300 ms* kommt, und nennt den frühesten Zeitpunkt.
  - Lichtereignisse werden in `ablauf.h` um `LICHT_VORHALT_MS` (200 ms) verschoben,
    damit Licht und hörbarer Klang zusammenpassen.
  - Eine Szene/Firmware sollte einen Kanal erst nach *Start + Länge + Verzögerung* als
    frei betrachten (oder den BUSY-Pin auswerten).
- **Lautsprecher von Kanal A in Schmiedenähe** – der Gag und das Feuer der Esse
  spielen dort, sonst klingt der Schmied „vom Bahnhof“.
- SD-Karte FAT32, Ordner `01`…`99`, Dateien `001`…`255` (Befehl „Ordner/Datei spielen“).
  Die Dateinamen nach der Nummer sind nur zur Orientierung.
- MP3 ohne ID3-Tags, 44,1 kHz mono, 128 kbit/s.
- Lautstärke in `ablauf.yaml` in Prozent, in `ablauf.h` als DFPlayer-Wert 0–30.
- Kanal A teilt sich Feuer und Vögel: Solange das Feuer knistert, singen die Vögel auf B.

## Ablaufplan-Format (Kurzform)

```yaml
ablaeufe:
  schmied_gag:
    vorrang: gag
    schritte:
      - { t: 0,     kanal: A, gruppe: hammer_serie }
      - { t: 14100, licht: esse_aus }
szenen:
  voegel: { gruppe: vogel, kanaele: [A, B], pause_ms: [3000, 20000], lautstaerke_prozent: [45, 90] }
  feuer:  { gruppe: feuer, kanaele: [A], pause_ms: [300, 3000], lautstaerke_prozent: [55, 80], bedingung: esse_an }
```
