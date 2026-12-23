# Lichtknoten

Licht- und Soundknoten: Arduino Nano am BiDiBus plus ESP32, steuert WS2812-LEDs und Sound. Hier liegen Hardware, Gehäuse und Doku – die Firmware ist nicht öffentlich.

**Status:** Rev 1 im Bau ([Unterlagen](hardware/rev1/)), Rev 2 nur als [Konzept](docs/rev2_konzept.md) – zurückgestellt bis nach dem Test von Rev 1

## Inhalt

- `hardware/` – Schaltplan, Platinenlayout, Gerber-/BOM-/CPL-Dateien für JLCPCB
- `gehaeuse/` – 3D-Druck-Teile (STL/STEP/OpenSCAD), Bauraum max. 220 × 220 mm
- `docs/` – Dokumentation, Fotos, Aufbauanleitung

## Vorgemerkt für Rev 2

- Sound per ESP32-I2S (z. B. MAX98357A) statt DFPlayer prüfen → beliebig viele gleichzeitige Klänge statt zwei Kanälen (Rev 1: 2 DFPlayer, siehe [`../sound/`](../sound/)).

