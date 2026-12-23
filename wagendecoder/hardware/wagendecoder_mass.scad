// =====================================================================
// Wagendecoder – Maße der Platine (zentrale Quelle)
// =====================================================================
// Diese Datei ist die EINZIGE Stelle für Platinenmaße, Passlöcher und
// Testpads. Alle mechanischen Teile (z. B. flash-halterung) binden sie per
//   include <../../wagendecoder/hardware/wagendecoder_mass.scad>
// ein. Ändert sich das Layout in KiCad, nur hier nachtragen.
//
// Koordinaten: mm, Ursprung = linke untere Platinenecke, Draufsicht von
// der Oberseite (F-Seite), x nach rechts, y nach oben.
// Hinweis KiCad: dort zeigt y nach unten -> y = platine_b - y_kicad.
//
// Stand: Layout Rev 1 (hardware/rev1, tools/platine.py). Passlöcher und
// Testpads liegen an den Platinenenden, außerhalb der Bauteilzone; dort
// drückt der Deckel gegen die Pogo-Pins.
// =====================================================================

wd_rev          = "Rev 1";

// --- Platine ---------------------------------------------------------
platine_l       = 50.0;   // Länge (x)
platine_b       = 8.0;    // Breite (y)
platine_d       = 0.8;    // Dicke

// --- Passlöcher: [x, y, Durchmesser] -----------------------------------
passloecher = [
    [ 2.5, 4.0, 1.2],
    [47.5, 4.0, 1.2],
];

// --- Testpads: [x, y] (Pad-Mitte) --------------------------------------
// Seite der Testpads: true = Unterseite (B-Seite, empfohlen: Bauteile oben
// per JLCPCB-Bestückung, Pads unten). false = Oberseite -> die Platine liegt
// in der Halterung umgedreht, die Halterung spiegelt dann automatisch.
pads_unten      = true;
pad_d           = 1.5;    // Pad-Durchmesser (nur für Darstellung)

pads_gleis = [            // Gleis A, Gleis B
    [ 5.5, 4.0],
    [44.5, 4.0],
];

pads_updi = [             // UPDI, GND, VCC (Raster 2,54 mm)
    [ 8.5, 4.0],
    [11.04, 4.0],
    [13.58, 4.0],
];

// --- Lötpads für Litzen (Seite OHNE Testpads): [x, y, Länge, Breite] (Pad-Mitte) ---
// Der Deckel der Halterung lässt darüber Platz für Lötstellen und Litzen.
loetpads = [
    [ 4.8, 6.5, 1.5, 1.8], [ 7.3, 6.5, 1.5, 1.8], [ 9.8, 6.5, 1.5, 1.8], [12.3, 6.5, 1.5, 1.8],  // GlA VS GND V+
    [ 4.8, 1.5, 1.5, 1.8], [ 7.3, 1.5, 1.5, 1.8], [ 9.8, 1.5, 1.5, 1.8], [12.3, 1.5, 1.5, 1.8],  // A4 A3 A2 A1
    [44.8, 4.0, 1.5, 1.8],                                                                       // GlB
];

// --- Bauteilzonen: [x, y, Länge, Breite, Höhe] --------------------------
// Auf der Seite OHNE Testpads (bei pads_unten = true: Oberseite).
// Dort spart der Deckel der Halterung Platz aus.
// Rev 1: 15–43 mm, höchstes Teil HT7533-1 (SOT-89) max. 1,6 mm.
bauteile_gegenseite = [
    [15.0, 0.0, 28.0, 8.0, 1.6],
];
// Auf der Seite MIT Testpads (meist leer). Dort spart die Basis Platz aus.
bauteile_padseite = [
];

// --- Panel-Stege: x-Mitte, Breite ------------------------------------------
// An beiden Längskanten bleiben nach dem Heraustrennen aus dem Panel kleine
// Reste (bis ca. 0,3 mm). Die Halterung spart dort im Fach Platz aus.
stege = [
    [14.1, 2.0],
    [44.5, 2.0],
];
steg_rest = 0.4;          // Freistich in y je Seite
