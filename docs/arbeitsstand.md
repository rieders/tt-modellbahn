# Arbeitsstand

Übergabe zwischen Sitzungen. Nach jedem abgeschlossenen Block aktualisieren.
Firmware-Details stehen im privaten Repo `tt-firmware` (README/`docs/bedienung.md` dort).

Stand: 2026-12-23

## Block 1 – Lok-Teststand Firmware (Env `steckbrett_module`)

**Erledigt (nicht committet, wartet auf Test):**
- Firmware 0.5.1 gebaut (alle Envs: `tdisplay_s3`, `pult_v1`, `steckbrett_module`).
- Encoder-Taster im Digital-Fahrbetrieb wie im Analogbetrieb (kurz in Fahrt = Halt, kurz im Stillstand = Richtung, lang = zurück).
- FAULT-Logik gegen Kontaktprellen: nFAULT ≥ 20 ms nur mit CS-Mittel (5 ms) > 600 mA, sonst Rückfall nach 100 ms. Testfälle zur Übersetzungszeit.
- „Grenze Fahrbetrieb“ im Env `steckbrett_module` fest 1000 mA, als offener Punkt in der Firmware-README.
- Wagenname: Scanner liest bei CV8 = 13 CV 899/900 ff.; Menü Programmieren › Name schreiben (Encoder und seriell `"Name`), Schreiben per DCC Service Mode mit Prüfung.
- Werkzeuge für den nächsten ACK-Mitschnitt: `teststand/tools/mitschnitt.py` (verbindet nach Reset neu) und `teststand/tools/ack_auswertung.py` (Schwellen je Kanal) im Firmware-Repo.

**Offen:**
- 1.1 ACK-Quelle/Schwellen: Der Mitschnitt vom 21.12. endet beim Start des ACK-Tests (USB-Port weg, vermutlich ESP32-Neustart beim Einschalten des Programmiergleises) → neuer Scan mit Mitschnitt nötig.
- 1.4 Test durch den Nutzer: Ergebnisse und Log fehlen noch. **STOPP**
- 1.5 Commit „Firmware 0.5.x: Scanner, Analogbetrieb, DCC-Fahren, FAULT-Logik“ nach OK.

**22.12., zweite Runde:** Testrückmeldung kam als unausgefüllte Vorlage, `logs/scan_1222.log` existiert nicht (Ursache: `mitschnitt.py` legte den Ordner `logs/` nicht an – behoben). Startprotokoll zeigt jetzt den Reset-Grund (`[start] Reset-Grund: …`, z. B. BROWNOUT). 0.5.1 mit diesen Änderungen ist hochgeladen und startet. Lichtknoten-Kopien in `tt-firmware/.gitignore`.

**Test 22.12. (Log `teststand/logs/scan_1222.log` im Firmware-Repo):**
- 16:51:39 `getrennt` im Fahrbetrieb (Lok 10, gerade hochgeregelt), nach 0,3 s wieder verbunden, **kein Neustart** (kein `[start]`, Encoder-Zähler läuft weiter) → reiner USB-Abbruch.
- 16:53:01 `getrennt` im Fahrbetrieb (Lok steht), 32 s kein USB, dann `Reset-Grund: Einschalten` → Stromlos (USB gezogen?), kein Brownout, kein Watchdog, kein Absturz.
- Kurzschluss 16:54:03: „nFAULT + Strom“ nach ca. 22 ms, CS 580–745 mA (Spitze 1242 mA) → Regel wirkt.
- Danach pulste nFAULT 31 s lang (1–5 ms, ca. 230/s), obwohl EN = 0. Ab 16:54:34 dauerhaft LOW (Analog, Fahren: „nFAULT schon vor dem Einschalten aktiv“). Verdacht: PMODE am Pololu nicht auf GND (Halbbrücken einzeln, PH blieb HIGH) → Dauer-OCP → Übertemperatur. Firmware setzt PH ab jetzt bei jeder Abschaltung LOW (gebaut, nicht hochgeladen: COM6 belegt).
- Kein Scan, kein ACK-Test, kein „Name schreiben“, keine Strom-Einstellung im Log → ACK-Quelle weiter offen.

**Test 22.12., 17:02–17:13 (angehängt an denselben Log):**
- ACK (2 Decoder: D&H Adr. 10, DIY-Wagendecoder Adr. 5; 81 Prüfungen): „CS oder INA219“ 81/81 richtig, CS allein 79/81, INA219 allein 80/81 (Ausreißer: Puls nur 4 ms gemessen), CS phasengleich 52/81. Hub ACK ≥ 117 mA, kein ACK ≤ 9 mA → Empfehlung: Quelle „CS oder INA219“, Schwelle 60 mA / 5 ms beibehalten.
- Wagendecoder erkannt, CV899 = 255 (EEPROM leer) → „ungültig“ angezeigt. Name schreiben nicht getestet.
- Selbsttest-Kurzschluss: Rückfall „nFAULT 100 ms“ bei 3 mA (OCP), danach nFAULT OK. Fahrbetrieb-Kurzschluss: „nFAULT + Strom“ nach ca. 24 ms.
- nFAULT pulst nach dem Fahrbetrieb-Kurzschluss wieder und hört genau beim Verlassen der Maske auf; Bursts bei jedem neuen Einschaltversuch. Ursache gefunden: `dccEin()` legte den RMT-Kanal (übernimmt PH) vor der nFAULT-Prüfung an. Dass PH bei EN = 0 überhaupt Strom treibt, geht nur ohne PH/EN-Modus → **PMODE am Pololu prüfen**. Firmware korrigiert und hochgeladen.
- `getrennt` 17:03:06 bei Gleis AUS (Menü, Encoder gedreht), ohne Neustart → nicht die Endstufe; wie 16:51:39 direkt nach Drehen am Encoder → Verdacht mechanisch (USB-C-Stecker/Kabel am Steckbrett).

**Nachtrag Wagenname (22.12. abends):** Eigenbau-Decoder Adr. 5 = ATtiny44 (256 Byte EEPROM), CV 899 dort nicht vorhanden. Umgesetzt und hochgeladen: Kennungs-CV 898 = 0x57 (Wagendecoder), Scanner liest den Namen nur bei passender Kennung; „Name schreiben“ prüft vorher CV8 = 13, CV 898 = 0x57, CV 899 ≤ 24 → sonst „Decoder unterstützt keinen Namen“, nichts wird geschrieben. Bei Schreibfehler „Wiederholen?“, Name bleibt erhalten, letzter Name im NVS. EEPROM-Belegung für die Wagendecoder-Firmware (256 Byte, CV-Abbildung über NmraDcc-Rückrufe) festgelegt in `teststand/include/wagenname.h` und `wagendecoder/README.md` (Firmware-Repo).

**Nachtrag Wagenname, indizierte Seite (22.12. spät):** Auf Entscheidung des Nutzers liegen Name, Kennung und Zusatzfelder nicht mehr auf CV 898–923 (SUSI-Zone), sondern auf der indizierten Herstellerseite **CV31 = 16, CV32 = 87** (RCN-225 Tabelle 4 / NMRA S-9.2.2: CV31 = 16–255 herstellerspezifisch, 0–15 genormt bzw. reserviert). Belegung: CV 257 Kennung 0x57, CV 258 Version 1, CV 259 Länge in Byte (0–48), CV 260–307 Name **UTF-8** (statt Latin-1, wegen RCN-218), CV 308 Gattung, 309 Epoche, 310–321 Betriebsnummer. DCC-A (Rev 2): Datenraum 5/2 über CV31 = 2 aus denselben EEPROM-Bytes, keine Umkodierung. Teststand liest CV31/CV32 vorher und schreibt sie immer zurück (auch nach Fehler/Abbruch). `wagenname.h` liegt jetzt in `tt-firmware/gemeinsam/wagenname/` (lib_extra_dirs). Gebaut (3 Envs), hochgeladen, Start geprüft; am Decoder noch nicht getestet.

**Nachtrag Spiegelungsschutz (22.12., nach Review):** Neue Belegung: CV 257 Kennung 0x57, CV 258 Prüfwert 0xA8 (Kennung invertiert), CV 259 Version, CV 260 Länge, CV 261–308 Name, 309 Gattung, 310 Epoche, 311–322 Betriebsnummer. Scanner und „Name schreiben“ lesen vorher CV1/CV2 und vergleichen sie mit CV257/258: gleich → Spiegelung (Decoder ohne Seitenverwaltung, Wraparound) → „Decoder unterstützt keinen Namen“. Übersetzungstests für echte Seite, Spiegelung, Spiegelung mit passender Kennung, nur Kennung passt, gelöschtes EEPROM, falsche Version, nicht lesbar. Gebaut, hochgeladen, Start geprüft.

**Test 22.12. 18:10–18:33:** „Name schreiben“ am ATtiny44 korrekt abgelehnt (CV31 nicht schreibbar), CV31/32 auf 255 zurück und bestätigt, keine Name-Bytes. Halt/Richtung ok. Kein „getrennt“ mehr (USB-Kabel fixiert → Ursache mechanisch). PMODE = 0 Ω gegen GND. Kurzschluss 18:33: „nFAULT 100 ms“, danach sofort wieder einschaltbar, keine FAULT-kurz-Serie. Scans ohne Antwort = Kontakt der Lok.

**Watchdog-Reset 18:27:57** (TG0WDT_SYS_RST, PC 0x4037f459 = spinlock_acquire): Kern 0 wartete mit gesperrten Interrupts auf eine Sperre. Wahrscheinlich ein nFAULT-Flankensturm (Eingang offen/schwingend, z. B. Pololu ohne VIN), dann hält faultIsr() auf Kern 1 faultMux fast ständig. Fix: mehr als 32 Flanken je ms → Interrupt 10 ms sperren, Pegel weiter per 1-ms-Takt; Meldung „nFAULT-Flankensturm“. Hypothese noch nicht am Gerät bestätigt.

**Erledigt:** Block 1 committet in `tt-firmware`: `51726be` (Firmware 0.5.x), `2957b5d` (Watchdog-Fix), `1ffcb5e` (Env pult_module); per `--ff-only` auf `main` übernommen.

**Nächster Schritt:** Nutzer: Fix prüfen (12 V am Pololu bei laufendem ESP32 aus- und einschalten → Meldung „Flankensturm“, kein Reset).

**Offene Fragen:**
- Riss der USB-Verbindung beim Einschalten des Programmiergleises: Brownout/Neustart des ESP32? Beim neuen Mitschnitt auf `--- getrennt` und `[start]` achten.
- Harter Kurzschluss (OCP) schaltet jetzt erst nach ca. 100 ms ab (mittlerer CS-Strom klein). Reicht das? Am Gleis mit Kurzschlussbrücke prüfen.
- Erledigt: Kodierung jetzt UTF-8 (RCN-218), Namensseite CV31/32 = 16/87 statt SUSI-Zone, `wagenname.h` in `tt-firmware/gemeinsam/`.
- Test „Name schreiben“ am ATtiny44 (Adr. 5): erwartet „Decoder unterstützt keinen Namen“; geschrieben werden nur CV31/CV32 (Seitenwahl) und sofort zurück. Im Log prüfen: `[name] CV31 := <alt>` am Ende.

## Block 2 – Teststand Hardware Rev M + Gehäuse

**Erledigt (Vorsitzungen, nicht committet):** C3 470 µF/25 V + C4 100 nF am Pololu-VIN bestätigt. Rev M (`teststand/hardware/traeger_module`) mit Review-Änderungen, Duo-LED, Gehäuse `pult_module.scad`, DRC/ERC ok.

**Erledigt (22.12., nicht committet):**
- J3/J4 gewinkelt geprüft, **nicht umgesetzt**. Q1 braucht ohnehin eine Haube. J4 ginge nur mit gedrehtem Footprint und umgekehrten Pinnummern. J3 ist von J4, R6 und R2/J5 eingeschlossen. Begründung in der Rev-M-README.
- README „Offen“: Bestellfreigabe erteilt. ACK über CS bestätigt: „CS oder INA219“ 81/81, CS 79/81.
- Firmware-Env `pult_module` (`board_pult_module.h`, gleiche Pins wie `steckbrett_module`) baut.

**Erledigt:** committet in `tt-modellbahn` (Branch `teststand-rev-m`, per `--ff-only` auf `main` übernommen): Rev M Hardware, Gehäuse pult_module, Gehäuse pult (Rev A, nachgemessene Maße), Doku Steckbrett-Verdrahtung, Arbeitsstand + `.gitignore` (Reichelt-xlsx). Env pult_module in `tt-firmware`.

**Entschieden:** J3 ist Reserve ohne Stecker, die Haube über J3 entfällt (Gehäuse neu geprüft, keine Kollision). Q1 liegend geht nicht ohne Layout-Umbau, die Haube bleibt.

## Block 3 – Wagendecoder Rev 1 Phase 2

**Erledigt (22.12., nicht committet):** KiCad-Projekt `wagendecoder/hardware/rev1` (Werkzeuge aus Rev A übernommen, Details in der README dort).
- Schaltplan aus `tools/schaltung.py`, ERC 0/0, Netzliste ok.
- Layout 50 × 8 × 0,8 mm, Freerouting mit Wiederholung bis DRC sauber: 0 Verstöße, 0 offen, Schaltplanabgleich ok.
- Panel 6 × 1 (50 × 72 mm, Randleisten, Fiducials, Werkzeuglöcher, Mousebites an x = 14,1/44,5 mm), `tools/panel.py`.
- Fertigungsdaten Einzelplatine und Panel (`fertigung.py [--panel]`): Gerber, BOM, CPL mit Drehkorrektur (SOT-23/SOT-363 +180°, VQFN +270°).
- `wagendecoder_mass.scad` mit echten Werten (Zone 15–43 mm, h 1,6 mm, Stege), `tools/pruefe_mass.py` gleicht ab und schreibt `wagendecoder_bauteile.scad`.
- Flash-Halterung: Prüfteile `kollision_deckel`/`kollision_basis`, `flash-halterung/tools/pruefe.py` → beide ok; Freistiche für Stegreste; STLs exportiert (nicht eingecheckt bis Block 6).

**Abweichungen vom Konzept (Review):** Ausgänge 2 × NX3008NBKS statt 4 × AO3400A (Platz; zweites Extended-Teil), TVS entfällt (kein Platz → Rev 2), LDO-Kondensatoren 0402, UPDI-Widerstand 470 Ω statt 4,7 k (sonst erkennt das ESP32 das Low nicht).

**Freigegeben 22.12.:** NX3008NBKS ok (ACK behält eigenen FET Q1, A4 bleibt Reserve), TVS → Rev 2, 0402-Kondensatoren ok, UPDI 470 Ω ok.
Bestückungsplan mit Pin 1/Kathoden: `wagendecoder/hardware/rev1/docs/bestueckungsplan.png`. Committet (siehe git log).

**Offen:** Nutzer prüft die Drehungen in der JLCPCB-Vorschau.

## Block 4 – Lokpuffer

**Erledigt (22.12., nicht committet):** `lokpuffer/hardware`
- Schaltung: BZT52C13, nur Variante a mit 4 Kondensatorplätzen (C6/C7 und EXT-Pads entfallen), Lötpads 2 × 2 mm,
  Handlöt-Footprints (KiCad-HandSolder; SOD-123 und Drossel als eigene Kopien mit +0,4 mm Pads, `tools/footprints.py`). ERC 0.
- Layout 48,5 × 6,5 × 0,8 mm: oben Lötpads, Drossel, C2–C5 längs; unten Begrenzungsstufe unter L1/C2.
  Sammelschienen VCAP/GND vorgeroutet, Freerouting für den Rest. DRC 0/0 mit Schaltplanabgleich.
  `tools/trennpruefung.py`: an jeder Trennlinie gekürzt bleiben alle Verbindungen erhalten (Teil der Routing-Schleife).
- Panel 6 × 1 (48 × 63 mm, Mousebites unter C3/C5), Gerber für Einzelplatine und Panel (ohne Paste).
- LCSC-Warenkorb für 11 Puffer (ca. 29 USD), `docs/aufbau.md` mit Lötreihenfolge, Bestückungsplan beider Seiten.

**Freigegeben 22.12.:** Leistungsbahnen nach dem Routing auf ≥ 0,3 mm verbreitert (Rest: 3,6 mm VS_L mit 0,2 mm zwischen zwei Vias),
Drossel-Ersatz bei LCSC: FNR4030S220MT (C167883) im Warenkorb, flach FNR4020S220MT (C167838) als Option. Bauhöhe 5,2 / 2,7 mm passt.
Committet als „Lokpuffer Rev A: Layout, Panel, Aufbau“.

**Geändert 31.12.:** Platinen Rev A sind bestellt, KW 52/2026. C2–C5 jetzt 20TQC100MD2 (100 µF/20 V, C427756) statt 16TQC100MYF, D2 bleibt BZT52C13.
Entladewiderstand R3 10 k (VCAP → GND) ist Pflicht und wird von Hand nachgelötet. LCSC-Warenkorb ca. 53 USD.
**TODO Rev B:** R3 ins Layout aufnehmen (Details: `lokpuffer/README.md`).

## Block 5 – Licht- und Soundknoten Rev 2 (zurückgestellt)

**Entschieden (23.12.):** Rev 2 wird erst nach Aufbau und Test von Rev 1 weiterentwickelt und kommt **nicht** in die Sammelbestellung.

**Erledigt:** Konzept `lichtknoten/docs/rev2_konzept.md` committet (Fragen am Ende bleiben offen).
Rev-1-Unterlagen (KiCad, Gerber, Doku) in `lichtknoten/hardware/rev1/`. Firmware, Firmware-Tests und Router-Skripte des
Pakets sind bewusst nicht übernommen.

## Block 6 – Adapterplatine Flash-Halterung

**Erledigt und committet (23.12.):** `flash-halterung/hardware`
- Platine 55 × 34,8 × 1,6 mm, nur THT: 5 Pogo-Pins P75 (Rohr 1,05 mm gemessen, Bohrung 1,20 mm), 10-polige Buchse wie J6 der Rev M (seit 26.12. Molex Mini-SPOX 22-05-7105 statt JST-XH, Platine unverändert), 4 Test-LEDs mit 470 Ω (optional),
  Lötaugen für Stahlstifte. Pin-Lage aus `wagendecoder_mass.scad`. Leiterbahnen fest in `tools/platine.py` (kein Autorouter).
  ERC 0, DRC 0 Fehler (12 Druckwarnungen am Stecker), Gerber erzeugt.
- Halterung: Adapterplatine auf Säulen der Bodenplatte, Basis führt nur die Pin-Köpfe, Buchse J1 hinten, Lötlehre als Druckteil.
- Deckel über den Lötpads beider Enden ausgespart (2,5 mm), Litzen laufen nach vorn bzw. links heraus.
  `loetpads` neu in `wagendecoder_mass.scad`, geprüft durch `pruefe_mass.py`.
- `tools/pruefe.py`: 5 Kollisionsprüfungen ohne Befund, Gegenproben schlagen an. STLs exportiert (`.gitignore` erlaubt sie jetzt).

**Bestellfertig.** Offen: Halterung drucken und erproben.

## Block 7 – Sammelbestellung JLCPCB

**Erledigt und committet (23.12.):** `docs/sammelbestellung_jlcpcb.md` (Rev M, Wagendecoder, Lokpuffer, Adapter; ohne Lichtknoten Rev 2)
und `docs/sammelbestellung_lcsc_warenkorb.csv`. Grob 135–185 € inkl. Versand und Abgaben, Rohplatinen und Versand geschätzt.

**Platinen bestellt, KW 52/2026:** Rev M, Wagendecoder (mit SMT-Bestückung), Lokpuffer, Adapterplatine Flash-Halterung.
**Panel-Bestückung (23.12.):** In der JLCPCB-Vorschau lagen BOM/CPL der Einzelplatine auf dem Panel-Gerber. Eindeutig benannte Dateien
`wagendecoder_panel_bom_v2.csv` / `_cpl_v4.csv` erzeugt (150 Teile; v3: U1 um 180° korrigiert, v4: U1 um X −0,62 mm verschoben), geprüft mit `tools/panel_pruefung.py`,
auch gegen die Pinlage der JLCPCB-Bibliothek. Neu hochladen und Vorschau vergleichen.

**Preisvergleich:** LCSC bleibt (ca. 60–70 € inkl. Zoll). In der EU kosten allein die POSCAPs 126 € (DigiKey). Mouser und Farnell waren nicht abrufbar.

## Sonstiges
- `lichtknoten/tt-lichtknoten-firmware*` (Ordner/ZIPs) im Firmware-Repo per `.gitignore` ausgeschlossen, nicht gelöscht.
- Im Hardware-Repo unversioniert: `teststand/Stückliste Teststand – Reichelt.xlsx`.
