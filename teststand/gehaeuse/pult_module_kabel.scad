// =====================================================================
// Kabelprüfung Pult Rev M ↔ angedockte Flash-Halterung (nur Prüfung, kein Druckteil)
// =====================================================================
// Gesteckte Stecker an J6 (XHP-10), J5 (PHR-3) und J1 der Halterung (XHP-10) samt Biegebereich der
// Litzen, dazu die echte Halterung statt des Quaders halter_dummy(). Aufruf über tools/pruefe.py --modul.
//
// Steckermaße: JST-Datenblätter eXH.pdf und ePH.pdf, "Assembly layout, side entry type":
//   XH: Buchse 11,5 mm tief, gesteckt 14,3 mm → Gehäuse steht 2,8 mm über die Buchsenkante; 27,3 × 5,7 mm
//   PH: Buchse  7,6 mm tief, gesteckt  9,6 mm → Gehäuse steht 2,0 mm über die Buchsenkante;  7,8 × 4,8 mm
//
// Lage der Halterung: "aussen" = Ist-Zustand, J1 zeigt vom Pult weg (LEDs zur Pultwand);
// "wand" = um 180° gedreht, J1 zeigt zur Pultwand (Variante b).
// =====================================================================

include <pult_module.scad>
use <flash_halterung_teile.scad>

/* [Varianten] */
j1_lage      = "aussen";  // [aussen, wand]
kanal        = 0;         // Mulde um so viel nach rechts versetzt (Variante a/b)
versatz_y    = 0;         // Mulde nach hinten versetzt (Variante b)
winkel       = 0;         // Klappdeckel der Halterung (0 = zu)

/* [Kabel] */
biege_l      = 8;         // Biegebereich der Litzen hinter dem Steckergehäuse
kabel_d      = 6;         // Rundkabel
kabel_r      = 10;        // Mindestbiegeradius innen

/* [Stecker: Überstand ab Buchsenkante, Breite, Höhe, Litzenreihe] */
xhp = [2.8, 27.3, 5.7, 22.5 + 1.9];
phr = [2.0, 7.8, 4.8, 4.0 + 1.5];

/* [Flash-Halterung: Maße aus flash_halterung_wagendecoder.scad, pruefe.py vergleicht sie mit dem Körper] */
fh_l = 72.0;  fh_t = 39.4;  fh_h = 26.8;     // L, T, Boden + Basis + Deckel
fh_boden = 2.0;                              // Bodenplatte liegt unter z = 0
fh_achse = [36.4, 21.8];                     // Scharnierachse (y, z)
j1_mitte = 36.0;                             // Mitte der XH-Buchse (x), Buchsenkante bündig mit y = T
j1_z     = 5.6;                              // Unterkante der Buchse

// Buchsenkante = Courtyard abzüglich 0,5 mm
j6_kante = kasten_flash[2] - 0.5;  j6_v = (kasten_flash[1] + kasten_flash[3]) / 2;
j5_kante = kasten_updi[2] - 0.5;   j5_v = (kasten_updi[1] + kasten_updi[3]) / 2;

// ------------------------------------------------------------------ Stecker (Pult, Platinenkoordinaten)
module stecker_uv(kante, v, m) kasten_uv(kante, v - m[1] / 2, kante + m[0], v + m[1] / 2, 0.3, 0.3 + m[2]);
module litzen_uv(kante, v, m) kasten_uv(kante + m[0] + 0.001, v - m[3] / 2, kante + m[0] + biege_l, v + m[3] / 2, 0.3, 0.3 + m[2]);
module j6_stecker() pk() stecker_uv(j6_kante, j6_v, xhp);
module j6_litzen()  pk() litzen_uv(j6_kante, j6_v, xhp);
module j5_stecker() pk() stecker_uv(j5_kante, j5_v, phr);
module j5_litzen()  pk() litzen_uv(j5_kante, j5_v, phr);

// ------------------------------------------------------------------ Halterung
mulde_x = dock_x0 + dock_rand;                       // Innenkante der Mulde zum Pult
mulde_y = wanne_y_min + 4 + dock_rand + versatz_y;
hx = mulde_x + kanal + spiel + halter_b / 2;         // Mitte der Halterung (x)
hy = mulde_y + spiel + halter_l / 2;                 // Mitte (y)
module dock_lage() translate([hx, hy, boden + fh_boden]) rotate([0, 0, j1_lage == "wand" ? 90 : -90])
    translate([-fh_l / 2, -fh_t / 2, 0]) children();
module fh_unten() { fh_basis(); translate([0, 0, -fh_boden]) fh_bodenplatte(); }
module fh_deckel() translate([0, fh_achse[0], fh_achse[1]]) rotate([-winkel, 0, 0])
    translate([0, -fh_achse[0], -fh_achse[1]]) fh_klappe();
module halterung() dock_lage() { fh_unten(); fh_deckel(); }
module j1_stecker() dock_lage() translate([j1_mitte - xhp[1] / 2, fh_t, j1_z + 0.3]) cube([xhp[1], xhp[0], xhp[2]]);
module j1_litzen()  dock_lage() translate([j1_mitte - xhp[3] / 2, fh_t + xhp[0] + 0.001, j1_z + 0.3]) cube([xhp[3], biege_l - 0.001, xhp[2]]);

// Mulde allein, um kanal/versatz_y verschoben (Ist-Zustand: 0)
module mulde() translate([kanal, versatz_y, 0]) dock();
// Pult als Vollkörper bis zur Außenfläche der rechten Wand, einschließlich Deckel
module pult_block() intersection() {
    pk() translate([u_min, yv, -200]) cube([u_max - u_min, yh - yv, 200 + h_innen + deckel_d]);
    ueber_boden();
}

// Pult ohne Mulde, Dome und Schrift, für die Ansicht der Varianten
module pult_schale() difference() {
    union() {
        intersection() { pk() difference() { aussen_lokal(); innen_lokal(); } ueber_boden(); }
        intersection() { pk() aussen_lokal(); translate([-500, -500, 0]) cube([1000, 1000, boden]); }
    }
    pk() oeffnungen_lokal();
}
// Rechte Wand mit Öffnungen und Mulde, ohne Dome und Schrift (rechnet schneller als wanne())
module wand_mulde() {
    difference() {
        intersection() { pk() difference() { aussen_lokal(); innen_lokal(); } ueber_boden(); }
        pk() oeffnungen_lokal();
    }
    mulde();
}

// ------------------------------------------------------------------ Kabelweg (Rundkabel, Mittellinie)
r_m = kabel_r + kabel_d / 2;
module rohr(p) for (i = [0 : len(p) - 2]) hull() for (q = [p[i], p[i + 1]]) translate(q) sphere(d = kabel_d, $fn = 16);
function laenge(p, i = 0) = i >= len(p) - 1 ? 0 : norm(p[i + 1] - p[i]) + laenge(p, i + 1);
function bogen(m, r, a0, a1, z0, z1, n = 10) = [for (i = [0 : n]) let(a = a0 + (a1 - a0) * i / n)
    [m[0] + r * cos(a), m[1] + r * sin(a), z0 + (z1 - z0) * i / n]];
j6_p = concat([j6_kante + xhp[0]], welt(pcb_t - j6_v, 0.3 + xhp[2] / 2));      // Steckerende J6 (Welt)
j1_x = j1_lage == "wand" ? hx - fh_t / 2 - xhp[0] : hx + fh_t / 2 + xhp[0];    // Steckerende J1
j1_p = [j1_x, hy, boden + fh_boden + j1_z + 0.3 + xhp[2] / 2];
hinten = hy + fh_l / 2;                                                        // hintere Stirnseite der Halterung
// aussen: J6 → im Kanal nach hinten → hinter der Halterung nach rechts → außen nach vorn zu J1
weg_aussen = let(x0 = j6_p[0], xk = x0 + r_m, yq = max(hinten + 2 + kabel_d / 2, j6_p[1] + 2 * r_m), xr = j1_p[0] + r_m)
    concat(bogen([x0, j6_p[1] + r_m], r_m, -90, 0, j6_p[2], j6_p[2]),
           bogen([xk + r_m, yq - r_m], r_m, 180, 90, j6_p[2], j6_p[2]),
           bogen([xr - r_m, yq - r_m], r_m, 90, 0, j6_p[2], j1_p[2]),
           bogen([j1_p[0], j1_p[1] + r_m], r_m, 0, -90, j1_p[2], j1_p[2]));
// wand: S-Bogen aus zwei gleichen Kreisbögen quer durch den Kanal, größtmöglicher Radius
// (dx = Abstand der Steckerenden, dl = seitlicher und senkrechter Versatz)
weg_wand = let(dx = j1_p[0] - j6_p[0], q = [0, j1_p[1] - j6_p[1], j1_p[2] - j6_p[2]], dl = norm(q), l = q / dl,
               r = (dx * dx + dl * dl) / (4 * dl), t = 2 * atan2(dl, dx), n = 12)
    concat([for (i = [0 : n]) let(a = t * i / n) j6_p + [r * sin(a), 0, 0] + l * r * (1 - cos(a))],
           [for (i = [n - 1 : -1 : 0]) let(a = t * i / n) j1_p - [r * sin(a), 0, 0] - l * r * (1 - cos(a))]);
function radius(a, b, c) = let(u = norm(b - a), v = norm(c - b), w = norm(c - a), k = norm(cross(b - a, c - a))) k < 1e-6 ? 1e6 : u * v * w / (2 * k);
weg = j1_lage == "wand" ? weg_wand : weg_aussen;

// ------------------------------------------------------------------ Maße
spalt = hx - fh_t / 2 - u_max;                       // Pultwand außen → Halterung
bedarf_litzen = j6_kante + xhp[0] + biege_l - u_max; // Biegebereich 8 mm vor der Pultwand
bedarf_kabel = j6_kante + xhp[0] + kabel_r + kabel_d - u_max;
if (teil == "kabel_masse") {
    echo(str("MASS Spalt Pultwand → Halterung: ", spalt));
    echo(str("MASS Steckerende J6 gegen Wandaußenfläche (- = versenkt): ", j6_kante + xhp[0] - u_max));
    echo(str("MASS Steckerende J5 gegen Wandaußenfläche (- = versenkt): ", j5_kante + phr[0] - u_max));
    echo(str("MASS Luft J6-Stecker in der Wandöffnung je Seite (Breite): ", (kasten_flash[3] - kasten_flash[1] - 1 - xhp[1]) / 2));
    echo(str("MASS Luft J5-Stecker in der Wandöffnung je Seite (Breite): ", (kasten_updi[3] - kasten_updi[1] - 1 - phr[1]) / 2));
    echo(str("MASS Luft J1-Stecker über dem Muldenrand (Höhe): ", fh_boden + j1_z + 0.3 - dock_tiefe));
    echo(str("MASS Platzbedarf vor der Pultwand, Litzen 8 mm: ", bedarf_litzen));
    echo(str("MASS Platzbedarf vor der Pultwand, Rundkabel R innen 10: ", bedarf_kabel));
    echo(str("MASS Überstand J1-Stecker + Rundkabelbogen über die Halterung: ", xhp[0] + kabel_r + kabel_d));
    echo(str("MASS Spiel Halterung in der Mulde je Seite, quer: ", (halter_b + 2 * spiel - fh_t) / 2));
    echo(str("MASS Spiel Halterung in der Mulde je Seite, längs: ", (halter_l + 2 * spiel - fh_l) / 2));
    echo(str("MASS Kabelauslass: Breite 10, Randhöhe ", dock_tiefe, ", Abstand zur Halterung ", spiel + dock_rand));
    echo(str("MASS Kabellänge zwischen den Steckern: ", laenge(weg)));
    echo(str("MASS kleinster Biegeradius innen: ", -kabel_d / 2 + min([for (i = [1 : len(weg) - 2]) radius(weg[i - 1], weg[i], weg[i + 1])])));
    echo(str("MASS J6 Mitte (y, z): ", j6_p[1], ", ", j6_p[2], "   J1 Mitte: ", j1_p[1], ", ", j1_p[2]));
    echo(str("MASS Wanne gesamt: ", dock_x1 + kanal - u_min, " × ", max(wanne_y_max, wanne_y_min + 4 + versatz_y + halter_l + 2 * (dock_rand + spiel)) - wanne_y_min));
    echo(str("MASS Litzenluft (Biegebereich 8 mm bis Gegenseite): ", j1_lage == "wand"
        ? spalt - bedarf_litzen - xhp[0] - biege_l : spalt - bedarf_litzen));
    echo(str("HALTER_SOLL ", fh_t, " ", fh_l, " ", fh_h));
    echo(str("KABEL_D ", kabel_d));
    echo(str("WEG ", weg));
    cube(1);
}

// ------------------------------------------------------------------ Ausgabe
module farbig() {
    color("lightgray") { if (kanal == 0 && versatz_y == 0) wanne(); else { pult_schale(); mulde(); } }
    color("steelblue", 0.35) deckel();
    color("white", 0.6) halterung();
    color("orange") { j6_stecker(); j1_stecker(); }
    color("gold") j5_stecker();
    color("red", 0.6) { j6_litzen(); j5_litzen(); j1_litzen(); }
}
if (teil == "kabel_ansicht") farbig();
else if (teil == "kabel_ansicht_weg") { farbig(); color("purple") rohr(weg); }
else if (teil == "kabel_halterung") dock_lage() { fh_unten(); fh_deckel(); }
else if (teil == "kabel_mulde") mulde();
else if (teil == "kabel_pult") pult_block();
else if (teil == "kabel_j6_stecker_wand") intersection() { j6_stecker(); wand_mulde(); }
else if (teil == "kabel_j5_stecker_wand") intersection() { j5_stecker(); wand_mulde(); }
else if (teil == "kabel_j6_litzen_wand") intersection() { j6_litzen(); wand_mulde(); }
else if (teil == "kabel_j5_litzen_wand") intersection() { j5_litzen(); wand_mulde(); }
else if (teil == "kabel_j6_halter") intersection() { union() { j6_stecker(); j6_litzen(); } halterung(); }
else if (teil == "kabel_j5_halter") intersection() { union() { j5_stecker(); j5_litzen(); } halterung(); }
else if (teil == "kabel_j1_wanne") intersection() { union() { j1_stecker(); j1_litzen(); } union() { mulde(); pult_block(); } }
else if (teil == "kabel_j1_halter") intersection() { union() { j1_stecker(); j1_litzen(); } halterung(); }
else if (teil == "kabel_klappe") intersection() {
    dock_lage() fh_deckel();
    union() { pult_block(); mulde(); j6_stecker(); j6_litzen(); j1_stecker(); j1_litzen(); }
}
