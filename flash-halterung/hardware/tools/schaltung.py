"""Schaltung der Adapterplatine für die Flash-Halterung – einzige Quelle für Bauteile und Netze.

Aufruf (aus tools/):  python gen.py
Nur THT, unbestückt bestellt, selbst gelötet.
"""
from kicad_gen import Block, Part, Sheet

R_THT = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'
LED3 = 'LED_THT:LED_D3.0mm'
XH10 = 'Connector_JST:JST_XH_S10B-XH-A-1_1x10_P2.50mm_Horizontal'

# ------------------------------------------------------------------ Stecker, Belegung wie J6 der Trägerplatine Rev M
J_PULT = Part('J1', 'Connector_Generic:Conn_01x10', 'Pult (10-pol)',
              {1: 'GLEIS_A', 2: 'GLEIS_B', 3: 'UPDI', 4: 'GND', 5: 'VCC', 6: 'L1', 7: 'L2', 8: 'L3', 9: 'L4', 10: 'GND'},
              XH10, mpn='MOLEX 22057105', note='THT')   # Mini-SPOX, passt in den XH-Footprint


def POGO(ref, net, name):
    return Part(ref, 'Connector:TestPoint', name, {1: net}, 'flash:Pogo_P75', mpn='P75-B1', note='Pogo-Pin P75')


# Reihenfolge wie pads_gleis + pads_updi in wagendecoder_mass.scad
POGOS = [POGO('P1', 'GLEIS_A', 'Gleis A'), POGO('P2', 'GLEIS_B', 'Gleis B'), POGO('P3', 'UPDI', 'UPDI'),
         POGO('P4', 'GND', 'GND'), POGO('P5', 'VCC', 'VCC')]

# ------------------------------------------------------------------ Test-LEDs
# 470 Ω: bei 3,3 V und roter LED (2,0 V) ca. 2,8 mA. Rev A hat zusätzlich 270 Ω auf der Trägerplatine (dann ca. 1,8 mA).
# Rev M steuert die LEDs nicht an (J6 Pin 6–9 offen) – Bestückung optional.
R_LED = [Part(f'R{i}', 'Device:R', '470R', {1: f'L{i}', 2: f'LA{i}'}, R_THT, mpn='METALL 470', note='THT, optional')
         for i in range(1, 5)]
D_LED = [Part(f'D{i}', 'Device:LED', 'rot 2 mA', {1: 'GND', 2: f'LA{i}'}, LED3, mpn='LED 3mm rot Low-Current',
              note='THT, optional') for i in range(1, 5)]

PASS = [Part(f'S{i}', 'Connector:TestPoint', 'Stahlstift 1,0', {1: None}, 'flash:Stahlstift_D1.0', in_bom=False,
             note='optional statt gedrucktem Passstift') for i in (1, 2)]
PWR = [Part('#FLG01', 'power:PWR_FLAG', 'PWR_FLAG', {1: 'GND'}, in_bom=False)]

blatt = Sheet('Adapter', 'adapter.kicad_sch', 2, [
    Block('Stecker zum Pult (Mini-SPOX 10, 1:1 wie J6 Rev M)', 20, 30, 120, [J_PULT] + PWR),
    Block('Pogo-Pins P75 auf die Testpads des Wagendecoders', 160, 30, 200, POGOS),
    Block('Test-LEDs (optional)', 20, 130, 200, R_LED + D_LED),
    Block('Optionale Stahlstifte in den Passlöchern', 240, 130, 100, PASS),
], notes=[(20, 220, 'VCC = 3,3 V vom Pult (JP1 der Rev M geschlossen), nur zum Flashen, höchstens ca. 50 mA.\n'
                    'Gleis A/B gehen nur an die Pogo-Pins.')])
BLAETTER = [blatt]

H = [Part(f'H{i}', 'Mechanical:MountingHole', 'Zapfen 2,7', {}, 'flash:Zapfenloch_D2.7', '', in_bom=False)
     for i in range(1, 5)]
ROOT_BLOCKS = [Block('Löcher für die Zapfen der Bodenplatte', 30, 100, 160, H)]
ROOT_NOTES = [(30, 140, 'Adapterplatine Flash-Halterung (Wagendecoder), 55 × 34,8 mm, 1,6 mm, nur THT\n'
                        'Pin-Positionen: wagendecoder/hardware/wagendecoder_mass.scad\n'
                        'Schaltplan wird aus tools/schaltung.py erzeugt (python gen.py) – Änderungen dort vornehmen.')]
