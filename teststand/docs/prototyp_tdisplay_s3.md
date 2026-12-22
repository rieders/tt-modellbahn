# Prototyp Teststand mit LilyGO T-Display S3

Grundlage für Trägerplatine (`hardware/traeger_tdisplay/`) und Pult-Gehäuse (`gehaeuse/`).
Diese Datei ist die **verbindliche Pinbelegung**. Ändert sich etwas, zuerst hier nachziehen.

**Stand:** freigegeben (2026-12-06); Maße nachgemessen an V1.2 (2026-12-06)

## Board-Daten (offizielle LilyGO-Quellen)

Quellen: Repo [Xinyuan-LilyGO/T-Display-S3](https://github.com/Xinyuan-LilyGO/T-Display-S3).

- Schaltplan: `schematic/T_Display_S3.pdf`
- Pinmap: `image/T-DISPLAY-S3.jpg`
- 3D-Modelle: `dimensions/t-display-s3-pcb.stp` und `t-display-s3-full.stp`
- Pins: `examples/factory/pin_config.h`

Die Maße wurden aus den STEP-Dateien vermessen. Das LilyGO-Material trägt den Aufdruck „V1.0 22-5-18“.
Unterschiede zu **V1.2** sind nirgends offiziell dokumentiert. Die wichtigen Maße sind deshalb am eigenen V1.2-Board nachgemessen (siehe unten). Wo Messung und LilyGO-Modell abweichen, gilt die Messung.

Koordinaten: Blick auf die **Displayseite**, USB-C unten, y ab USB-Kante der Platine.

| Merkmal | Wert |
|---|---|
| Platine | **25,51 × 61,05 mm** (nachgemessen an V1.2; LilyGO-Modell 60,78 mm), 1,20 mm dick, Eckradius 1,0 mm |
| Länge mit USB-C | **ca. 64,5 mm**: Die USB-C-Buchse steht **ca. 3,5 mm** über die Platinenkante (nachgemessen an V1.2; LilyGO-Modell nur 1,20 mm) |
| Gesamthöhe | 9,88 mm. Davon liegen 6,38 mm von der Platine bis zur Glasoberfläche und 3,5 mm auf der Rückseite. |
| USB-C | an der Schmalseite y = 0, mittig, 8,95 mm breit, Mid-Mount zur Displayseite |
| Stiftleisten | 2 × 12 Pins im Raster 2,54 mm, Reihenabstand **22,86 mm** (9 × 2,54), nachgemessen an V1.2 |
| Pin 1 beider Leisten | auf der USB-Seite, **24,00 mm** ab Platinenkante (USB-Seite; gemessen 24,25 mm), Pin 1 → Pin 12 = 27,94 mm; Pin 12 bei 51,94 mm |
| Lage der Leisten | P1 links, P2 rechts; Reihen ca. 1,3 mm von der Längskante |
| Befestigungslöcher | 2 × Ø 1,9 mm, 3,12 mm vor dem Ende gegenüber USB, Abstand 20,02 mm |
| Displayglas | 25,95 × 49,87 mm, y = 6,66 … 56,53 mm |
| Aktive Fläche | 22,70 × 42,72 mm, y = 12,18 … 54,90 mm, mittig (170 × 320 px) |
| Tasten BOOT (GPIO0) / KEY (GPIO14) | **nicht seitlich**: Taster auf der Displayseite neben dem USB-C, Betätigung senkrecht zur Platine. Mitte jeweils ca. 3,5–4 mm von der Längskante, y ≈ 2,2 mm. Stößel 2,8 × 2,1 mm. |
| Taste RST | seitlich an der P1-Kante, y ≈ 10,3 mm, auf der Rückseite (zeigt zur Trägerplatine) |
| Antenne | Ende gegenüber USB, Bauteilfreiraum ab y ≈ 53,6 mm. Die Kupferlage ist nicht modelliert, **ab y ≈ 52 mm frei halten**. |

### Belegung der Stiftleisten

| Pin | P1 | P2 |
|---|---|---|
| 1 | 3V3 | +5V |
| 2 | GND | GND |
| 3 | GND | NC |
| 4 | NC | NC |
| 5 | GPIO16 | GPIO13 |
| 6 | GPIO21 | GPIO12 |
| 7 | GPIO17 | GPIO11 |
| 8 | GPIO18 | GPIO10 |
| 9 | GPIO44 | GPIO3 |
| 10 | GPIO43 | GPIO2 |
| 11 | GND | GPIO1 |
| 12 | GND | 3V3 |

Schaltplan und Pinmap stimmen überein.

**Intern belegt:**

- LCD (8080, GPIO 39–42, 45–48)
- LCD-Steuerung (5–9)
- Backlight 38
- Power-Enable 15
- Akku-ADC 4
- Tasten 0 und 14
- USB 19/20
- PSRAM/Flash

Frei an den Leisten sind GPIO 1, 2, 3, 10, 11, 12, 13, 16, 17, 18, 21, 43, 44.

### Versorgung über +5V-Pin (P2-1)

- **Rückspeisung in USB:** Der Pin hängt hinter der Schottky-Diode D3 (VBUS → +5V). Einspeisen ist laut LilyGO zulässig, in USB-VBUS wird nicht zurückgespeist.
- **Kein LiPo am T-Display:** Ohne USB verbindet Q4 den Akku direkt mit +5V. Der Akku läge dann an den 5 V der Trägerplatine.
- **GPIO15:** Bei Versorgung über den Pin muss die Firmware GPIO15 auf HIGH setzen (LCD/Peripherie). An USB geschieht das automatisch.

### Nachgemessen an V1.2 (2026-12-06)

| Maß | Messung V1.2 | LilyGO-Modell (V1.0) |
|---|---|---|
| Platine (ohne USB-Buchse) | 61,05 × 25,51 mm | 60,78 × 25,51 mm |
| USB-Platinenkante → Mitte Pin 1 | 24,25 mm | 24,00 mm |
| Pin 1 → Pin 12 | 27,94 mm | 27,94 mm (11 × 2,54) |
| Reihenabstand der Stiftleisten | 22,86 mm | 22,86 mm |
| Antennenkante → Mitte Pin 12 | 9,18 mm | 8,84 mm |
| Überstand USB-Buchse | ca. 3,5 mm | 1,20 mm |

Raster und Reihenabstand sind bestätigt. Die Längenmaße stimmen im Rahmen der Messgenauigkeit mit dem LilyGO-Modell überein (Abweichung 0,25–0,34 mm).
Die Einzelmaße 24,25 + 27,94 + 9,18 = 61,37 mm ergeben etwas mehr als die gemessene Länge von 61,05 mm, auch das liegt innerhalb der Messgenauigkeit.

**Festlegung:**

- **Footprint:** nach den offiziellen LilyGO-Werten. Pin 1 liegt 24,00 mm von der USB-Platinenkante, Raster 2,54 mm, Reihenabstand 22,86 mm.
- **Gehäuse:** Die Board-Lage bekommt **±0,3 mm Toleranz** (Taschen und Anschläge um 0,3 mm größer, Display-Fenster und Druckstifte entsprechend). Als Platinenmaß gilt 61,05 × 25,51 mm.
- **USB-Öffnung, großzügig:**
  - Die Buchse steht ca. 3,5 mm über (LilyGO-Modell: 1,2 mm).
  - Die Öffnung bekommt ca. 14 × 8 mm für den Stecker-Überwurf, plus die ±0,3 mm Lagetoleranz.
  - Die Vorderkante der Buchse liegt ca. 0,5 mm hinter der Wand-Außenfläche, damit der Stecker voll einrastet.
- **Antennen-Freiraum:** ab ca. 52 mm von der USB-Kante bis über das Platinenende hinaus (61,05 mm plus Zugabe), kein Kupfer.
- **Trägerplatine:** Die Buchse liegt oberhalb der Trägerplatine und braucht dort keinen Ausschnitt.

## Pinbelegung Trägerplatine

| GPIO | Leiste | Funktion | Richtung | Bemerkung |
|---|---|---|---|---|
| 1 | P2-11 | `I_SENSE` | analog | INA180-Ausgang, ADC1_CH0 (ADC1, weil ADC2 mit WLAN kollidiert) |
| 2 | P2-10 | `ENC_SW` | ein | Encoder-Taster, Pull-up + RC |
| 10 | P2-8 | `RC_RX` | ein | RailCom-Detektor → UART1 RX, 250 kBd |
| 11 | P2-7 | `DRV_nFAULT` | ein | Open-Drain, Pull-up 10 k |
| 12 | P2-6 | `DCC_EN` | aus | DRV8874 EN: 1 = treiben, 0 = Bremse (= RailCom-Cutout); Pull-down |
| 13 | P2-5 | `DCC_PH` | aus | DRV8874 PH, DCC-Signal per RMT; Pull-down |
| 16 | P1-5 | `ENC_A` | ein | PCNT, Pull-up + RC |
| 21 | P1-6 | `ENC_B` | ein | PCNT, Pull-up + RC |
| 17 | P1-7 | `UPDI_TX` | aus | UART2 TX, über 4,7 kΩ auf die UPDI-Leitung (SerialUPDI) |
| 18 | P1-8 | `UPDI_RX` | ein | UART2 RX, direkt an der UPDI-Leitung |
| 43 | P1-10 | `I2C_SCL` | | 4,7 k Pull-up; Qwiic-Stecker |
| 44 | P1-9 | `I2C_SDA` | | 4,7 k Pull-up; Qwiic-Stecker |
| 3 | P2-9 | Reserve | | Strapping-Pin (JTAG-Quelle), nur auf Testpad, nicht beschaltet |
| 0 / 14 | (Board) | Tasten BOOT / KEY | | Druckstifte im Deckel |

Zu GPIO43/44 (Wunsch Benutzer):

- GPIO43 ist U0TXD. Das ROM gibt beim Booten Text darauf aus.
- Liegt SCL auf 43, entstehen dabei keine gültigen Start-Bedingungen auf dem Bus. Deshalb SCL = 43 und SDA = 44.
- Geflasht und geloggt wird über natives USB (CDC), UART0 wird nicht gebraucht.

### I2C-Teilnehmer auf der Trägerplatine

| Adresse | Baustein | Aufgabe |
|---|---|---|
| 0x20 | TCA9555 (16 E/A) | Ausgänge siehe unten |
| 0x2F | MCP4017 (Digitalpoti 50 k, Rheostat) | Strombegrenzung der Endstufe (R_IPROPI) |

TCA9555, Port 0:

| Pin | Signal | Bemerkung |
|---|---|---|
| P00 | `DRV_nSLEEP` | Pull-down, d. h. nach dem Einschalten schläft die Endstufe |
| P01 | `REL_ROLLEN` | Relais angezogen = Rollenprüfstand, abgefallen = Programmiergleis |
| P02 | `LED_GLEIS` | gelb |
| P03 | `LED_FEHLER` | rot, LOW = an; über Doppeldiode BAT54A mit nFAULT ODER-verknüpft (GPIO11 bleibt reines nFAULT) |
| P04 | `VTGT_EN` | 3,3 V auf UPDI-VCC schalten, standardmäßig aus |
| P05–P07 | Reserve | |

TCA9555, Port 1:

| Pin | Signal | Bemerkung |
|---|---|---|
| P10–P13 | `TLED1`–`TLED4` | Test-LEDs der Flash-Halterung |
| P14 | `TASTE_F0` | Eingang: Lichttest-Taster F0 im Deckel, schaltet gegen GND (J6-1 / J6-5) |
| P15 | `TASTE_F1` | Eingang: Lichttest-Taster F1 im Deckel, schaltet gegen GND (J6-2 / J6-5) |
| P16–P17 | Reserve | auf J6, z. B. für einen Summer |

Die Taster sind 7-mm-Drucktaster (vorverdrahtet). Die Litzen werden direkt in J6 eingelötet, denn Stiftleiste plus Dupont-Buchse passt nicht unter den Deckel.
Als Pull-up dienen die internen 100-k-Pull-ups des TCA9555. `~INT` ist nicht angeschlossen, die Firmware fragt die Taster zyklisch ab (z. B. alle 20 ms, mit Entprellung).

Sicherer Zustand nach Reset: Die Expander-Ausgänge sind hochohmig. Dadurch ist nSLEEP = 0 und das Relais abgefallen (Programmiergleis).
Das Digitalpoti startet in Mittelstellung, das entspricht etwa 200 mA. Erst die Firmware schaltet die Endstufe frei.

## Steckbrett mit Modulen (aktueller Aufbau)

Statt der Trägerplatine werden fertige Module verdrahtet. Die GPIO-Nummern bleiben gleich,
GPIO1 misst aber den CS-Ausgang des DRV8876 statt eines INA180.

**Pololu DRV8876 (4037)**

| Pin am Modul | Anschluss | Bemerkung |
|---|---|---|
| EN | GPIO12 | 1 = treiben, 0 = Bremse (beide Gleisleitungen an GND) |
| PH | GPIO13 | DCC-Signal |
| nFAULT | GPIO11 | Open-Drain, kein Pull-up auf dem Modul. Der interne Pull-up des ESP32 genügt zum Testen, 10 kΩ nach 3,3 V ist störsicherer. |
| CS | GPIO1 | ca. 2,5 V/A (2,49 kΩ nach GND auf dem Modul) |
| SLEEP | 3,3 V | dauerhaft aktiv |
| PMODE | GND | PH/EN-Modus; muss beim Einschalten anliegen |
| VIN | INA219 VIN− | 4,5–37 V |
| OUT1 / OUT2 | Gleis | |

- **Strombegrenzung:** VREF folgt auf dem Modul dem SLEEP-Pin. Bei 3,3 V liegt die Grenze rechnerisch
  bei ca. 1,3 A. Dauerstrom laut Pololu 1,1 A ohne zusätzliche Kühlung.
- **nFAULT** meldet auf diesem Modul auch die Strombegrenzung (IMODE mit 20 kΩ an GND), nicht nur
  Kurzschluss, Übertemperatur und Unterspannung.

**Adafruit INA219 (0x40)**

| Pin am Modul | Anschluss |
|---|---|
| VIN+ | Netzteil + |
| VIN− | Pololu VIN |
| SDA / SCL | GPIO44 / GPIO43 |
| VCC / GND | 3,3 V / GND |

Er sitzt **high-side in der Versorgung**, nicht in der Gleisleitung, und misst den Eigenverbrauch des Pololu mit.

**LM2596 (Abwärtswandler)**

- Eingang 15 V bzw. 12 V vom Netzteil, Ausgang auf 5 V eingestellt.
- **OUT vorerst nicht mit dem T-Display verbinden**, das Board wird über USB versorgt.

**Drehencoder KY-040:** CLK GPIO16, DT GPIO21, SW GPIO2, + an 3,3 V.

Alle Module, das Netzteil und das T-Display haben eine gemeinsame Masse.
TCA9555, MCP4017, Relais und RailCom sind in diesem Aufbau nicht vorhanden.

## Steckbrett-Prototyp (vor der Trägerplatine) – früherer Aufbau

> Ersetzt durch „Steckbrett mit Modulen“. Dort hat der INA219 mit Adresse 0x40 eine andere Messstelle.

Zum Erproben von Strommessung und ACK-Erkennung, bevor die Trägerplatine da ist, dienen **2 × INA219-Modul** am I2C des T-Display.
Sie gehören **nur zum Steckbrett-Aufbau**. Auf der Trägerplatine übernehmen INA180 (Shunt) und der IPROPI-Ausgang des DRV8874 diese Aufgabe.

| Modul | Adresse | Messstelle | Zweck |
|---|---|---|---|
| INA219 Nr. 1 | 0x40 (Standard) | in einer Gleisleitung hinter der H-Brücke | Gleisstrom, ACK-Impulse (≥ 60 mA für ca. 6 ms) |
| INA219 Nr. 2 | 0x41 (A0 gebrückt) | Versorgungseingang 15–18 V | Gesamtstrom, Vergleich mit der Gleismessung |

- Die Module haben meist einen Shunt von 0,1 Ω. Damit reicht der Messbereich bis ±3,2 A; mit 12 Bit und Mittelung über 2 Messungen dauert eine Messung etwa 1,1 ms. Das genügt, um einen ACK-Impuls von 6 ms sicher zu erkennen.
- Gleichtaktbereich 0–26 V: Beide Gleisleitungen liegen zwischen GND und VM, VM also höchstens 26 V (15–18 V passt). In der Gleisleitung wechselt das Vorzeichen mit der DCC-Polarität, die Firmware wertet den Betrag aus.
- Die Adressen kollidieren nicht mit TCA9555 (0x20) und MCP4017 (0x2F).

## Hinweise

- Nur die **Nicht-Touch-Variante** verwenden. Bei der Touch-Variante belegt der Touchcontroller GPIO 16, 17, 18 und 21.
- Der 4-polige Stecker auf dem T-Display (G/3V/43/44) führt dieselben Leitungen wie unser Qwiic-Stecker. Dort nichts zusätzlich anschließen.
