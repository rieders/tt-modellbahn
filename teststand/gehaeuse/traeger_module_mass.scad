// ERZEUGT von tools/pcb_mass_module.py aus hardware/traeger_module/traeger_module.kicad_pcb
// Nicht von Hand ändern – nach Layoutänderungen das Skript erneut laufen lassen.
// Koordinaten: mm ab linker hinterer Platinenecke, x nach rechts, y nach vorn.

pcb_b = 100.000;   // Breite (x)
pcb_t = 72.000;    // Tiefe (y)
pcb_d = 1.6;
pcb_kontur = [[98.143, 0.003], [98.426, 0.043], [98.7, 0.124], [98.96, 0.242], [99.2, 0.397], [99.416, 0.584], [99.603, 0.8], [99.758, 1.04], [99.876, 1.3], [99.957, 1.574], [99.997, 1.857], [100.0, 2.0], [100.0, 70.0], [99.997, 70.143], [99.957, 70.426], [99.876, 70.7], [99.758, 70.96], [99.603, 71.2], [99.416, 71.416], [99.2, 71.603], [98.96, 71.758], [98.7, 71.876], [98.426, 71.957], [98.143, 71.997], [98.0, 72.0], [2.0, 72.0], [1.857, 71.997], [1.574, 71.957], [1.3, 71.876], [1.04, 71.758], [0.8, 71.603], [0.584, 71.416], [0.397, 71.2], [0.242, 70.96], [0.124, 70.7], [0.043, 70.426], [0.003, 70.143], [0.0, 70.0], [0.0, 2.0], [0.003, 1.857], [0.043, 1.574], [0.124, 1.3], [0.242, 1.04], [0.397, 0.8], [0.584, 0.584], [0.8, 0.397], [1.04, 0.242], [1.3, 0.124], [1.574, 0.043], [1.857, 0.003], [2.0, 0.0], [98.0, 0.0]];

// Befestigungslöcher M3: [Name, x, y]
pcb_loecher = [["H1", 4.0, 4.0], ["H2", 96.0, 4.0], ["H3", 4.0, 41.5], ["H4", 96.0, 68.0]];

// T-Display S3: USB-Platinenkante (x), Mitte quer (y), Reihe P1 (y)
td_usb_x = 0.500;
td_mitte_y = 58.500;
td_p1_y = 47.070;

// Bauteile: [Ref, x0, y0, x1, y1, Höhe] (Courtyard-Hüllquader, Höhe mit gesteckten Modulen/Steckern)
pcb_bauteile = [
    ["A1", 33.343, 0.414, 59.355, 20.345, 14.0],   // Adafruit_INA219_904
    ["A2", 62.505, 1.155, 78.845, 20.085, 14.0],   // Pololu_DRV8876_Carrier
    ["C1", 53.307, 37.553, 60.195, 44.447, 12.5],   // CP_Radial_D6.3mm_P2.50mm
    ["C2", 59.355, 18.405, 62.445, 25.595, 6.5],   // C_Disc_D5.0mm_W2.5mm_P5.00mm
    ["C3", 79.207, 11.707, 89.795, 22.293, 17.5],   // CP_Radial_D10.0mm_P5.00mm
    ["C4", 80.405, 22.455, 87.595, 25.545, 6.5],   // C_Disc_D5.0mm_W2.5mm_P5.00mm
    ["C5", 78.405, 45.455, 85.595, 48.545, 6.5],   // C_Disc_D5.0mm_W2.5mm_P5.00mm
    ["C6", 43.805, 62.455, 50.995, 65.545, 3.5],   // C_Disc_D5.0mm_W2.5mm_P5.00mm
    ["D1", 21.905, 8.205, 31.715, 10.795, 2.5],   // D_DO-35_SOD27_P7.62mm_Horizontal
    ["D3", 55.355, 24.445, 58.645, 37.395, 3.2],   // D_DO-41_SOD81_P10.16mm_Horizontal
    ["F1", 20.095, 11.455, 28.985, 15.545, 13.0],   // PTC_Radial_P5.08mm_W8.0mm
    ["J1", 8.455, -0.545, 19.695, 14.745, 11.0],   // DC-005C
    ["J2", 79.825, 0.355, 91.085, 11.255, 10.0],   // TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal
    ["J3", 70.185, 61.685, 81.435, 65.315, 8.5],   // PinHeader_1x04_P2.54mm_Vertical
    ["J4", 70.185, 67.185, 83.975, 70.815, 22.5],   // PinHeader_1x05_P2.54mm_Vertical
    ["J5", 91.605, 54.505, 100.295, 63.495, 6.0],   // JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal
    ["J6", 88.055, 24.505, 100.645, 52.995, 7.0],   // JST_XH_S10B-XH-A-1_1x10_P2.50mm_Horizontal
    ["JP1", 79.305, 52.705, 82.695, 55.295, 0.1],   // SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm
    ["Q1", 19.745, 2.555, 30.335, 7.545, 19.0],   // TO-220-3_Vertical
    ["R1", 18.905, 15.955, 31.255, 19.045, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R2", 84.455, 49.745, 87.545, 62.095, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R3", 64.905, 45.455, 77.255, 48.545, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R4", 64.905, 48.955, 77.255, 52.045, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R5", 64.905, 52.455, 77.255, 55.545, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R6", 64.905, 55.955, 77.255, 59.045, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R7", 34.905, 58.955, 47.255, 62.045, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["R8", 64.905, 29.755, 77.255, 32.845, 3.0],   // R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
    ["TP1", 77.958, 26.458, 82.045, 30.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP10", 72.458, 38.958, 76.545, 43.042, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP11", 76.958, 38.958, 81.045, 43.042, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP2", 82.458, 26.458, 86.545, 30.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP3", 63.458, 34.458, 67.545, 38.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP4", 67.958, 34.458, 72.045, 38.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP5", 72.458, 34.458, 76.545, 38.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP6", 76.958, 34.458, 81.045, 38.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP7", 81.458, 34.458, 85.545, 38.542, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP8", 63.458, 38.958, 67.545, 43.042, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["TP9", 67.958, 38.958, 72.045, 43.042, 7.0],   // TestPoint_THTPad_D3.0mm_Drill1.5mm
    ["U1", 9.055, 21.605, 52.945, 43.395, 16.5],   // LM2596_Modul
];

// Benannte Positionen fürs Gehäuse
pos_dc = [13.5, 0.0];          // DC-Buchse
kasten_dc = [8.455, -0.545, 19.695, 14.745, 11.0];
klemmen = [["GLEIS", [88.0, 5.5], [82.92, 5.5]]];   // Schraubklemme: Name, Pad 1, Pad 2
kasten_klemmen = [[79.825, 0.355, 91.085, 11.255, 10.0]];
kasten_flash = [88.055, 24.505, 100.645, 52.995, 7.0];      // JST-XH 10 liegend, Öffnung rechts
kasten_updi = [91.605, 54.505, 100.295, 63.495, 6.0];       // JST-PH 3 liegend, Öffnung rechts
kasten_drv = [62.505, 1.155, 78.845, 20.085, 14.0];        // Pololu DRV8876 (Lüftung)
pos_loetoesen_bananen = [[80.0, 28.5], [84.5, 28.5]];   // A rot, B schwarz
leds = [["POWER", [86.77, 67.5]], ["GLEIS", [69.27, 27.0]]];   // 3-mm-LEDs, Mitte zwischen den Pads
