# Licht- und Soundknoten BiDiB – Konzept Rev 2

Stand 2026-12-23 · **Entwurf, zurückgestellt** · Rev 2 wird unbestückt bestellt und von Hand gelötet.

> **Zurückgestellt (23.12.2026):** Rev 2 wird erst nach Aufbau und Test von Rev 1 weiterentwickelt und ist nicht
> Teil der Sammelbestellung. Die Fragen am Ende bleiben bis dahin offen.

## Ausgangslage Rev 1 (v1.0)

Grundlage: Unterlagen des Rev-1-Pakets (Schaltungsübersicht, Stückliste, Layout) und Firmware-Pinbelegung.
Rev 1 ist in Fertigung bzw. im Aufbau, **echte Betriebserfahrungen gibt es noch keine** – die Punkte unten
stammen aus der Durchsicht von Schaltung und Layout. Wenn du beim Aufbau von Rev 1 schon etwas bemerkt hast,
bitte ergänzen.

| Block | Rev 1 |
|---|---|
| Platine | 160 × 100 mm, 2 Lagen, 1,6 mm, Handlötung (0805, SOT-23, DIP, ein TSSOP-28) |
| BiDiBus | 2 × RJ45 1:1 durchgeschleift, MAX3085 (DIP-8), SM712, TERM-Jumper 120 Ω; Bus-VCC unbenutzt |
| Steuerung | Arduino Nano (BiDiB-Knoten) ↔ I²C über BSS138-Pegelwandler ↔ ESP32 DevKit 30 Pin |
| Licht | 8 WS2812-Stränge über 2 × 74AHCT125 (DIP-14) und 330 Ω; 16 Einzel-LEDs über PCA9685PW (TSSOP-28), gemeinsame Anode +5 V, 1 kΩ |
| Sound | 2 × DFPlayer Mini (Schmiede, Bahnhof), je 8-Ω-Lautsprecher |
| Schalten | Nebler und Lüfter: AO3400A (SOT-23) low-side, 1N5819 Freilauf |
| Versorgung | nur 5 V / max. 4 A an Schraubklemme J3, 1000 µF, grüne LED |

## Änderungen für Rev 2

### 1. Versorgung aus 15 V als Bestückungsoption (Hauptpunkt)

Rev 2 bekommt zwei Eingänge. Bestückt wird **genau einer**, die Wahl trifft man mit einer Lötbrücke:

- **A – 5 V direkt** wie Rev 1: Schraubklemme, Sicherung, Verpolschutz.
- **B – 12–18 V (Anlage 15 V):** Step-down-Regler auf der Platine, 5 V / 4 A.

Strombedarf: WS2812 bis 3,0 A (Firmware-Grenze `MAX_STROM_MA`), ESP32 + Nano + DFPlayer + PCA9685 ca. 0,5 A,
Nebler/Lüfter am 5-V-Netz bis zusammen ca. 0,5 A → **Regler für 4–5 A**.

| Variante B | Vorteil | Nachteil |
|---|---|---|
| **B1 (Vorschlag): LM2678S-5.0** (TO-263-7, 5 A, fester 5-V-Ausgang, 260 kHz), Drossel 22 µH/≥ 6 A als THT-Ringkern oder großes SMD (12 × 12 mm), Schottky SS54 (SMC), Elkos THT | gut handlötbar (große Pins, Lasche auf Kupferfläche), wenige Teile, 5 A mit Reserve | Lasche braucht kräftigen Lötkolben; Kühlfläche auf der Platine nötig (ca. 15 × 15 mm beidseitig) |
| B2: Modulplatz für fertiges Step-down-Modul (z. B. XL4015-Modul 5 A, Pololu D36V50F5) mit Stiftleisten | einfachst, ausgetauscht in Minuten | Module ohne festes Raster/Pinout (je Hersteller anders), Qualität schwankt, höher |
| B3: Traco/Recom-THT-Wandler (TSR 2, R-78) | 3 Pins, kein Layoutaufwand | nur 2 A – reicht nicht für 3 A WS2812 |

Schutz am Eingang (beide Varianten):

- Sicherung 5 A: Polyfuse THT oder Kfz-Flachsicherung.
- TVS-Diode, bei A SMBJ5.0A, bei B SMBJ20A (SMB, handlötbar).
- Verpolschutz, bei B Schottky in Reihe (bei 15 V ist der Verlust unkritisch). Bei A klemmt die TVS-Diode, die Sicherung löst aus.

### 2. Absicherung der WS2812-Stränge

Rev 1 speist alle acht Stränge direkt aus +5 V. Ein Kurzschluss im Kabel zu einem Haus zieht dann bis 4 A
durch dünne Litzen. **Vorschlag:** je Strang eine Polyfuse 0,75–1,1 A (1206 oder THT radial) in der 5-V-Leitung der Klemme.

### 3. Sound: DFPlayer behalten oder I²S?

Für Rev 2 vorgemerkt war: I²S (MAX98357A) statt DFPlayer, damit beliebig viele Klänge gleichzeitig laufen.

- **Gehäuse:** Der MAX98357A ist nur als QFN/WLP lieferbar, als Bauteil also nicht handlötbar → nur als fertiges Modul (z. B. Adafruit 3006, Stiftleiste).
- **Pins:** I²S braucht 3 Pins, die Klänge brauchen eine SD-Karte am SPI (weitere 4 Pins). Am DevKit sind fast alle Pins belegt: 8 Stränge, 2 × I²C, 2 × UART, Nebler, Lüfter. Frei sind nur 0/2/12 (Boot-Pins) und die reinen Eingänge 34/36/39. Die Belegung müsste also neu verteilt werden.
- **Firmware:** Die Klang-Pipeline (`sound/`) erzeugt heute DFPlayer-Dateien und Header. I²S bedeutet einen eigenen Mischer im ESP32 und eine neue Ablage der Klänge.

**Vorschlag:** Rev 2 bleibt bei **2 × DFPlayer** (Firmware und Klang-Pipeline sind fertig). I²S kommt in eine spätere
Revision bzw. auf einen eigenen Soundknoten. Zusätzlich auf Rev 2:

- Versorgungsfilter je DFPlayer: Ferrit in Reihe, dazu 220 µF und 100 nF, gegen Brummen durch WS2812-Ströme und ESP32-WLAN.
- Masse der Lautsprecherausgänge getrennt bis zum DFPlayer führen. SPK1/SPK2 sind Brückenausgänge und dürfen **nicht** an GND – Hinweis auf den Druck.

### 4. Kleinere Punkte aus der Durchsicht

| Punkt | Rev 1 | Rev 2 |
|---|---|---|
| Befestigung | 3 Löcher (H1–H3), unsymmetrisch | 4 × M3 in den Ecken, Raster für das Gehäuse |
| Nebler/Lüfter | AO3400A SOT-23, bis ca. 2 A, Freilauf DO-41 | bleibt, zusätzlich Gate-Pulldown prüfen (vorhanden: 10 k); Ausgang optional auf **15 V** umsteckbar (Lötbrücke), falls Nebler 12 V brauchen |
| Status | grün 5 V, gelb BiDiB | zusätzlich blaue LED am ESP32 (WLAN/Freischaltung), alle LEDs 3 mm THT |
| ESP32-Zugang | USB-Buchse innen | USB-Buchse von Nano und ESP32 zur Gehäusekante ausrichten (Firmware-Update ohne Öffnen) |
| Beschriftung | Text nahe Rand/Pads | Klemmenbelegung vollständig auf den Druck, DRC ohne Beschriftungswarnungen |
| Werkzeug | eigener Autorouter (KiCad 7) | KiCad 10, Skriptkette wie Wagendecoder/Lokpuffer (Schaltung in Python, Freerouting, DRC, Gerber per kicad-cli) |
| BiDiBus-Treiber | MAX3085 DIP-8 | bleibt (DIP, langsam, 1/8 UL) |
| Pegelwandler | 74AHCT125 DIP-14, BSS138 SOT-23 | bleiben |

### 5. Ausdrücklich nicht in Rev 2

- Nano + ESP32 zu einem Controller zusammenlegen: Das wäre eine neue BiDiB-Firmware, also viel Aufwand ohne Nutzen für die Anlage.
- Bus-VCC aus dem BiDiBus nutzen: Das liefert zu wenig Strom, und die Norm erlaubt es nur begrenzt.

## Bauteilregeln (Handlötung)

- THT oder SMD ≥ 0805; Transistoren/Schutzdioden SOT-23 bzw. SMB/SMC; ICs DIP, SOIC oder TSSOP (PCA9685) – **kein QFN/DFN**.
- Spannungswandler: Schaltregler im TO-263/TO-252 mit großer Drossel (B1) oder THT-Modul (B2).
- Bezug: Reichelt bzw. LCSC (in die JLCPCB-Bestellung gelegt). Stückliste mit beiden Quellen, wo möglich.

## Ablauf nach Freigabe

1. Schaltplan aus Python (KiCad 10), ERC.
2. Layout 160 × 100 mm (gleiches Maß wie Rev 1, Gehäuse passt weiter) mit Kühlfläche für den Regler, DRC.
3. Gerber, Stückliste (Reichelt/LCSC), `docs/aufbau.md` mit Lötreihenfolge.
4. Rev-1-Unterlagen (Schaltungsübersicht, Stückliste, Gerber, KiCad) als `hardware/rev1/` ins Repo übernehmen –
   **ohne** den Firmware-Ordner des Pakets (Firmware bleibt privat).

## Zur Freigabe

1. Versorgung: **B1 LM2678S-5.0** (Vorschlag), B2 Modulplatz oder beide Footprints?
2. Polyfuse je WS2812-Strang: ja/nein?
3. Sound: Rev 2 bei **2 × DFPlayer** bleiben, I²S später?
4. Nebler-Ausgang wahlweise 15 V (Lötbrücke): ja/nein? Welche Spannung brauchen deine Nebler und der Lüfter?
5. ~~Rev-1-Unterlagen übernehmen?~~ Erledigt: [`hardware/rev1/`](../hardware/rev1/) (ohne Firmware).
6. Gibt es schon Erfahrungen aus dem Aufbau von Rev 1, die hinein sollen?
