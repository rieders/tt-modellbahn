# Trägerplatine T-Display S3 (Teststand / Programmierpult)

**Status:** Konzept freigegeben (2026-12-06). Schaltplan Rev A fertig (ERC ohne Befund). Layout Rev A geroutet und nachgebessert (2026-12-07): DRC 0 Fehler, 0 offene Verbindungen, bestellfertig (siehe [Layout](#layout-rev-a) und [Bestellung](docs/bestellung_jlcpcb.md)).
Pinbelegung und Board-Maße: [`../../docs/prototyp_tdisplay_s3.md`](../../docs/prototyp_tdisplay_s3.md)

> **Achtung, Gerber veraltet (2026-12-31):** Pad 3 der DC-Buchse J1 (DC-005C, unbeschaltet) lag gespiegelt auf der falschen Seite.
> Footprint und Platine sind korrigiert, die Dateien in `fertigung/` und die Layoutbilder in `docs/` noch **nicht**.
> Vor einer Bestellung `python -I fertigung.py` und `python -I tools/layout_bilder.py` ausführen.

## Blockschaltbild

```
 DC 5,5/2,1 ─┐                                   Shunt 0,1 Ω               ┌──► Klemme ROLLEN (5,0)
 Klemme IN  ─┴► Verpolschutz ─► PTC 2 A ─► TVS ─► VIN ──┬──[R]──► VM ──┐    │ DPDT-Relais
                (P-FET)                          │      │  INA180A1    ▼    │ (abgefallen = PROG)
                                                 ▼      │  (2 V/A)  DRV8874 ─► RailCom-Element ─┼──► Klemme PROG (5,0)
                                            Step-down   │     │     OUT1/OUT2   10 Ω ∥ Dioden   │
                                            5 V / 2 A   │     │       │    │          │         └──► XH-10 Flash-Halterung
             +5V_TD ◄── Schottky ◄───────────────┤      │     │    IPROPI nFAULT      ▼              (Gleis A/B, UPDI, LEDs)
             (T-Display P2-1)                    ├► Relais    │       │    │   Fenster-Komparator
                                                 └► LED 5V    │   5,6 k +  │     (2 × LMV331)
                                                              │   MCP4017  │          │
 ┌──────────── T-Display S3 (ESP32-S3) ───────────────────────┼────────────┼──────────┼────────┐
 │ GPIO1 ◄── I_SENSE ─────────────────────────────────────────┘            │          │        │
 │ GPIO11 ◄── nFAULT (+ rote LED über BAT54A) ─────────────────────────────┘          │        │
 │ GPIO10 ◄── RC_RX (UART1) ◄─────────────────────────────────────────────────────────┘        │
 │ GPIO13 ──► DCC_PH (RMT)   GPIO12 ──► DCC_EN (Cutout)                                        │
 │ GPIO17/18 ──► UPDI (UART2, 4,7 k) ──► JST-PH-3 + XH-10 (Pegelwandler-Footprint unbestückt)  │
 │ GPIO16/21/2 ◄── Encoder A/B/SW (JST-PH-5, Deckel)                                           │
 │ GPIO43/44 ═══ I2C ══► TCA9555 (nSLEEP, Relais, LEDs, Test-LEDs, VTGT)                       │
 │                   ══► MCP4017 (Stromgrenze)   ══► Qwiic (JST-SH-4)                          │
 │ 3V3 des T-Display bleibt offen; Logik der Trägerplatine über eigenen LDO AP2112K-3.3 (5 V)  │
 └─────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Funktion

### Versorgung

- Eingang 15–18 V über DC-Buchse oder parallele Schraubklemme.
- Verpolschutz mit P-MOSFET (AO4407A) in der Plusleitung: Drain am Eingang, Source an der Last. Gate über 1 k + 100 k an GND, 100 nF Source–Gate für sanftes Einschalten, 12-V-Z-Diode begrenzt U_GS.
- Danach PTC 2 A und TVS SMBJ24A.
- Step-down **AP63205** (fest 5 V, 2 A, 32 V Eingang, kaum Außenbeschaltung).
- Der +5V-Pin des T-Display wird über eine Schottky-Diode gespeist. So versorgt ein USB-Kabel ohne Netzteil nicht die ganze Trägerplatine rückwärts.
- Die Logik (Expander, Komparatoren, INA180, Poti) läuft an einem eigenen LDO AP2112K-3.3 (aus +5V, 600 mA). Sie braucht unter 20 mA und bleibt auch bei gezogenem T-Display definiert. Die 3V3-Pins des T-Display sind nicht verbunden, damit nicht zwei Regler gegeneinander arbeiten.
- D3 (B5819W): Anode an +5V, Kathode an +5V_TD. Die Trägerplatine speist das T-Display, vom USB des T-Display fließt nichts in die Trägerplatine zurück.

### DCC-Endstufe DRV8874

- PH/EN-Modus. PH führt das DCC-Signal (RMT).
- EN = 0 schaltet die Bremse (beide Low-Side-FETs an) und schließt damit das Gleis kurz. Genau das verlangt der RailCom-Cutout.
- **Begründung DRV8874:** 37 V, 6 A Spitze, Stromspiegel IPROPI mit einstellbarer ITRIP-Regelung, interner Überstrom- und Übertemperaturschutz mit nFAULT. Im Lager sind 3077 Stück.
  - Ausweichteil bei Lieferproblemen: DRV8876 (3,5 A, gleiche Pinbelegung, über 29 000 im Lager).

### Strombegrenzung, einstellbar

- Der Sollwert entsteht über ITRIP: I = VREF / (R_IPROPI · 455 µA/A).
  - VREF ist ein fester Teiler mit 2,5 V.
  - R_IPROPI = 5,6 kΩ + Digitalpoti MCP4017 (50 kΩ, I2C).
- Damit sind etwa 1,0 A bis 0,1 A einstellbar. Die Obergrenze von 1,0 A schützt die Relaiskontakte (HFD4: Nennstrom 1 A), Rechnung unter „Entscheidungen“ Punkt 8.
- Programmiergleis: 250 mA.
- Einschaltwert (Poti in Mitte): ca. 200 mA, also sicher.

### Strommessung und Kurzschluss

- Shunt 0,1 Ω auf der **High-Side** (VIN → VM), dahinter INA180A1 (20 V/V), also 2 V/A an GPIO1 (ADC1). Messbereich bis ca. 1,5 A.
  - Nicht in PGND: Am DRV8874 dürfen GND und PGND höchstens ±0,3 V auseinanderliegen, ein Kurzschluss würde das überschreiten.
  - Der INA180 verträgt bis 26 V Gleichtaktspannung.
- Ein DCC-ACK (60 mA) ergibt 120 mV.
- Kurzschlussabschaltung dreistufig:
  1. ITRIP begrenzt sofort.
  2. IMODE = 20 kΩ (Cycle-by-Cycle): nFAULT geht schon beim Erreichen von ITRIP auf LOW. Bei hartem Kurzschluss (> 6 A) schaltet der DRV8874 selbst ab und versucht es nach 2 ms erneut. Die rote LED hängt in Hardware an nFAULT.
  3. Die Firmware schaltet ab, wenn I_SENSE über der Grenze liegt (z. B. 100 ms), und meldet es auf dem Display.

### Gleisausgänge

- DPDT-Relais HFD4/5-SR (Nennstrom 1 A / 30 V DC, max. Schaltstrom 2 A) schaltet beide Pole um.
- Abgefallen: PROG und Flash-Halterung. Angezogen: ROLLEN.
- Das jeweils andere Gleis ist dadurch allpolig getrennt.
- Bidirektionale TVS SMBJ24CA am Ausgang.

### RailCom

- In einer Gleisleitung (vor dem Relais, gilt also für beide Ausgänge) liegt ein Messwiderstand 10 Ω.
- Parallel dazu je Richtung zwei Schottky-Dioden SS34 in Reihe.
- Im Fahrbetrieb fließt der Strom über die Dioden (ca. 0,9 V Verlust).
- Im Cutout erzeugt der RailCom-Strom (±30 mA) bis zu 0,3 V am Widerstand.
- Ein Fenster-Komparator wertet beide Polaritäten aus, weil die Lage des Decoders unbekannt ist:
  - 2 × LMV331 (Open-Collector, wired-OR, 600 ns bei 4 µs Bitzeit).
  - Eingänge mit Vorwiderständen und BAT54S geklemmt.
- Ausgang auf UART1 RX: Strom fließt = 0 = Startbit.

### UPDI

- SerialUPDI: TX über 4,7 kΩ, RX direkt auf der UPDI-Leitung.
- Ausgang auf JST-PH-3 (UPDI, GND, VCC) und parallel auf den Flash-Halterungs-Stecker.
- VCC ist nur Messleitung oder optional schaltbare 3,3 V (`VTGT_EN`, P-FET mit Strombegrenzung).
- Pegel 3,3 V: Der Wagendecoder läuft mit 3,3-V-Logik (festgelegt), UPDI geht direkt.
- Für 5-V-Ziele ist ein **unbestückter Footprint** für einen Pegelwandler vorgesehen. Im Normalfall überbrückt ihn eine Lötbrücke bzw. ein 0-Ω-Widerstand.

### Flash-Halterung (JST-XH-10, rechtwinklig, an der rechten Platinenkante)

| Pin | Signal |
|---|---|
| 1 | Gleis A (PROG) |
| 2 | Gleis B (PROG) |
| 3 | UPDI |
| 4 | GND |
| 5 | VCC |
| 6–9 | TLED1–4 (Vorwiderstände auf der Trägerplatine) |
| 10 | LED-Masse |

Das passt genau zum 10-adrigen Kabel aus [`flash-halterung/README.md`](../../../flash-halterung/README.md).

### Weitere Anschlüsse

- **Encoder** über JST-PH-5 (A, B, SW, GND, 3V3) zum Encoder im Deckel. Pull-ups 10 k, RC-Entprellung 1 k / 10 nF.
- **Qwiic** über JST-SH-4 (GND, 3V3, SDA, SCL), mit 4,7-k-Pull-ups.

### Status-LEDs

- Grün: 5 V (fest).
- Gelb: Gleis aktiv (Expander).
- Rot: Fehler. nFAULT und Expander-Pin P03 sind über eine Doppeldiode BAT54A ODER-verknüpft. So bleibt GPIO11 ein sauberes nFAULT-Signal, und der Expander kann den DRV-Ausgang nicht überlasten.
- Sie sitzen an der Vorderkante und leuchten durch Lichtleiter-Bohrungen im Deckel.

## Bauteilauswahl

Alle LCSC-Nummern und Lagerbestände stammen aus der JLCPCB-Teile-API, abgefragt am 2026-12-06.

| Funktion | Teil | LCSC | Gehäuse | Typ | Lager |
|---|---|---|---|---|---|
| H-Brücke | DRV8874PWPR | C1855818 | HTSSOP-16 | Ext | 3077 |
| (Ausweich) | DRV8876PWPR | C575551 | HTSSOP-16 | Ext | 29061 |
| Strommessverstärker | INA180A1IDBVR | C122228 | SOT-23-5 | Ext | 5019 |
| Shunt 0,1 Ω 1 W | 25121WF100LT4E | C25466 | 2512 | Ext | 38087 |
| Step-down 5 V | AP63205WU-7 | C2071056 | TSOT-23-6 | Ext | 25197 |
| Speicherdrossel (Wert nach Datenblatt im Schaltplan festlegen) | SWPA6045S4R7MT / S100MT | C78804 / C79272 | 6 × 6 mm | Ext | 65053 / 41363 |
| Komparator (2×) | LMV331IDBVR | C34731 | SOT-23-5 | Ext | 197343 |
| Klemmdioden | BAT54S (Nexperia) | C47546 | SOT-23 | Ext | 579417 |
| RailCom-Bypass (4×) | SS34 | C8678 | SMA | **Basic** | 1,85 M |
| I2C-Expander | TCA9555PWR | C465732 | TSSOP-24 | Ext | 19592 |
| Digitalpoti 50 k | MCP4017T-503E/LT | C478095 | SC-70-6 | Ext | 3327 |
| Verpolschutz-FET | AO4407A (UMW) | C2841482 | SOP-8 | Ext | 85644 |
| Gate-Z-Diode 12 V | BZT52C12 | C43491 | SOD-123 | Ext | 185359 |
| PTC 2 A / 24 V | SMD1812P200TF/24 | C434887 | 1812 | Ext | 13523 |
| TVS Eingang | SMBJ24A | C123819 | SMB | Ext | 44782 |
| TVS Gleis | SMBJ24CA | C78416 | SMB | Ext | 54176 |
| Schottky +5V_TD | B5819W | C8598 | SOD-123 | **Basic** | 1,84 M |
| Relais DPDT 5 V (Nenn 1 A, max. 2 A) | HFD4/5-SR | C64399 | SMD | Ext | 22722 |
| Relaistreiber | AO3400A | C20917 | SOT-23 | **Basic** | 1,05 M |
| Freilaufdiode | 1N4148W | C81598 | SOD-123 | **Basic** | 3,63 M |
| VTGT-Schalter | AO3401A | C15127 | SOT-23 | **Basic** | 1,3 M |
| DC-Buchse 5,5/2,1 (24 V 3 A) | DC-005C-20A | C84007 | THT | Ext | 10494 |
| Schraubklemme 5,0 mm (3×) | KF301-5.0-2P | C474881 | THT | Ext | 163432 |
| ODER-Diode rote LED | BAT54A,215 | C130910 | SOT-23 | Ext | 93890 |
| Pegelwandler (unbestückt) | BSS138 | C52895 | SOT-23 | Ext | 66201 |
| Buchsenleiste 1×12 (2×) | HX PM2.54-1x12P ZC | C41417324 | THT | Ext | 869 |
| Flash-Halterung | S10B-XH-A-1 | C491718 | THT, rechtwinklig | Ext | 11169 |
| UPDI | S3B-PH-K-S | C157929 | THT, rechtwinklig | Ext | 93946 |
| Encoder | B5B-PH-K-S | C157993 | THT, stehend | Ext | 202832 |
| Qwiic | SM04B-SRSS-TB | C160404 | SMD | Ext | 21669 |
| LED grün / gelb / rot | KT-0805G / KT-0805Y / NCD0805R1 | C2297 / C2296 / C84256 | 0805 | **Basic** | |
| Elko VM 47 µF 35 V | MVK35V47M6.3*6 | C165542 | SMD 6,3 | Ext | 2151 |
| Kerko 10 µF 50 V | CL31A106KBHNNNE | C13585 | 1206 | **Basic** | 4,0 M |
| Kerko 22 µF 25 V (5 V-Ausgang) | CL32A226KAJNNNE | C52306 | 1210 | Ext | 62971 |
| LDO 3,3 V Logik | AP2112K-3.3TRG1 | C51118 | SOT-23-5 | Ext | 24882 |
| Kerko 10 µF 25 V (LDO) | CL21A106KAYNNNE | C15850 | 0805 | **Basic** | |
| Kleinteile (10 k, 100 nF usw.) | | C25804, C14663 … | 0603 | **Basic** | |

Zur Bauteilwahl:

- **Nicht genommen:**
  - TPS562201 verträgt nur 17 V am Eingang.
  - TQ2 und G6K haben nur 1-A-Kontakte.
  - Die DC-Buchse C16214 ist nur für 12 V ausgelegt.
  - LM393 ist für 250 kBd zu langsam (1,3 µs).
- **Bestand:** Die Buchsenleisten gibt es nur von kleinen Herstellern mit wenigen hundert Stück Bestand. Ausweichlösung: selbst einlöten.
- **Kosten:** Rund 15 Extended-Teile kosten bei JLCPCB je ca. 3 $ Rüstgebühr. THT-Teile (Klemmen, Buchsen, Stecker) brauchen zusätzlich THT-Bestückung oder werden selbst gelötet.

## Platinengröße und Anordnung (Vorschlag)

**100 × 72 mm**, 2 Lagen, 1,6 mm, 4 × M3 in den Ecken (3,5 mm vom Rand).

```
              hinten  (hohe Kante des Pults, Rückwand)
   ┌─────────────────────────────────────────────────────────┐ 72
   │ [DC] [IN] (o)        (o)[ROLLEN]  [PROG]          (o)  │
   │  Verpolschutz  PTC  Buck  │ DRV8874 + Kühlfläche  Relais│
   │  TVS     Elko             │ Shunt INA180  RailCom-Det.  │
   │  TCA9555  MCP4017  Qwiic  │                         ┌───┤
   │───────────────────────────────────┐                 │XH │◄ Flash-
   │ USB◄ ┌ T-Display S3 (62 × 26) ┐   │ Ausfräsung      │10 │  Halterung
   │ -C   │ Display nach oben      │Ant│ unter Antenne   └───┤  (rechts)
   │      └────────────────────────┘   │         PH-5 Enc.   │
   │ (o) LED 5V/Gleis/Fehler           │  [PH-3 UPDI]   (o)  │
   └─────────────────────────────────────────────────────────┘ 0
   0  links (USB-C durch Seitenwand)                       100
              vorn (niedrige Kante)
```

- Das T-Display liegt quer (Querformat) vorn links. Das USB-C-Ende schließt mit der linken Platinenkante ab, das Kabel geht durch die linke Seitenwand.
- Das Antennenende zeigt nach rechts. Darunter ist die Platine **ausgefräst**: ca. 12 × 30 mm ab Vorderkante, kein Kupfer.
  - Der Encoder sitzt im Deckel rechts vom Display, mindestens 15 mm von der Antenne entfernt.
- Hinten sitzen die Leistungsteile. Die Klemmen an der Rückkante zeigen nach hinten. Der DRV8874 liegt unter den Lüftungsschlitzen.
- Höhe: Buchsenleiste 8,5 mm + T-Display. Die Glasoberseite liegt ca. 19 mm über der Trägerplatine.

## Entscheidungen (2026-12-06)

1. **Einbaulage:** Die Trägerplatine sitzt parallel zur schrägen Front, auf geneigten Domen.
2. **Logikpegel:** Der Wagendecoder läuft mit 3,3 V, UPDI geht direkt. Für 5-V-Ziele gibt es einen unbestückten Footprint für einen Pegelwandler.
3. **Strom:** Messbereich 1,5 A, Begrenzung bis **1,0 A** einstellbar (ursprünglich 2,5 A; wegen des Relais-Nennstroms reduziert, R_IPROPI fest 5,6 k – siehe Punkt 8).
4. **Bestückung:** THT-Teile (Klemmen, Buchsen, Stecker, Buchsenleisten) werden selbst gelötet. Die JLCPCB-BOM/CPL enthält nur SMD, die THT-Teile stehen in einer separaten Liste.
5. **Tasten:** BOOT/KEY bekommen Druckstifte senkrecht durch die Front. RST bleibt unbedient.

6. **Schaltplan-Review (2026-12-06):** Verpolschutz-Gate mit 1 k / 100 k / 100 nF; eigener 3,3-V-LDO, T-Display-3V3 offen; Stromgrenze wegen Relais reduziert (zuerst 2,0 A, endgültig 1,0 A, siehe Punkt 8); D3 bleibt (Anode +5V → Kathode +5V_TD), im Schaltplan beschriftet.
7. **T-Display V1.2 nachgemessen:** Footprint nach den offiziellen LilyGO-Werten (Pin 1 24,00 mm ab USB-Kante, Reihenabstand 22,86 mm). Details in [`prototyp_tdisplay_s3.md`](../../docs/prototyp_tdisplay_s3.md).
8. **Relais-Kontaktstrom – erledigt (2026-12-06): Stromgrenze ≤ 1 A, R_IPROPI fest 5,6 k.**
   - Datenblatt Hongfa HFD4 (Rev. 1.00, 2024): Kontaktlast ohmsch **Nennwert 1 A bei 30 V DC**; maximaler Schaltstrom 2 A (zertifiziert nur bis 40 °C), max. 60 W.
   - Bisher 2,7 k ergab max. 2,0 A, also genau den Maximalwert und nicht unter dem Nennstrom. Deshalb jetzt **5,6 k (LCSC C23189)**.
   - **Rechnung:** ITRIP = VREF / (R_IPROPI · A_IPROPI)
     - VREF = 3,3 V · 33 k / (10 k + 33 k) = 2,533 V, A_IPROPI = 450 µA/A
     - R_IPROPI = 5,6 k + R_WB. Für das MCP4017-503 gilt R_WB = Code · 50 k / 127 (393,7 Ω je Schritt) + ca. 100 Ω Schleiferwiderstand.

     | Einstellung | Code | R_IPROPI | ITRIP |
     |---|---|---|---|
     | **max. (Poti 0)** | 0 | 5,70 k | **0,99 A** |
     | **Einschaltwert** (MCP4017 Power-on = Mitte) | 3Fh = 63 | 30,5 k | **185 mA** |
     | **Programmiergleis 250 mA** | 43 | 22,6 k | **249 mA** (Code 42 → 253 mA) |
     | min. (Poti voll) | 127 | 55,7 k | 0,10 A |

   - Toleranz: Der Stromspiegel des DRV8874 hat ±7,5 % (0,4–1 A) bzw. ±30 mA (unter 0,4 A). Dazu kommen 1 % Widerstände und die 3,3-V-Toleranz. Die Obergrenze liegt dadurch bei ca. 0,91–1,07 A. Für TT-Loks (deutlich unter 1 A) und das Programmiergleis reicht das.
   - **Hinweis für die Firmware:** maximale Stromgrenze **1 A**, d. h. Poti-Code nie unter 0 (Hardware-Anschlag). Programmiergleis mit Code ≥ 43 (≤ 250 mA). Das Relais nur bei abgeschalteter Endstufe umschalten (stromlos).

## Schaltplan (Rev A, Entwurf)

- PDF: [`traeger_tdisplay_schaltplan.pdf`](traeger_tdisplay_schaltplan.pdf)
- KiCad-Projekt: `traeger_tdisplay.kicad_pro`
- Blätter: Versorgung, Endstufe, RailCom, Steuerung
- Eigene Symbole: `lib/traeger.kicad_sym` (DRV8874PWP, T-Display-S3, AO4407A, HFD4-SR)

Der Schaltplan wird aus [`tools/schaltung.py`](tools/schaltung.py) **erzeugt**. Diese Datei ist die einzige Quelle für Bauteile, Werte, Netze, Footprints und LCSC-Nummern.
Jeder Pin bekommt dabei ein Netzlabel, die Verbindungen ergeben sich also aus den Namen und nicht aus gezeichneten Leitungen.

Werkzeug: **KiCad 10** (10.0.8). `kicad-cli` ist nicht im PATH. Die Skripte suchen es in dieser Reihenfolge: PATH, Umgebungsvariable `KICAD_CLI`, `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe` (siehe [`tools/kicad_pfad.py`](tools/kicad_pfad.py)).

```
cd tools
python gen.py            # Schaltplan, Symbolbibliothek und Projektdateien erzeugen (danach kicad-cli upgrade auf KiCad-10-Format)
python pruefe.py         # Netzliste aus KiCad gegen schaltung.py prüfen
python pruefe.py --lcsc  # zusätzlich LCSC-Nummern/Lager über die JLCPCB-API prüfen
```

## Layout (Rev A)

| Oberseite | Unterseite (gespiegelt) |
|---|---|
| ![Oberseite](docs/layout_rev_a_oben.png) | ![Unterseite](docs/layout_rev_a_unten.png) |

Bestückungsdruck (3D-Ansicht aus `kicad-cli pcb render`): [`docs/bestueckung_rev_a_oben.png`](docs/bestueckung_rev_a_oben.png). Bestellung: [`docs/bestellung_jlcpcb.md`](docs/bestellung_jlcpcb.md).

Ablauf (KiCad-Python `"C:\Program Files\KiCad\10.0\bin\python.exe" -I …`, aus dem Projektordner):

```
tools\platine.py --neu      # Platine aus dem Schaltplan, freigegebene Platzierung (Tabelle PLATZ)
tools\route.py              # Thermovias, Vorrouten, Sperrflächen, Freerouting, GND-Flächen
tools\nacharbeit.py         # gezielte Handkorrekturen am übernommenen Lauf (siehe Skriptkopf)
tools\gnd_naehen.py         # Stitching-Vias: GND-Inseln an die Fläche der anderen Lage anbinden
tools\beschriftung.py       # Referenzen frei von Pads/Vias/Rand setzen, Polaritätsmarken prüfen
tools\pruefe_layout.py      # sechs Layoutvorgaben
python -I tools\layout_bilder.py   # PNGs nach docs/ (System-Python mit matplotlib)
```

- **Vorrouten** (`tools/vorrouten.py`, fixiert): Leistungspfad Eingang → Q1 → F1 → R4 → VM. Kelvin-Leitungen R4 → INA180 (0,25 mm). Step-down-Schleife. Obere Pinreihe des DRV8874. Fanout des INA180.
  - DRV8874: C14 um 180° gedreht und C15 um 0,5 mm verschoben, damit CPH/CPL kreuzungsfrei laufen und VM senkrecht zwischen den C15-Pads zur VM-Schiene gehen kann. Die GND-Pins gehen direkt aufs Exposed Pad.
  - INA180: Kelvin-Leitungen und R4 umschließen Pin 1/2/5. ISENSE_RAW läuft mit 0,2 mm allein durch den Kanal zwischen den Pinreihen zu R5. GND (Pin 2) geht über ein eigenes Via links neben dem Pin direkt auf die GND-Fläche unten; dafür liegt die linke Kelvin-Leitung 0,55 mm weiter links und C9 0,35 mm weiter links. +3V3 springt 3 mm über B.Cu zu C9 (C9 dafür gedreht). Das ist die einzige Signalleitung auf B.Cu unter dem INA180. Mindestbreite auf der ganzen Platine wieder 0,2 mm (`min_track_width`).
- **Sperrflächen während Freerouting:** B.Cu unter INA180, DRV8874 und den Komparatoren U6/U7 (geschlossene GND-Fläche). F.Cu über dem INA180 (kein Anschluss an die Kelvin-Pins). 0,6 mm Randstreifen, weil Freerouting den Kantenabstand nicht kennt. Dauerhaft: keine Leiterbahnen unter L1.
- **Freerouting** 2.6 (Java mit `-Xmx6g`) in zwei Stufen:
  1. nur Verbindungen herstellen, max. 15 min; Zwischenstand in `freerouting/` (nicht im Repo)
  2. Optimierung auf dem Zwischenstand, max. 20 Durchgänge bzw. 15 min

  Die Ergebnisse streuen von Lauf zu Lauf. Übernommen ist der erste vollständig verbundene Lauf (Lauf 5 von 6). `tools/nacharbeit.py` verlegt dort den Anschluss von TP5 weg vom Kelvin-Eingang IN−. Es baut den INA180-Anschluss auf ≥ 0,2 mm um, verbreitert drei 0,15-mm-Einschnürungen an U9 und streicht vier tote Reststücke.
- **GND-Flächen** (`tools/gnd_naehen.py`): Inselmodus „immer entfernen“ auf beiden Lagen, es bleiben also keine Inseln ohne Verbindung. 43 Stitching-Vias (0,6/0,3 mm): 7 binden Inseln an die Fläche der anderen Lage an (u. a. unter und links vom T-Display, unter den Komparatoren und an J7), 36 bilden ein lockeres Raster (≥ 7 mm Abstand). Ergebnis: 27 Inseln, 26 davon über Vias/THT im Flächenverbund. Die übrige ist 2,9 mm² groß und hängt an einem Pad von U9. Keine Insel unter 10 mm² ohne Anbindung.
- **Prüfung** (`tools/pruefe_layout.py`): alle sechs Punkte ok.
  - Kelvin-Anschluss: je eine 0,25-mm-Leitung an U3 Pin 3/4.
  - Leistungspfad: ≥ 0,8 mm (VM/OUT ≥ 0,5 mm). Ausnahmen: Pinreihe DRV8874 mit 0,4 mm, VIN-Abzweig zum Step-down-Eingang mit 0,6 mm.
  - RailCom-Netze: ≥ 3 mm vom Schaltknoten.
  - Step-down: keine Leiterbahn unter L1.
  - B.Cu ohne Signalleitungen unter INA180, DRV8874 und Komparatoren.
  - Antennenbereich kupferfrei.
- **Bestückungsdruck** (`tools/beschriftung.py`): Referenzen 0,8 mm / 0,15 mm, jeweils an der nächsten freien Stelle am Bauteil. Sie liegen nicht auf Pads, Vias, anderem Druck oder am Rand. Montagelöcher haben keine Referenz. R11 (100 k, zwischen R10 und R12) hat keinen freien Platz in Bauteilnähe und steht nur in der Bestückungsliste. Polaritäts- und Pin-1-Marken von Dioden, LEDs, Elko C11, ICs und Transistoren (31 Bauteile) liegen alle frei.
- **DRC** (kicad-cli, mit Schaltplanabgleich): 0 Fehler, 0 offene Verbindungen. 8 Warnungen, alle an unveränderten Bibliotheksumrissen:
  - 7 × `silk_edge_clearance`: Umrisse von J1 (DC-Buchse), J2–J4 (Klemmen) und J9 (XH-Stecker). Die Stecker ragen bewusst über die Platinenkante, der Hersteller schneidet den Druck am Rand ab.
  - 1 × `silk_over_copper`: Umriss von J1 über dem eigenen Pad 1 (Bibliotheksfootprint), wird beim Belichten ausgespart.
- **Kennzahlen:** 321 Vias (310 × 0,6/0,3 mm, 11 × 0,8/0,4 mm im Leistungspfad und an C11/D2), davon 12 Thermovias unter dem DRV8874 und 43 Stitching-Vias. Platine 100,1 × 72,1 mm.
  - Leiterbahnbreiten: VIN_RAW/VIN_PROT 1,0 mm (Pinanschlüsse 0,8 mm). VIN 1,0/0,8 mm, Abzweig Step-down 0,6 mm. TRK_A, ROLL_A/B, PROG_A/B durchgehend 0,8 mm. VM/OUT1/OUT2 0,5 mm (VM ab R4 0,8 mm), an der Pinreihe des DRV8874 0,4 mm, OUT2 kurz 0,3 mm (≤ 1 mm, Freerouting-Einschnürung am Pin). Kelvin 0,25 mm.

**Hinweis:** Das Layout ist autogeroutet. Unter Step-down, Eingang, DRV8874, INA180 und Komparatoren ist die GND-Fläche auf B.Cu geschlossen. Unter dem T-Display und links davon zerteilen Signalleitungen sie weiterhin. Die Teilflächen sind jetzt aber per Stitching-Vias mit der Oberseite verbunden. Für Rev B lohnt Handrouting der Logikleitungen (ESP32 ↔ TCA9555/RailCom/Flash-Halterung) auf F.Cu.

## Fertigungsdaten (JLCPCB)

Die Fertigungsdaten erzeugt [`fertigung.py`](fertigung.py) im Projektordner. Es ruft nur `kicad-cli` auf und braucht keine Plugins:

```
python fertigung.py            # Schaltplan-PDF, Stücklisten, Gerber, Bohrdaten, CPL
python fertigung.py --nur-bom  # nur PDF und Stücklisten (geht schon ohne Platine)
```

Die Dateien landen in `fertigung/`:

| Datei | Inhalt |
|---|---|
| `traeger_tdisplay_gerber.zip` | Gerber und Excellon-Bohrdaten (PTH/NPTH getrennt) |
| `traeger_tdisplay_bom_jlcpcb.csv` | BOM für JLCPCB: nur SMD, ohne DNP. Spalten: Comment, Designator, Footprint, LCSC Part # |
| `traeger_tdisplay_cpl_jlcpcb.csv` | Bestückungsdaten (CPL), nur SMD. Drehungen für JLCPCB korrigiert: SOT-23/-5/-6, TSOT-23, SOT-363 und Elko +180°, SOIC/TSSOP/HTSSOP +270° (Tabelle `DREH_KORREKTUR` in `fertigung.py`). In der Bestückungsvorschau von JLCPCB trotzdem kontrollieren, besonders K1, J5, D1–D10 |
| `traeger_tdisplay_tht_selbst.csv` | THT-Teile zum Selbstlöten und unbestückte Teile |

Ob ein Teil SMD oder THT ist, liest das Skript aus dem `(attr …)` des Footprints.

Änderungen bitte in `schaltung.py` machen, nicht im KiCad-Editor. Sonst überschreibt der nächste Lauf von `gen.py` sie.

Stand der Prüfung (2026-12-06):

- ERC: 0 Verstöße.
- Netzliste: 334 Pins, 0 Abweichungen, keine Netze mit nur einem Anschluss.
- Alle LCSC-Nummern sind bei JLCPCB gefunden und am Lager.

Pin-Zuordnungen nach Datenblatt:

| Bauteil | Pins |
|---|---|
| DRV8874 (PWP) | 1 EN, 2 PH, 3 nSLEEP, 4 nFAULT, 5 VREF, 6 IPROPI, 7 IMODE, 8 OUT1, 9 PGND, 10 OUT2, 11 VM, 12 VCP, 13 CPH, 14 CPL, 15 GND, 16 PMODE, PAD |
| AP63205 | 1 FB, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST |
| INA180A1 (Pinout A) | 1 OUT, 2 GND, 3 IN+, 4 IN−, 5 VS |
| MCP4017 | 1 VDD, 2 VSS, 3 SCL, 4 SDA, 5 B, 6 W; I2C-Adresse 0x2F, Einschaltwert Mitte |
| HFD4/5-SR | 1/8 Spule; COM 3/6, NC 2/7, NO 4/5 (wie Omron G6K-2). Eigener Footprint nötig: Raster 3,2/2,2/2,2 mm, Reihen 6,35 mm |

Offen für das Layout:

- Eigene Footprints (erzeugt von `tools/footprints.py`, Bibliothek `lib/traeger.pretty`): T-Display (2 × 12 Buchsen, Reihenabstand 22,86 mm, Sperrfläche unter der Antenne ab 53 mm von der USB-Kante), HFD4-SR (Lötbild Typ S), DC-005C (Langlöcher 1,6 × 0,9 mm).
- Am T-Display V1.2 nachmessen: Pin 1 bis USB-Kante (24,00 mm) und Reihenabstand.

