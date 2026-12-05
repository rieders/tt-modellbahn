# Wagendecoder

Funktionsdecoder für Wagen auf Basis ATtiny1616 (DCC, NmraDcc), Adressen ab 9001, RailCom ab Rev 2. Hier liegen Hardware und Doku – die Firmware ist nicht öffentlich.

**Status:** Planung (Rev 1), RailCom ab Rev 2

## Inhalt

- `hardware/` – Schaltplan, Platinenlayout, Gerber-/BOM-/CPL-Dateien für JLCPCB
- `gehaeuse/` – 3D-Druck-Teile (STL/STEP/OpenSCAD), Bauraum max. 220 × 220 mm
- `docs/` – Dokumentation, Fotos, Aufbauanleitung


## Zentrale Maßdatei

[`hardware/wagendecoder_mass.scad`](hardware/wagendecoder_mass.scad) enthält Platinenmaße, Passlöcher, Testpads (2 × Gleis, 3 × UPDI) und Bauteilzonen.
Mechanische Teile wie die [Flash-Halterung](../flash-halterung/) binden sie ein. Bei Layoutänderungen nur diese Datei anpassen.
Die Werte sind vorläufig, bis das Layout für Rev 1 steht.
