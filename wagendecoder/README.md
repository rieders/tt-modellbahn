# Wagendecoder

Funktionsdecoder für Wagen auf Basis ATtiny1616 (DCC, NmraDcc), Adressen ab 9001, RailCom ab Rev 2. Hier liegen Hardware und Doku – die Firmware ist nicht öffentlich.

**Status:** Rev 1 – Schaltplan und Layout fertig zur Review ([`hardware/rev1`](hardware/rev1/README.md)), RailCom ab Rev 2

## Inhalt

- `hardware/` – Schaltplan, Platinenlayout, Gerber-/BOM-/CPL-Dateien für JLCPCB
- `gehaeuse/` – 3D-Druck-Teile (STL/STEP/OpenSCAD), Bauraum max. 220 × 220 mm
- `docs/` – Dokumentation, Fotos, Aufbauanleitung


## Festlegungen

- **Logikpegel 3,3 V:** Der ATtiny1616 läuft mit 3,3 V und damit mit höchstens 10 MHz (Speed-Grade 2,7–4,5 V).
  Das Programmierpult (Lok-Teststand) spricht UPDI direkt mit 3,3 V an, ohne Pegelwandler.
- **Versorgung über das UPDI-Pad VCC (Flash-Halterung):** Die Trägerplatine Rev M
  ([`teststand/hardware/traeger_module`](../teststand/hardware/traeger_module/README.md)) legt 3,3 V vom T-Display über die
  standardmäßig geschlossene Lötbrücke JP1 an VCC. Der Decoder lässt sich also ohne Gleisspannung flashen. Folgen für den Schaltplan:
  - VCC-Testpad direkt an die 3,3-V-Schiene des ATtiny1616 (hinter dem Regler), nicht an den Pufferkondensator.
  - Der 3,3-V-Regler muss Rückspeisung am Ausgang vertragen (Eingang offen, Ausgang 3,3 V von außen). Einen LDO mit
    Rückstromschutz wählen oder eine Schottky-Diode in Reihe zum Reglerausgang setzen.
  - Beim Flashen ohne Gleis höchstens ca. 50 mA aus VCC ziehen (LDO des T-Display): Funktionsausgänge und LEDs bleiben
    aus, bis die Firmware läuft.

## Gemeinsame Bauteile mit dem Lokpuffer

Pufferstufe und Dioden nutzen dieselben Teile wie der [Lokpuffer](../lokpuffer/README.md). So geht eine gemeinsame JLCPCB-Bestellung.
Die Auswahl ist vorläufig, bis der Schaltplan für Rev 1 steht.

| Bauteil | Typ | LCSC | Einsatz im Wagendecoder |
|---|---|---|---|
| 100 µF / 16 V Polymer-Tantal | Panasonic POSCAP 16TQC100MYF (7343-20) | C109085 | Pufferkondensator |
| Drossel 22 µH | Sunlord SWPA4030S220MT | C83472 | Entkopplung Puffer (optional) |
| 100 Ω 1 W | 25121WF1000T4E (2512) | C35218 | Ladestrombegrenzung |
| NPN | BC817-40,215 | C52801 | Spannungsbegrenzung Puffer (Emitterfolger) |
| Z-Diode 13 V | BZT52C13 | C173428 | Referenz Spannungsbegrenzung (Lokpuffer, seit 2026-12-22 statt C15) |
| Schottky 1 A / 40 V | B5819W | C8598 | Gleichrichter (4 ×) und Entladediode |

Die Pufferkondensatoren liegen hinter dem Gleichrichter. Für den ATtiny1616 (3,3 V) braucht der Wagendecoder zusätzlich einen eigenen 3,3-V-Regler. Der kommt nicht aus dieser Liste.

## Zentrale Maßdatei

[`hardware/wagendecoder_mass.scad`](hardware/wagendecoder_mass.scad) enthält Platinenmaße, Passlöcher, Testpads (2 × Gleis, 3 × UPDI) und Bauteilzonen.
Mechanische Teile wie die [Flash-Halterung](../flash-halterung/) binden sie ein. Bei Layoutänderungen nur diese Datei anpassen.
Die Werte stammen aus dem Layout Rev 1. `hardware/rev1/tools/pruefe_mass.py` gleicht Layout und Maßdatei ab und schreibt
die echten Bauteilquader nach `hardware/wagendecoder_bauteile.scad` (für die Kollisionsprüfung der Halterung).
