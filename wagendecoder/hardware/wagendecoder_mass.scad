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
// !!! VORLÄUFIGE WERTE – das Layout (Rev 1) existiert noch nicht. !!!
// Empfehlung fürs Layout: Passlöcher und Testpads an die Platinenenden,
// außerhalb der Bauteilzone, damit der Deckel dort gegendrücken kann.
// =====================================================================

wd_rev          = "Rev 1 (vorläufig)";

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

// --- Bauteilzonen: [x, y, Länge, Breite, Höhe] --------------------------
// Auf der Seite OHNE Testpads (bei pads_unten = true: Oberseite).
// Dort spart der Deckel der Halterung Platz aus.
bauteile_gegenseite = [
    [16.0, 0.0, 26.0, 8.0, 1.8],
];
// Auf der Seite MIT Testpads (meist leer). Dort spart die Basis Platz aus.
bauteile_padseite = [
];
