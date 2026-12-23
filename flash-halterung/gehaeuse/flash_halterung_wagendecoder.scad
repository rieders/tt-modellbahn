// =====================================================================
// Flash-Halterung für den Wagendecoder (TT-Modellbahn)
// =====================================================================
// Parametrische Programmier-/Testhalterung („Nadelbett“):
//  - Basis mit Fach für die Platine und 2 Passstiften
//  - Pogo-Pins (P75) von unten auf 2 Gleispads + 3 UPDI-Pads, eingelötet
//    in eine Adapterplatine (../hardware); die Basis führt nur ihre Köpfe
//  - Klappdeckel mit Scharnier (Stift aus 1,75-mm-Filament), drückt die
//    Platine auf die Pins; Magnete (verdeckt, Druckpause) halten ihn
//    geschlossen, optional zusätzlich rastende Schnapphaken
//  - 4 Test-LEDs (3 mm) vorn, XH-10-Buchse hinten (Kabel zum Programmierpult)
//  - Bodenplatte (M2-Schrauben) trägt die Adapterplatine auf Säulen mit Zapfen
//  - Deckel mit Aussparungen über den Lötpads: Flashen mit angelöteten Litzen
//
// Alle Platinenmaße, Passlöcher und Padpositionen kommen aus dem
// Wagendecoder-Layout (zentrale Datei, siehe unten). Ändert sich das
// Layout, passt sich die Halterung automatisch an.
//
// Koordinaten: x = Platinenlänge (links→rechts), y = von vorn (LEDs)
// nach hinten (Scharnier), z nach oben. Einheiten mm.
// Druckbett max. 220 × 220 mm.
// =====================================================================

include <../../wagendecoder/hardware/wagendecoder_mass.scad>
// Echte Bauteilquader aus dem Layout (erzeugt von wagendecoder/hardware/rev1/tools/pruefe_mass.py)
include <../../wagendecoder/hardware/wagendecoder_bauteile.scad>
// Adapterplatine: Kontur, Pins, LEDs, Bauteile (erzeugt von flash-halterung/hardware/tools/platine.py)
include <../hardware/adapter_mass.scad>

/* [Ausgabe] */
// Welches Teil? zusammenbau = Vorschau, druckplatte = alle Druckteile
teil = "zusammenbau"; // [zusammenbau, druckplatte, basis, deckel, boden, loetlehre, lochprobe, magnetprobe, kollision_deckel, kollision_basis, kollision_litzen, kollision_adapter, kollision_boden]
// Deckelwinkel in der Vorschau (0 = zu)
deckel_winkel = 0; // [0:5:110]

/* [Pogo-Pins P75] */
// Gesamtlänge P75 (Datenblatt prüfen)
pogo_laenge     = 16.5;
// Führungsbohrung im Fachboden: Der Pin muss leicht gleiten (Presssitz laut Lochprobe 2026-12-08: 1,3 mm)
pogo_bohrung    = 1.6;
// Überstand der Spitze über den Fachboden = genutzter Federweg (P75: ca. 2/3 des Hubs)
pogo_ueberstand = 1.5;
// Überstand des Pin-Endes unter der Adapterplatine (Lötstelle)
pogo_loet       = 1.0;

/* [Basis] */
wand         = 2.0;
// Deckenstärke der Basis (Fachboden liegt darin)
deck_t       = 4.0;
// Rand links/rechts neben der Platine (Platz für Magnete)
rand_x       = 11.0;
// Rand vor/hinter der Platine unter dem Deckel
rand_y       = 6.0;
// Tiefe des LED-Streifens vorn
led_streifen = 13.0;
// Spiel der Platine im Fach (je Seite)
spiel        = 0.15;
// Freiraum zwischen Pin-Enden und Bodenplatte
boden_frei   = 3.0;

/* [Passstifte] */
passstift_spiel = 0.1;   // Radius-Untermaß gegenüber Passloch
passstift_ueber = 1.0;   // Überstand über Platinenoberseite
// true = Stahlstifte Ø 1,0 × 17 mm in die Adapterplatine löten statt gedruckter Stifte
passstift_stahl = false;

/* [Deckel und Scharnier] */
deckel_d         = 6.0;
scharnier_spalt  = 0.4;
// Bohrung für Scharnierstift (1,75-mm-Filament)
scharnier_stift  = 1.9;
// Breite der beiden Scharnierlaschen der Basis
lasche_b         = 10.0;

/* [Aussparungen für Litzen im Deckel] */
litze_h     = 2.5;    // Höhe über der Platine (Lötstelle + Litze)
litze_spiel = 0.25;   // Zugabe um die Lötpads
litze_fuge  = 0.55;   // seitliche Zugabe in einer Padreihe: > halbe Lücke, damit keine dünnen Stege bleiben

/* [Magnete] */
// Durchmesser der Magnete
magnet_d      = 5.0;
// Gesamthöhe je Tasche (Standard: zwei gestapelte 5 × 1 mm)
magnet_h      = 2.0;
magnet_zugabe_d = 0.4;   // Zugabe auf den Durchmesser (FDM-Untermaß)
magnet_zugabe_h = 0.1;   // Zugabe auf die Taschenhöhe
// Wand zwischen Magnet und Trennfläche (0,4 = 2 Lagen à 0,2; Einbau per Druckpause). 0 = Tasche offen, Magnet einkleben
magnet_wand   = 0.4;

/* [Schnapphaken (optional)] */
// Rastende Schnapphaken links und rechts am Deckel, falls die Magnete gegen die Pogo-Pins nicht reichen
schnapper       = false;
schnapper_b     = 6.0;   // Breite (y)
schnapper_d     = 1.2;   // Armstärke (x), bestimmt die Federkraft
schnapper_nase  = 0.6;   // Eingriff der Rastnase in die Basiswand
schnapper_tiefe = 5.0;   // Armlänge unter der Trennfläche
schnapper_spalt = 0.3;   // Abstand Arm – Basiswand

/* [LEDs] */
led_d        = 3.0;
led_kragen_d = 3.9;
led_abstand  = 10.0;
led_texte    = ["1", "2", "3", "4"];

/* [Boden] */
boden_d        = 2.0;
dom            = 6.0;    // Schraubdom (quadratisch)
schraube_kern  = 1.6;    // M2 in Kunststoff
schraube_d     = 2.4;    // Durchgang M2
schraube_kopf  = 4.2;    // Senkkopf M2
saeule_d       = 5.5;    // Säulen unter der Adapterplatine
zapfen_d       = 2.4;    // Zapfen in den 2,7-mm-Löchern
// Stützen ohne Zapfen neben den Pogo-Pins (Adapter-Koordinaten)
stuetzen       = [[20.5, 20.7], [38.5, 20.7]];
xh_spiel       = 0.3;    // Luft um die XH-Buchse

/* [Sonstiges] */
beschriftung = true;
$fn = 48;

// ---------------------------------------------------------------------
// Abgeleitete Maße
// ---------------------------------------------------------------------

L        = platine_l + 2 * rand_x;              // Breite (x)
deckel_y0 = led_streifen;                       // Deckelvorderkante
deckel_t = platine_b + 2 * rand_y;              // Tiefe der Deckelzone
r        = deckel_d / 2;                        // Scharnierradius
achse_y  = deckel_y0 + deckel_t + r + scharnier_spalt;
T        = achse_y + r;                         // Tiefe (y)
H        = platine_d + pogo_laenge - pogo_ueberstand + boden_frei; // Höhe Basis
achse_z  = H + r;

z_fach   = H - platine_d;                       // Fachboden
z_decke  = H - deck_t;                          // Unterseite Decke

bx0 = rand_x;                                   // Platinenecke in der Halterung
by0 = deckel_y0 + rand_y;

// Adapterplatine in der Halterung
ax0 = bx0 - adapter_dec[0];
ay0 = by0 - adapter_dec[1];
z_ad = boden_frei + pogo_loet;                  // Unterseite Adapterplatine
z_ao = z_ad + adapter_d;                        // Oberseite
xh = adapter_teile[search(["J1"], adapter_teile, 1, 5)[0]];   // XH-Buchse
xh_x0 = ax0 + xh[0] - xh_spiel;
xh_b  = xh[2] + 2 * xh_spiel;
led_y = led_streifen * 0.6;

magnet_y = deckel_y0 + magnet_d / 2 + 2;
magnet_x = [rand_x / 2, L - rand_x / 2];
magnet_tiefe = magnet_h + magnet_zugabe_h;      // Taschenhöhe
magnet_dt    = magnet_d + magnet_zugabe_d;      // Taschendurchmesser

schnapper_y  = magnet_y;                        // Mitte der Schnapphaken (y)
schnapper_z0 = H - schnapper_tiefe;             // Unterkante Arm / Rastnase
schnapper_nh = 2 * (schnapper_nase + schnapper_spalt); // Nasenhöhe (45°-Flanken)

dome_pos = [
    [wand + dom / 2,     wand + dom / 2],
    [L - wand - dom / 2, wand + dom / 2],
    [wand + dom / 2,     T - wand - dom / 2],
    [L - wand - dom / 2, T - wand - dom / 2],
];

alle_pads = concat(pads_gleis, pads_updi);

// Layout-Koordinaten -> Draufsicht in der Halterung. Liegen die Pads auf
// der Oberseite, wird die Platine um die Längsachse gewendet (y gespiegelt).
function tp(p) = pads_unten ? [p[0], p[1]] : [p[0], platine_b - p[1]];
function tr(q) = pads_unten ? q : [q[0], platine_b - q[1] - q[3], q[2], q[3], q[4]];
function led_x(i) = L / 2 + (i - (len(led_texte) - 1) / 2) * led_abstand;

// ---------------------------------------------------------------------
// Plausibilitätsprüfungen
// ---------------------------------------------------------------------
for (i = [0 : len(alle_pads) - 1])
    assert(norm(adapter_pogo[i] - adapter_dec - alle_pads[i]) < 0.01, "Adapterplatine passt nicht zu den Testpads: platine.py --neu");
assert(pads_unten, "Adapterplatine ist für Testpads auf der Unterseite ausgelegt");
assert(len(led_texte) == len(adapter_led), "led_texte: Anzahl passt nicht zur Adapterplatine");
for (i = [0 : len(led_texte) - 1])
    assert(norm([ax0, ay0] + adapter_led[i] - [led_x(i), led_y]) < 0.01, "LED-Lage passt nicht zur Adapterplatine");
assert(abs(ay0 + xh[1] + xh[3] - T) < 0.1, "XH-Buchse schließt nicht bündig mit der Rückwand ab");
assert(ay0 >= wand + 0.2 && ay0 + adapter_b <= T - wand - 0.2, "Adapterplatine passt nicht zwischen Vorder- und Rückwand");
assert(z_ao + xh[4] + 1 <= z_decke, "XH-Buchse stößt an die Decke");
for (s = stuetzen, l = adapter_loet)
    assert(norm(s - [l[0], l[1]]) > saeule_d / 2 + l[2] / 2 + 0.3, str("Stütze ", s, " steht auf einer Lötstelle"));
assert(deck_t > platine_d + 1, "deck_t zu klein für das Platinenfach");
assert(magnet_wand == 0 || magnet_wand >= 0.2, "magnet_wand: 0 (offen) oder mind. eine Lage (0,2)");
assert(magnet_wand + magnet_tiefe <= deck_t - 0.8, "Magnettasche zu tief für deck_t (Boden < 0,8 mm)");
assert(magnet_wand + magnet_tiefe <= deckel_d - 0.8, "Magnettasche zu tief für deckel_d (Rest < 0,8 mm)");
// Wand um die Magnettasche: mind. 1,2 mm zur Außenwand (Seite, Deckelvorderkante) und zum Platinenfach
assert(magnet_x[0] - magnet_dt / 2 >= 1.2, "Magnettasche: Wand zur Seitenwand < 1,2 mm");
assert(magnet_y - magnet_dt / 2 - deckel_y0 >= 1.2, "Magnettasche: Wand zur Deckelvorderkante < 1,2 mm");
assert((bx0 - spiel) - (magnet_x[0] + magnet_dt / 2) >= 1.2, "Magnettasche: Wand zum Platinenfach < 1,2 mm");
assert(!schnapper || schnapper_z0 - 1 > 0, "schnapper_tiefe zu groß");
assert(!schnapper || schnapper_nase + 0.2 <= wand - 0.8, "Rastnase zu tief für die Wandstärke");
assert(L <= 220 && T <= 220, "Teil größer als Druckbett");
for (p = concat(alle_pads, passloecher))
    assert(p[0] > 0 && p[0] < platine_l && p[1] > 0 && p[1] < platine_b,
           str("Pad/Passloch außerhalb der Platine: ", p));

echo(str("Flash-Halterung Wagendecoder ", wd_rev, ": Basis ", L, " × ", T, " × ", H,
         " mm, Deckel ", deckel_d, " mm, Adapterplatine Unterseite z = ", z_ad, " mm"));
if (magnet_wand > 0)
    echo(str("Magnettasche Ø ", magnet_dt, " × ", magnet_tiefe, " mm. ",
             "Magnete per Druckpause einlegen: Basis Pause bei Z = ", H - magnet_wand,
             " mm, Deckel (Oberseite unten gedruckt) Pause bei Z = ", deckel_d - magnet_wand,
             " mm; je Tasche ", magnet_h, " mm Magnet"));
if (schnapper) echo("Schnapphaken aktiv");

// Magnettasche an der Trennfläche z_trenn; seite = -1 (Basis, darunter) oder +1 (Deckel, darüber)
module magnettasche(x, z_trenn, seite) {
    dt = magnet_dt;
    if (magnet_wand > 0)
        translate([x, magnet_y, seite < 0 ? z_trenn - magnet_wand - magnet_tiefe : z_trenn + magnet_wand])
            cylinder(d = dt, h = magnet_tiefe);
    else
        translate([x, magnet_y, seite < 0 ? z_trenn - magnet_tiefe : z_trenn - 1])
            cylinder(d = dt, h = magnet_tiefe + 1);
}

// Schnapphaken-Querschnitt in der x-z-Ebene (linke Seite, Basiswand bei x = 0)
module schnapp_profil(zugabe = 0) {
    polygon([
        [-1,                        schnapper_z0 - zugabe - (1 - schnapper_spalt)],
        [schnapper_nase + zugabe,   schnapper_z0 + schnapper_nh / 2],
        [-1,                        schnapper_z0 + schnapper_nh + zugabe + (1 - schnapper_spalt)],
    ]);
}

module schnapp_extrude(b) {
    translate([0, schnapper_y + b / 2, 0]) rotate([90, 0, 0]) linear_extrude(b) children();
}

// Arm mit Rastnase (linke Seite), hängt am Deckel
module schnapparm() {
    y0 = schnapper_y - schnapper_b / 2;
    translate([-schnapper_spalt - schnapper_d, y0, schnapper_z0])
        cube([schnapper_d, schnapper_b, H + deckel_d - schnapper_z0]);
    translate([-schnapper_spalt - schnapper_d, y0, H])
        cube([schnapper_d + schnapper_spalt + 0.01, schnapper_b, deckel_d]);
    schnapp_extrude(schnapper_b) intersection() {
        schnapp_profil(0);
        translate([-schnapper_spalt - 0.01, schnapper_z0 - 1]) square([schnapper_nase + schnapper_spalt + 1, schnapper_nh + 2]);
    }
}

// Rastnut in der Basiswand (linke Seite)
module schnappnut() {
    schnapp_extrude(schnapper_b + 2) schnapp_profil(0.2);
}

// ---------------------------------------------------------------------
// Basis
// ---------------------------------------------------------------------
module scharnierlasche(x0) {
    translate([x0, 0, 0]) hull() {
        translate([0, achse_y - r, H - 0.01]) cube([lasche_b, 2 * r, 0.01]);
        translate([0, achse_y, achse_z]) rotate([0, 90, 0]) cylinder(r = r, h = lasche_b);
    }
}

module basis() {
    difference() {
        union() {
            difference() {
                cube([L, T, H]);
                translate([wand, wand, -1]) cube([L - 2 * wand, T - 2 * wand, z_decke + 1]);
            }
            for (d = dome_pos)
                translate([d[0] - dom / 2, d[1] - dom / 2, 0]) cube([dom, dom, z_decke + 0.01]);
            scharnierlasche(0);
            scharnierlasche(L - lasche_b);
        }

        // Platinenfach mit Eckfreistichen
        translate([bx0 - spiel, by0 - spiel, z_fach])
            cube([platine_l + 2 * spiel, platine_b + 2 * spiel, platine_d + 1]);
        for (cx = [bx0 - spiel, bx0 + platine_l + spiel], cy = [by0 - spiel, by0 + platine_b + spiel])
            translate([cx, cy, z_fach]) cylinder(d = 1.0, h = platine_d + 1, $fn = 16);
        // Freistiche für die Reste der Panel-Stege (Längskanten)
        for (s = stege, cy = [by0 - spiel - steg_rest, by0 + platine_b + spiel])
            translate([bx0 + s[0] - s[1] / 2 - 0.3, cy, z_fach]) cube([s[1] + 0.6, steg_rest, platine_d + 1]);

        // Freiraum für Bauteile auf der Padseite
        for (q0 = bauteile_padseite) {
            q = tr(q0);
            translate([bx0 + q[0] - 0.3, by0 + q[1] - 0.3, z_fach - q[4] - 0.3])
                cube([q[2] + 0.6, q[3] + 0.6, q[4] + 1]);
        }

        // Pogo-Bohrungen
        for (p = alle_pads) {
            q = tp(p);
            translate([bx0 + q[0], by0 + q[1], -1]) cylinder(d = pogo_bohrung, h = H + 2, $fn = 24);
        }
        if (passstift_stahl)
            for (h = passloecher) {
                q = tp(h);
                translate([bx0 + q[0], by0 + q[1], -1]) cylinder(d = 1.4, h = H + 2, $fn = 24);
            }

        // Magnete
        for (x = magnet_x) magnettasche(x, H, -1);

        // Rastnuten für die Schnapphaken
        if (schnapper) {
            schnappnut();
            translate([L, 0, 0]) mirror([1, 0, 0]) schnappnut();
        }

        // LEDs: Durchgang oben, Senkung für den Kragen von innen
        for (i = [0 : len(led_texte) - 1]) {
            translate([led_x(i), led_y, -1]) cylinder(d = led_d + 0.2, h = H + 2);
            translate([led_x(i), led_y, z_decke - 1])
                cylinder(d = led_kragen_d + 0.3, h = deck_t - 1.2 + 1);
        }

        // Beschriftung der LEDs
        if (beschriftung)
            for (i = [0 : len(led_texte) - 1])
                translate([led_x(i), 1.8, H - 0.5]) linear_extrude(1)
                    text(led_texte[i], size = 2.5, halign = "center",
                         font = "Liberation Sans:style=Bold");

        // Griffmulde unter der Deckelvorderkante
        translate([L / 2, deckel_y0, H - 2]) cylinder(r = 4, h = 3);

        // Scharnierstift
        translate([-1, achse_y, achse_z]) rotate([0, 90, 0]) cylinder(d = scharnier_stift, h = L + 2);

        // Öffnung für die XH-Buchse hinten, nach unten offen (die Zunge am Boden schließt sie)
        translate([xh_x0, T - wand - 1, -1]) cube([xh_b, wand + 2, z_ao + xh[4] + xh_spiel + 1]);

        // Kernlöcher M2 in den Domen
        for (d = dome_pos)
            translate([d[0], d[1], -1]) cylinder(d = schraube_kern, h = z_decke - 1, $fn = 16);
    }

    // Passstifte (oben angefast)
    if (!passstift_stahl) for (h = passloecher) {
        q = tp(h);
        ds = h[2] - 2 * passstift_spiel;
        translate([bx0 + q[0], by0 + q[1], z_fach - 0.01]) {
            cylinder(d = ds, h = platine_d + passstift_ueber - 0.4 + 0.01, $fn = 24);
            translate([0, 0, platine_d + passstift_ueber - 0.4])
                cylinder(d1 = ds, d2 = ds - 0.4, h = 0.4, $fn = 24);
        }
    }
}

// ---------------------------------------------------------------------
// Aussparungen im Deckel über den Lötpads, zum Rand offen: Die Litzen
// laufen auf der Basis nach außen. Vordere Padreihe → nach vorn, hintere
// Reihe → am Passstift vorbei zur nächsten Schmalseite, mittig → nach vorn.
// ---------------------------------------------------------------------
module litzen_raum() {
    ym = platine_b / 2;
    translate([0, 0, H - 0.5]) for (p0 = loetpads) {
        p = tp(p0);
        l = p0[2] / 2 + litze_fuge; b = p0[3] / 2 + litze_spiel;
        mittig = abs(p[1] - ym) < 0.5;              // GlB: links in die Bauteilzone öffnen, rechts Abstand zum Passstift
        l0 = mittig ? l + 0.3 : l; l1 = mittig ? p0[2] / 2 + litze_spiel : l;
        x = bx0 + p[0]; y = by0 + p[1];
        if (p[1] - b > ym - 0.5) {                  // hintere Reihe → Schmalseite
            links = p[0] < platine_l / 2;
            translate([links ? -1 : x - l, y - b, 0]) cube([links ? x + l + 1 : L + 1 - x + l, 2 * b + 1.5, litze_h + 0.5]);
        } else                                      // vordere Reihe und mittige Pads → vorn
            translate([x - l0, deckel_y0 - 1, 0]) cube([l0 + l1, y + b - deckel_y0 + 1, litze_h + 0.5]);
    }
}

// ---------------------------------------------------------------------
// Deckel (in geschlossener Lage modelliert)
// ---------------------------------------------------------------------
module deckel() {
    knoechel_x0 = lasche_b + scharnier_spalt;
    difference() {
        union() {
            difference() {
                translate([0, deckel_y0, H]) cube([L, achse_y - deckel_y0, deckel_d]);
                // Aussparung für die Scharnierlaschen der Basis
                for (x0 = [-1, L - lasche_b - scharnier_spalt])
                    translate([x0, achse_y - r - scharnier_spalt, H - 1])
                        cube([lasche_b + scharnier_spalt + 1, 2 * r + scharnier_spalt + 2, deckel_d + 2]);
            }
            translate([knoechel_x0, achse_y, achse_z]) rotate([0, 90, 0])
                cylinder(r = r, h = L - 2 * knoechel_x0);
            if (schnapper) {
                schnapparm();
                translate([L, 0, 0]) mirror([1, 0, 0]) schnapparm();
            }
        }

        translate([-1, achse_y, achse_z]) rotate([0, 90, 0]) cylinder(d = scharnier_stift, h = L + 2);

        // Freiraum für Bauteile auf der Gegenseite (Rest drückt die Platine flach)
        for (q0 = bauteile_gegenseite) {
            q = tr(q0);
            translate([bx0 + q[0] - 0.3, by0 + q[1] - 0.3, H - 1])
                cube([q[2] + 0.6, q[3] + 0.6, q[4] + 0.3 + 1]);
        }

        // Freiraum für die Passstifte
        for (h = passloecher) {
            q = tp(h);
            translate([bx0 + q[0], by0 + q[1], H - 1])
                cylinder(d = h[2] + 0.6, h = passstift_ueber + 0.5 + 1, $fn = 24);
        }

        litzen_raum();

        // Magnete
        for (x = magnet_x) magnettasche(x, H, +1);

        if (beschriftung)
            translate([L / 2, by0 + platine_b / 2, H + deckel_d - 0.5]) linear_extrude(1)
                text("WAGENDECODER", size = 3.5, halign = "center", valign = "center",
                     font = "Liberation Sans:style=Bold");
    }
}

// ---------------------------------------------------------------------
// Bodenplatte
// ---------------------------------------------------------------------
module boden() {
    difference() {
        cube([L, T, boden_d]);
        for (d = dome_pos) {
            translate([d[0], d[1], -1]) cylinder(d = schraube_d, h = boden_d + 2, $fn = 16);
            translate([d[0], d[1], -0.01])
                cylinder(d1 = schraube_kopf, d2 = schraube_d, h = (schraube_kopf - schraube_d) / 2, $fn = 24);
        }
    }
    // Säulen mit Zapfen und Stützen für die Adapterplatine
    translate([ax0, ay0, boden_d - 0.01]) {
        for (p = concat(adapter_zapfen, stuetzen)) translate([p[0], p[1], 0]) cylinder(d = saeule_d, h = z_ad + 0.01);
        for (p = adapter_zapfen) translate([p[0], p[1], 0]) {
            cylinder(d = zapfen_d, h = z_ad + adapter_d + 0.6, $fn = 24);
            translate([0, 0, z_ad + adapter_d + 0.6]) cylinder(d1 = zapfen_d, d2 = zapfen_d - 0.8, h = 0.4, $fn = 24);
        }
    }
    // Zunge unter der XH-Buchse
    translate([xh_x0 + 0.2, T - wand + 0.2, boden_d - 0.01]) cube([xh_b - 0.4, wand - 0.2, z_ao - 0.3]);
}

// ---------------------------------------------------------------------
// Lötlehre: Block mit Sacklöchern. Pins mit der Spitze nach unten
// einstecken, Adapterplatine mit der Oberseite nach unten auflegen,
// Unterseite löten → alle Spitzen stehen gleich hoch.
// ---------------------------------------------------------------------
module loetlehre() {
    tiefe = z_fach + pogo_ueberstand - z_ao;        // Spitze bis Platinenoberseite
    q = [for (p = alle_pads) tp(p)];
    x0 = min([for (p = q) p[0]]) - 4; x1 = max([for (p = q) p[0]]) + 4;
    // Draufsicht von der Lötseite: x gespiegelt
    difference() {
        cube([x1 - x0, 8, tiefe + 1.5]);
        for (p = q) translate([x1 - p[0], 4, 1.5]) cylinder(d = pogo_bohrung - 0.1, h = tiefe + 1, $fn = 24);
    }
}

// ---------------------------------------------------------------------
// Lochprobe für die Pogo-Bohrung (1,2 … 1,9 mm)
// ---------------------------------------------------------------------
// Hinten 11 mm Führungslänge, vorn eine flache Stufe mit
// nur 3 mm Materialstärke und denselben Bohrungen: Passt der Pin vorn,
// hinten aber nicht, scheitert es an der Länge der Führung, nicht am Durchmesser.
function mass_text(x) = let(z = round(x * 10)) str(floor(z / 10), ",", z % 10);

module lochprobe() {
    masse  = [1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9];
    abstand = 6;     // Lochabstand
    stufe_t = 3;     // Materialstärke der flachen Reihe
    pogo_fuehrung = 11;  // Höhe der hohen Reihe
    stufe_y = 7;     // Tiefe der flachen Stufe
    hoch_y  = 12;    // Tiefe des hohen Teils
    b = len(masse) * abstand + 2;
    difference() {
        union() {
            cube([b, stufe_y + 0.01, stufe_t]);
            translate([0, stufe_y, 0]) cube([b, hoch_y, pogo_fuehrung]);
        }
        for (i = [0 : len(masse) - 1]) {
            x = 4 + i * abstand;
            // flache Reihe (3 mm)
            translate([x, stufe_y / 2, -1]) cylinder(d = masse[i], h = stufe_t + 2, $fn = 24);
            // volle Führungslänge
            translate([x, stufe_y + 4, -1]) cylinder(d = masse[i], h = pogo_fuehrung + 2, $fn = 24);
            translate([x, stufe_y + 9.5, pogo_fuehrung - 0.5]) linear_extrude(1)
                text(mass_text(masse[i]), size = 1.8, halign = "center", valign = "center",
                     font = "Liberation Sans:style=Bold");
        }
    }
}

// ---------------------------------------------------------------------
// Magnetprobe: Taschen für 2 gestapelte Magnete, Ø magnet_d + 0,2 … 0,6
// ---------------------------------------------------------------------
module magnetprobe() {
    zugaben = [0.2, 0.3, 0.4, 0.5, 0.6];
    abstand = 8;     // Lochabstand
    boden_t = 1.2;   // Boden unter der Tasche
    h = magnet_tiefe + boden_t;
    difference() {
        cube([(len(zugaben) - 1) * abstand + 10, 15, h]);
        for (i = [0 : len(zugaben) - 1]) {
            x = 5 + i * abstand;
            translate([x, 5, boden_t]) cylinder(d = magnet_d + zugaben[i], h = magnet_tiefe + 1);
            translate([x, 11.8, h - 0.5]) linear_extrude(1)
                text(mass_text(magnet_d + zugaben[i]), size = 2.2, halign = "center", valign = "center",
                     font = "Liberation Sans:style=Bold");
        }
    }
}

// ---------------------------------------------------------------------
// Darstellung der Platine und Pins (nur Vorschau)
// ---------------------------------------------------------------------
module platine_vorschau() {
    color("darkgreen") translate([bx0, by0, z_fach]) difference() {
        cube([platine_l, platine_b, platine_d]);
        for (h = passloecher) { q = tp(h); translate([q[0], q[1], -1]) cylinder(d = h[2], h = 3, $fn = 24); }
    }
    color("gold") for (p = alle_pads) { q = tp(p);
        translate([bx0 + q[0], by0 + q[1], z_fach - 0.05]) cylinder(d = pad_d, h = 0.05); }
    color("darkblue") translate([0, 0, 0]) adapter_koerper();
    color("silver") for (p = alle_pads) { q = tp(p);
        translate([bx0 + q[0], by0 + q[1], z_fach - pogo_laenge + pogo_ueberstand])
            cylinder(d = 1.0, h = pogo_laenge - pogo_ueberstand, $fn = 12); }
    color("black") bauteile_koerper();
}

// Bauteile der Oberseite laut Layout (bei pads_unten = true oben, Platinenoberseite = H)
module bauteile_koerper() {
    for (b = bauteile_ist) { q = tr(b);
        translate([bx0 + q[0], by0 + q[1], H]) cube([q[2], q[3], q[4]]); }
}

// Prüfkörper: jeder Schnitt mit Volumen ist eine Kollision (Prüfskript: tools/pruefe.py)
module kollision_deckel() { intersection() { deckel(); bauteile_koerper(); } }
module kollision_basis() {
    intersection() {
        basis();
        union() {
            translate([bx0, by0, z_fach]) difference() {          // Platine mit Passlöchern
                cube([platine_l, platine_b, platine_d]);
                for (h = passloecher) { q = tp(h); translate([q[0], q[1], -1]) cylinder(d = h[2], h = 3, $fn = 24); }
            }
            bauteile_koerper();
        }
    }
}

// Lötstellen (1,5 mm hoch) und Litzen Ø 1 mm, wie sie im Deckel liegen
module litzen_koerper() {
    for (p0 = loetpads) {
        p = tp(p0); x = bx0 + p[0]; y = by0 + p[1];
        translate([x - p0[2] / 2, y - p0[3] / 2, H + 0.01]) cube([p0[2], p0[3], 1.5]);
        hinten = p[1] - p0[3] / 2 > platine_b / 2 - 0.5;
        links = p[0] < platine_l / 2;
        if (hinten) translate([links ? -5 : x, y, H + 1]) rotate([0, 90, 0]) cylinder(d = 1, h = links ? x + 5 : L + 5 - x, $fn = 16);
        else translate([x, deckel_y0 - 5, H + 1]) rotate([-90, 0, 0]) cylinder(d = 1, h = y - deckel_y0 + 5, $fn = 16);
    }
}
// Bestückte Adapterplatine: Platine, Bauteile, Lötstellen, Pogo-Pins (Rohr 1,05 mm), LED-Beine
module adapter_koerper() {
    translate([ax0, ay0, 0]) {
        translate([0, 0, z_ad]) difference() {
            cube([adapter_l, adapter_b, adapter_d]);
            for (p = adapter_zapfen) translate([p[0], p[1], -1]) cylinder(d = 2.7, h = adapter_d + 2, $fn = 24);
        }
        for (b = adapter_teile) translate([b[0], b[1], z_ao]) cube([b[2], b[3], b[4]]);
        for (l = adapter_loet) translate([l[0], l[1], z_ad - 1.5]) cylinder(d = l[2], h = 1.51, $fn = 16);
        for (p = adapter_pogo) translate([p[0], p[1], z_ad - pogo_loet]) cylinder(d = 1.05, h = pogo_laenge, $fn = 24);
        for (p = adapter_led) translate([p[0], p[1], z_ao]) {
            for (sx = [-1.27, 1.27]) translate([sx - 0.3, -0.3, 0]) cube([0.6, 0.6, H - 1.2 - z_ao - 3]);
            translate([0, 0, H - 1.2 - z_ao - 1.0]) cylinder(d = led_kragen_d, h = 0.98, $fn = 24);
        }
    }
}
module kollision_litzen()  { intersection() { deckel(); litzen_koerper(); } }
module kollision_adapter() { intersection() { union() { basis(); translate([0, 0, -boden_d]) boden(); } adapter_koerper(); } }
module kollision_boden()   { intersection() { basis(); translate([0, 0, -boden_d]) boden(); } }

module zusammenbau() {
    color("lightgray") basis();
    color("steelblue")
        translate([0, achse_y, achse_z]) rotate([-deckel_winkel, 0, 0])
            translate([0, -achse_y, -achse_z]) deckel();
    color("dimgray") translate([0, 0, -boden_d]) boden();
    platine_vorschau();
    for (i = [0 : len(led_texte) - 1])
        color("red", 0.8) translate([led_x(i), led_y, H - 1.2]) {
            cylinder(d = led_d, h = 3.5);
            translate([0, 0, 3.5]) sphere(d = led_d);
        }
}

// Druckteile: Basis aufrecht, Deckel mit der Oberseite nach unten, Boden flach
module druckplatte() {
    basis();
    translate([0, -5, 0]) rotate([180, 0, 0]) translate([0, 0, -(H + deckel_d)]) deckel();
    translate([L + 8, 0, 0]) boden();
}

if      (teil == "zusammenbau") zusammenbau();
else if (teil == "druckplatte") druckplatte();
else if (teil == "basis")       basis();
else if (teil == "deckel")      rotate([180, 0, 0]) translate([0, 0, -(H + deckel_d)]) deckel();
else if (teil == "boden")       boden();
else if (teil == "loetlehre")   loetlehre();
else if (teil == "lochprobe")   lochprobe();
else if (teil == "magnetprobe") magnetprobe();
else if (teil == "kollision_deckel") kollision_deckel();
else if (teil == "kollision_basis")  kollision_basis();
else if (teil == "kollision_litzen")  kollision_litzen();
else if (teil == "kollision_adapter") kollision_adapter();
else if (teil == "kollision_boden")   kollision_boden();
