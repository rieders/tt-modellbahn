# Trägerplatine T-Display S3 (Teststand / Programmierpult)

**Status:** Konzept freigegeben (2026-12-06), Schaltplan in Arbeit (KiCad 8).
Pinbelegung und Board-Maße: [`../../docs/prototyp_tdisplay_s3.md`](../../docs/prototyp_tdisplay_s3.md)

## Blockschaltbild

```
 DC 5,5/2,1 ─┐                                                  ┌──► Klemme ROLLEN (5,08)
 Klemme IN  ─┴► Verpolschutz ─► PTC 2 A ─► TVS 24 V ─► VM ──┐    │
                (P-FET)                       │            │    │ DPDT-Relais
                                              ▼            ▼    │ (abgefallen = PROG)
                                         Step-down     DRV8874 ─► RailCom-Shunt ─┼──► Klemme PROG (5,08)
                                         5 V / 2 A     OUT1/OUT2   10 Ω ∥ Dioden  │
                                              │          │  │          │        └──► XH-10 Flash-Halterung
             +5V_TD ◄── Schottky ◄────────────┤       PGND IPROPI      │             (Gleis A/B, UPDI, LEDs)
             (T-Display P2-1)                 │          │    │        ▼
                                              ├► Relais  ▼    ▼   Fenster-Komparator
                                              └► LED 5V Shunt MCP4017   (2 × LMV331)
                                                    0,1 Ω  (R_IPROPI,  │
                                                     │      I2C)       │
                                                  INA180A1             │
                                                     │                 │
 ┌──────────── T-Display S3 (ESP32-S3) ──────────────┼─────────────────┼──────┐
 │ GPIO1 ◄── I_SENSE ────────────────────────────────┘                 │      │
 │ GPIO10 ◄── RC_RX (UART1) ◄──────────────────────────────────────────┘      │
 │ GPIO13 ──► DCC_PH (RMT)   GPIO12 ──► DCC_EN (Cutout)   GPIO11 ◄── nFAULT   │
 │ GPIO17/18 ──► UPDI (UART2, 4,7 k) ──► JST-PH-3 + XH-10                     │
 │ GPIO16/21/2 ◄── Encoder A/B/SW (JST-PH-5, Deckel)                          │
 │ GPIO43/44 ═══ I2C ══► TCA9555 (nSLEEP, Relais, LEDs, Test-LEDs, VTGT)      │
 │                   ══► MCP4017   ══► Qwiic (JST-SH-4)                       │
 │ 3V3 (AP2112 auf dem T-Display) ──► Logik der Trägerplatine                 │
 └────────────────────────────────────────────────────────────────────────────┘
```

## Funktion

### Versorgung

- Eingang 15–18 V über DC-Buchse oder parallele Schraubklemme.
- Verpolschutz mit P-MOSFET (AO4407A), das Gate klemmt eine 12-V-Z-Diode.
- Danach PTC 2 A und TVS SMBJ24A.
- Step-down **AP63205** (fest 5 V, 2 A, 32 V Eingang, kaum Außenbeschaltung).
- Der +5V-Pin des T-Display wird über eine Schottky-Diode gespeist. So versorgt ein USB-Kabel ohne Netzteil nicht die ganze Trägerplatine rückwärts.
- Die Logik (Expander, Komparatoren, INA180, Poti) läuft an den 3,3 V des T-Display. Sie braucht unter 20 mA.

### DCC-Endstufe DRV8874

- PH/EN-Modus. PH führt das DCC-Signal (RMT).
- EN = 0 schaltet die Bremse (beide Low-Side-FETs an) und schließt damit das Gleis kurz. Genau das verlangt der RailCom-Cutout.
- **Begründung DRV8874:** 37 V, 6 A Spitze, Stromspiegel IPROPI mit einstellbarer ITRIP-Regelung, interner Überstrom- und Übertemperaturschutz mit nFAULT. Im Lager sind 3077 Stück.
  - Ausweichteil bei Lieferproblemen: DRV8876 (3,5 A, gleiche Pinbelegung, über 29 000 im Lager).

### Strombegrenzung, einstellbar

- Der Sollwert entsteht über ITRIP: I = VREF / (R_IPROPI · 455 µA/A).
  - VREF ist ein fester Teiler mit 2,5 V.
  - R_IPROPI = 2,2 kΩ + Digitalpoti MCP4017 (50 kΩ, I2C).
- Damit sind etwa 2,5 A bis 0,1 A einstellbar.
- Programmiergleis: 250 mA.
- Einschaltwert (Poti in Mitte): ca. 200 mA, also sicher.

### Strommessung und Kurzschluss

- Shunt 0,1 Ω in PGND, dahinter INA180A1 (20 V/V), also 2 V/A an GPIO1 (ADC1). Messbereich bis ca. 1,5 A.
- Ein DCC-ACK (60 mA) ergibt 120 mV.
- Kurzschlussabschaltung dreistufig:
  1. ITRIP begrenzt sofort.
  2. Der DRV8874 schaltet bei hartem Kurzschluss selbst ab (nFAULT, rote LED in Hardware).
  3. Die Firmware schaltet ab, wenn I_SENSE über der Grenze liegt (z. B. 100 ms), und meldet es auf dem Display.

### Gleisausgänge

- DPDT-Relais HFD4/5-SR (2 A) schaltet beide Pole um.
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
- Rot: Fehler (nFAULT oder Expander).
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
| Relais DPDT 5 V 2 A | HFD4/5-SR | C64399 | SMD | Ext | 22722 |
| Relaistreiber | AO3400A | C20917 | SOT-23 | **Basic** | 1,05 M |
| Freilaufdiode | 1N4148W | C81598 | SOD-123 | **Basic** | 3,63 M |
| VTGT-Schalter | AO3401A | C15127 | SOT-23 | **Basic** | 1,3 M |
| DC-Buchse 5,5/2,1 (24 V 3 A) | DC-005C-20A | C84007 | THT | Ext | 10494 |
| Schraubklemme 5,0 mm (3×) | KF301-5.0-2P | C474881 | THT | Ext | 163432 |
| Buchsenleiste 1×12 (2×) | HX PM2.54-1x12P ZC | C41417324 | THT | Ext | 869 |
| Flash-Halterung | S10B-XH-A-1 | C491718 | THT, rechtwinklig | Ext | 11169 |
| UPDI | S3B-PH-K-S | C157929 | THT, rechtwinklig | Ext | 93946 |
| Encoder | B5B-PH-K-S | C157993 | THT, stehend | Ext | 202832 |
| Qwiic | SM04B-SRSS-TB | C160404 | SMD | Ext | 21669 |
| LED grün / gelb / rot | KT-0805G / KT-0805Y / NCD0805R1 | C2297 / C2296 / C84256 | 0805 | **Basic** | |
| Elko VM 47 µF 35 V | MVK35V47M6.3*6 | C165542 | SMD 6,3 | Ext | 2151 |
| Kerko 10 µF 50 V | CL31A106KBHNNNE | C13585 | 1206 | **Basic** | 4,0 M |
| Kerko 22 µF 25 V (5 V-Ausgang) | CL32A226KAJNNNE | C52306 | 1210 | Ext | 62971 |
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
3. **Strom:** Messbereich 1,5 A, Begrenzung bis 2,5 A einstellbar.
4. **Bestückung:** THT-Teile (Klemmen, Buchsen, Stecker, Buchsenleisten) werden selbst gelötet. Die JLCPCB-BOM/CPL enthält nur SMD, die THT-Teile stehen in einer separaten Liste.
5. **Tasten:** BOOT/KEY bekommen Druckstifte senkrecht durch die Front. RST bleibt unbedient.

**Noch offen:** Die Board-Maße des T-Display V1.2 sind nicht nachgemessen (Pin 1 bis USB-Kante, Reihenabstand). Bis dahin gelten die LilyGO-Werte 24,00 / 22,86 mm.
