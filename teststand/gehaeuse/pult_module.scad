// =====================================================================
// Pult-Gehäuse für den Lok-Teststand – Trägerplatine Rev M (Modulvariante)
// =====================================================================
// Abgeleitet von pult.scad (Rev A). Gleiche Platinengröße, Befestigungslöcher, Neigung und
// T-Display-Lage; Display-Fenster, Druckstifte BOOT/KEY, Knopf und Verschraubung wie dort.
// Alle Platinenmaße kommen aus traeger_module_mass.scad, die tools/pcb_mass_module.py aus
// hardware/traeger_module/traeger_module.kicad_pcb erzeugt.
//
// Unterschiede zu Rev A:
//   - Frontstreifen vor der Platine 30 mm statt 11 mm tief (rand_v): darin der Drehgeber KY-040
//     (Modul am Deckel, Dupont-Kabel zu J4) und die Bananenbuchsen A/B (Litzen zu den Lötösen
//     TP1/TP2). Die Lichttest-Taster F0/F1 entfallen.
//   - Gleistaster GRÜN (EIN) und ROT (AUS) vorn im Frontstreifen auf Sockeln, Litzen zu TP10/TP11/TP6/TP7.
//   - Hohe Teile (Q1 stehend, C3, LM2596, Dupont-Stecker auf J4; J3 = I2C-Reserve ohne Stecker) ragen über die Deckelunterseite:
//     Taschen im Deckel, wo die Deckelstärke reicht, sonst Hauben auf dem Deckel (automatisch aus
//     den Bauteilhöhen, siehe haube()/tasche()).
//   - LEDs THT 3 mm: Power (D2) und Gleis (D4, Duo-LED) mit Lichtschacht, der über die LED-Kuppe greift.
//   - Eine Gleisklemme (J2) hinten, Lüftung über dem Pololu DRV8876, keine Qwiic-Öffnung.
//   - Kleine Löcher: Nennmaß + fdm_plus (0,3 mm), weil FDM-Bohrungen kleiner werden.
//
// Koordinaten der Platine: u = x nach rechts, v = y nach vorn (ab Hinterkante),
// w = Höhe über Platinenoberseite.
// =====================================================================

include <traeger_module_mass.scad>

teil = "zusammenbau"; // [zusammenbau, schnitt, wanne, deckel, stifte, knopf, druckplatte, kollision_deckel, kollision_wanne, kollision_einbau, kollision_einbau_unter, kollision_einbau_deckel, kollision_stifte, kollision_deckel_wanne, kollision_halter]

/* [FDM] */
fdm_plus = 0.3;  // kleine Löcher: Nennmaß + fdm_plus (gedruckte Bohrungen fallen kleiner aus)

/* [Neigung und Höhen] */
neigung         = 17.5;  // [15:0.5:20] Neigung der Front/Platine in Grad
buchsenleiste_h = 8.5;   // Buchsenleiste HX PM2.54-1x12P ZC (nachmessen!)
td_rueckseite   = 3.5;   // höchstes Bauteil auf der T-Display-Rückseite (JST-Stecker evtl. höher)
td_pcb_d        = 1.2;
td_glas_ueber   = 6.38;  // T-Display: Platinenoberseite bis Glasoberfläche
luft_glas       = 0.6;   // Glas bis Deckelunterseite
unter_platine   = 5.0;   // Luft unter der Platine an der Vorderkante (THT-Beinchen)

/* [Wände] */
wand     = 2.2;
boden    = 2.5;
deckel_d = 2.5;
rand_l   = 1.5;   // Platine → Innenwand links (USB-Buchse endet 0,5 mm vor der Außenfläche)
rand_r   = 1.0;   // rechts (J6 Mini-SPOX, J5 JST-PH)
rand_h   = 0.5;   // hinten (DC-Buchse, Klemmen)
rand_v   = 30.0;  // vorn: Drehgeber KY-040, Bananenbuchsen, Deckeldome
spiel    = 0.2;
crtyd_rand = 0.25; // Courtyard-Rand der Footprints (Kollisionsmodell)

/* [T-Display] */
td_l       = 61.05;  // nachgemessen V1.2
td_b       = 25.51;
td_tol     = 0.3;    // Lagetoleranz Board (±)
usb_b      = 14.0;   // USB-Öffnung (quer)
usb_h      = 8.0;    // USB-Öffnung (hoch)
usb_mitte  = 0.4;    // Mitte USB-Buchse über T-Display-Platinenoberseite (Mid-Mount)
taste_x    = 4.0;    // BOOT/KEY: Abstand von der USB-Kante (nachgemessen 2026-12-10, Tastenmitte)
taste_quer = td_b / 2 - 2.5;  // BOOT/KEY: Abstand von der Mitte quer (2,5 mm Tastenmitte bis Längskante, nachgemessen)
taste_h    = 1.6;    // Tastenhöhe über T-Display-Platine
glas_x     = 6.66;   // Displayglas: Beginn ab USB-Kante
stift_d    = 2.3;    // Druckstift BOOT/KEY
stift_loch = stift_d + 0.3 + fdm_plus;   // Führungsbohrung: 0,3 mm Luft + FDM
rohr_d     = 4.6;    // Führungsrohr außen (reicht neben das Glas hinab, daher schlank)
fenster_rand = 0.5;  // Fenster um die aktive Fläche

/* [Bedienung] */
enc_pos     = [86.0, 84.0]; // Achse Drehgeber im Frontstreifen (v > pcb_t), Modul vor den Deckeldomen
enc_bohrung = 7.0 + 0.3 + fdm_plus;  // M7-Gewindehals + Luft + FDM, mit Mutter am Deckel verschraubt

/* [Drehgeber-Modul KY-040 – Maße am Modul nachmessen] */
ky_l      = 26.0;   // Platine in Richtung Stiftleiste
ky_b      = 19.0;   // Platine quer
ky_d      = 1.6;
ky_enc_ab = 11.5;   // Achse ab der Platinenkante gegenüber der Stiftleiste
ky_enc_h  = 6.5;    // Platinenoberseite bis Oberkante Drehgeber (liegt am Deckel an)
ky_loch   = [-6.0, 21.5];  // Befestigungsloch: [quer ab Mitte, längs ab Kante gegenüber Stiftleiste]
ky_loch_d = 3.4;    // Loch in der Modulplatine (nur Kollisionsmodell)
ky_zapfen_d = 2.6;  // gedruckter Zapfen am Deckel, unabhängig von ky_loch_d
ky_dreh   = 90;     // 0 = Stiftleiste nach hinten, 90 = nach links: Dupont-Kabel im Frontstreifen
                    // Richtung J4 (Kabel über die Platinenvorderkante zur Haube über J4)
ky_stecker = 22;    // gewinkelte Stiftleiste + Dupont-Buchse + Litzenbogen ab Platinenkante

/* [Bananenbuchsen 4 mm im Deckel (Frontstreifen), Litzen zu den Lötösen TP1/TP2] */
bananen       = [["A", [24.0, 79.0]], ["B", [43.05, 79.0]]];   // 19,05 mm Abstand (Doppelstecker)
banane_loch   = 6.0 + fdm_plus;   // Einbauloch laut Datenblatt der Buchse (nachmessen) + FDM
banane_koerper_d = 10.0;          // Mutter und Lötfahne unter dem Deckel (Hüllzylinder)
banane_tiefe  = 18.0;             // Einbautiefe unter der Deckelunterseite inkl. Litze

/* [Gleistaster PBS-110 (M7), auf Sockeln im Deckel; Litzen zu TP10 (IO3), TP11 (IO10), TP6/TP7 (GND)] */
gleistaster  = [["EIN", [20.5, 93.0]], ["AUS", [39.0, 93.0]]];   // GRÜN links, ROT rechts
taster_loch  = 7.4;    // Einbauloch 7,0 mm + Spiel + FDM-Untermaß (wie pult.scad)
taster_mutter_d = 11.6;   // Mutter SW 10 über Eck (Hüllzylinder für Mutter und Körper)
taster_koerper_t = 14.0;  // Tiefe von Mutter und Körper unter der Sockelfläche
taster_tiefe = 20.0;      // Tiefe einschließlich Lötfahnen
taster_fahnen_d = 8.0;    // Lötfahnen (Hüllzylinder)
taster_litze = 5.0;       // Litzenbogen von den Lötfahnen nach hinten, Litzen seitlich angelötet
// Unter dem Deckel sind dort nur ca. 16 mm bis zum Wannenboden, deshalb Sockel
sockel_h     = 6.5;    // Sockelfläche über der Deckelfläche
sockel_innen = 14.4;   // Platz für Mutter und Steckschlüssel SW 10
sockel_wand  = 1.6;

/* [LEDs THT 3 mm, Lichtschacht über der Kuppe] */
led_loch     = 3.0 + 0.3 + fdm_plus;   // Schacht innen: LED 3 mm + Luft + FDM
led_schacht_d = led_loch + 2.0;
led_kuppe_w  = 5.8;    // Oberkante LED über Platine (Kragen auf der Platine, 5,3 mm Körper)
led_greift   = 2.5;    // Schacht reicht so weit über die Kuppe

/* [Taschen und Hauben über hohen Bauteilen] */
luft_oben   = 0.6;     // Luft Bauteiloberkante → Deckel
deckel_rest = 0.8;     // Mindeststärke des Deckels über einer Tasche
haube_rand  = 0.3;     // Luft seitlich um den Courtyard
haube_wand  = 2.0;

dc_achse    = 6.5;        // DC-Buchse: Achse über Platine

/* [Befestigung] */
einsatz_d  = 4.0;   // Bohrung für M3-Einschmelzmutter (z. B. M3 × 5,7); kein FDM-Zuschlag, die Mutter wird eingeschmolzen
einsatz_t  = 6.0;
dom_d      = 7.5;
deckeldom_d = 8.5;
schraube_d = 3.2 + fdm_plus;   // M3 Durchgang
senk_d     = 6.0 + fdm_plus;   // M3-Senkkopf

/* [Flash-Halterung] */
halter_l = 72.0;   // Basis der Flash-Halterung (flash-halterung/README.md)
halter_b = 39.0;
halter_h = 25.0;   // Basis + Deckel
dock_rand = 2.5;
dock_tiefe = 3.0;

$fn = 40;

// ------------------------------------------------------------------ abgeleitet
h_innen = buchsenleiste_h + td_pcb_d + td_glas_ueber + luft_glas;   // Deckelunterseite (w)
z0 = boden + unter_platine + pcb_d * cos(neigung);                   // Platinenoberseite vorn (Welt-Z)
u_min = -rand_l - wand;
u_max = pcb_b + rand_r + wand;
yv = -(rand_v + wand);           // y' der Außenfläche vorn (y' = pcb_t - v)
yh = pcb_t + rand_h + wand;      // y' der Außenfläche hinten
td_w = buchsenleiste_h;          // Unterseite T-Display-Platine
taste_w = td_w + td_pcb_d + taste_h;

function V(v) = pcb_t - v;
function welt(yq, w) = [yq * cos(neigung) - w * sin(neigung), z0 + yq * sin(neigung) + w * cos(neigung)];
function w_boden(yq) = -(z0 + yq * sin(neigung)) / cos(neigung);   // w, bei dem Welt-Z = 0
wanne_y_min = min(welt(yv, w_boden(yv))[0], welt(yv, h_innen)[0]);
wanne_y_max = welt(yh, w_boden(yh))[0];
wanne_z_max = welt(yh, h_innen)[1];
dock_x0 = u_max + 1;
dock_x1 = dock_x0 + halter_b + 2 * (dock_rand + spiel);
deckel_l = yh - yv;
deckel_breit = u_max - u_min;

// ------------------------------------------------------------------ Druckbett-Prüfung
bett = 220;
echo(str("Wanne: ", dock_x1 - u_min, " × ", wanne_y_max - wanne_y_min, " × ", wanne_z_max, " mm"));
echo(str("Deckel: ", deckel_breit, " × ", deckel_l, " mm, Deckelunterseite ", h_innen, " mm über Platine"));
assert(dock_x1 - u_min <= bett && wanne_y_max - wanne_y_min <= bett, "Wanne passt nicht aufs Druckbett");
assert(deckel_breit <= bett && deckel_l <= bett, "Deckel passt nicht aufs Druckbett");
assert(wanne_z_max <= 250, "Wanne zu hoch");
// Führungsrohre BOOT/KEY: über der T-Display-Platine und trotz Lagetoleranz neben dem Glas
assert(taste_quer + rohr_d / 2 <= td_b / 2, "Führungsrohr ragt über die Längskante des T-Display");
assert(taste_x + rohr_d / 2 + td_tol <= glas_x, "Führungsrohr kann das Displayglas treffen");

// Gleistaster: Luft zwischen Lötfahnen (vorderste Kante) und Wannenboden, senkrecht zur Platine
taster_luft_boden = min([for (t = gleistaster) let(yq = pcb_t - t[1][1] - taster_fahnen_d / 2)
    h_innen + sockel_h - taster_tiefe - (boden - z0 - yq * sin(neigung)) / cos(neigung)]);
echo(str("Gleistaster: Luft Lötfahnen → Boden ", taster_luft_boden, " mm"));
assert(taster_luft_boden >= 2, "Gleistaster: weniger als 2 mm bis zum Wannenboden");

// ------------------------------------------------------------------ Platinen-Koordinatensystem
module pk() { translate([0, 0, z0]) rotate([neigung, 0, 0]) children(); }
module bei(u, v, w = 0) translate([u, V(v), w]) children();
module ueber_boden() translate([-500, -500, 0]) cube([1000, 1000, 500]);
module kasten_uv(u0, v0, u1, v1, w0, w1) translate([u0, V(v1), w0]) cube([u1 - u0, v1 - v0, w1 - w0]);

// ------------------------------------------------------------------ Wanne
module aussen_lokal() translate([u_min, yv, -200]) cube([u_max - u_min, yh - yv, 200 + h_innen]);
module innen_lokal() translate([-rand_l, -rand_v, -200]) cube([pcb_b + rand_l + rand_r, pcb_t + rand_v + rand_h, 200 + h_innen + 1]);

deckeldome = [[8, pcb_t + rand_v - deckeldom_d / 2 + 0.5], [pcb_b - 6, pcb_t + rand_v - deckeldom_d / 2 + 0.5]];
stuetze = [4, 67.5];

module dome_lokal() {
    for (h = pcb_loecher) bei(h[1], h[2], -200) cylinder(d = dom_d, h = 200 - pcb_d - 0.05);
    bei(stuetze[0], stuetze[1], -200) cylinder(d = 6, h = 200 - pcb_d - 0.05);
    for (d = deckeldome) bei(d[0], d[1], -200) cylinder(d = deckeldom_d, h = 200 + h_innen);
}

module einsaetze_lokal() {
    for (h = pcb_loecher) bei(h[1], h[2], -pcb_d - einsatz_t) {
        cylinder(d = einsatz_d, h = einsatz_t + 0.1);
        translate([0, 0, -8]) cylinder(d = 2.6, h = 8.1);   // Platz für lange Deckelschrauben
    }
    for (d = deckeldome) bei(d[0], d[1], h_innen - einsatz_t) {
        cylinder(d = einsatz_d, h = einsatz_t + 0.1);
        translate([0, 0, -5]) cylinder(d = 2.6, h = 5.1);
    }
}

// Wandöffnung für J6 (Molex Mini-SPOX 22-05-7105 mit Gehäuse 50-37-5103): v0, v1, w0, w1.
// Flansch 27,4 mm breit → 28,5 mm. Die Stecker-Unterkante liegt nur 0,2 mm über der Platine → Öffnung ab w = -0,5.
flash_oeffnung = [kasten_flash[1], kasten_flash[3], -0.5, 8.5];

module oeffnungen_lokal() {
    // DC-Buchse (rund, senkrecht zur Rückwand)
    translate([pos_dc[0], V(0) - 1, dc_achse]) rotate([-90, 0, 0]) cylinder(d = 9.5, h = 20);
    // Schraubklemmen: Kabeleinführung
    for (k = kasten_klemmen) kasten_uv(k[0] + 0.4, -10, k[2] - 0.4, 3, 0.8, 10.5);
    // USB-C T-Display
    translate([u_min - 1, V(td_mitte_y) - usb_b / 2, td_w + td_pcb_d + usb_mitte - usb_h / 2])
        cube([td_usb_x - u_min + 1, usb_b, usb_h]);
    // Mini-SPOX Flash-Halterung und JST-PH UPDI (rechts)
    kasten_uv(pcb_b - 3, flash_oeffnung[0], u_max + 1, flash_oeffnung[1], flash_oeffnung[2], flash_oeffnung[3]);
    kasten_uv(pcb_b - 3, kasten_updi[1] + 0.5, u_max + 1, kasten_updi[3] - 0.5, 0.3, 7.5);
}

module beschriftung_wand() {
    // Rückwand außen (y' = yh), eingeprägt 0,6 mm
    schrift = [["12–15 V", pos_dc[0]], ["GLEIS", (klemmen[0][1][0] + klemmen[0][2][0]) / 2]];
    for (s = schrift) translate([s[1], yh - 0.59, 12.5]) rotate([90, 0, 180])
        linear_extrude(0.6) text(s[0], size = 2.6, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    translate([u_min + 0.59, V(td_mitte_y), td_w + td_pcb_d + usb_mitte + usb_h / 2 + 3]) rotate([90, 0, -90])
        linear_extrude(0.6) text("USB", size = 2.6, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    translate([u_max - 0.59, V((kasten_flash[1] + kasten_flash[3]) / 2), 11]) rotate([90, 0, 90])
        linear_extrude(0.6) text("FLASH", size = 2.6, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    translate([u_max - 0.59, V((kasten_updi[1] + kasten_updi[3]) / 2), 10]) rotate([90, 0, 90])
        linear_extrude(0.6) text("UPDI", size = 2.2, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
}

module dock() {
    // Andockplatz Flash-Halterung: Mulde am Boden rechts, Kabel nach hinten zur J6-Öffnung
    y0 = wanne_y_min + 4;
    tl = halter_l + 2 * (dock_rand + spiel);
    difference() {
        translate([u_max - 0.5, y0, 0]) cube([dock_x1 - u_max + 0.5, tl, boden + dock_tiefe]);
        translate([dock_x0 + dock_rand, y0 + dock_rand, boden]) cube([halter_b + 2 * spiel, halter_l + 2 * spiel, 10]);
        // Kabelauslass hinten
        translate([dock_x0 + dock_rand + halter_b / 2 - 5, y0 + tl - dock_rand - 1, boden]) cube([10, dock_rand + 2, 10]);
        // Griffmulde vorn
        translate([dock_x0 + dock_rand + halter_b / 2, y0 - 1, boden + dock_tiefe]) rotate([-90, 0, 0]) cylinder(d = 16, h = dock_rand + 2);
        translate([dock_x0 + halter_b / 2 + dock_rand, y0 + tl / 2, boden - 0.6]) rotate([0, 0, 90])
            linear_extrude(1) text("FLASH-HALTERUNG", size = 4, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
    }
}

module wanne() {
    difference() {
        union() {
            intersection() {
                pk() difference() { aussen_lokal(); innen_lokal(); }
                ueber_boden();
            }
            intersection() {   // Boden
                pk() aussen_lokal();
                translate([-500, -500, 0]) cube([1000, 1000, boden]);
            }
            intersection() {   // Dome, Stützsäule, Deckeldome
                pk() dome_lokal();
                pk() aussen_lokal();
                ueber_boden();
            }
            dock();
        }
        pk() oeffnungen_lokal();
        pk() einsaetze_lokal();
        pk() beschriftung_wand();
    }
}

// ------------------------------------------------------------------ Deckel
td_x0 = td_usb_x;                 // T-Display entlang u: USB-Kante … Antennenende
module fenster_lokal() {
    u0 = td_x0 + 12.18 - fenster_rand - td_tol; u1 = td_x0 + 54.90 + fenster_rand + td_tol;
    q = 22.70 / 2 + fenster_rand + td_tol;
    hull() {
        kasten_uv(u0, td_mitte_y - q, u1, td_mitte_y + q, h_innen - 0.1, h_innen);
        kasten_uv(u0 - deckel_d, td_mitte_y - q - deckel_d, u1 + deckel_d, td_mitte_y + q + deckel_d,
                  h_innen + deckel_d, h_innen + deckel_d + 0.1);
    }
}

tasten = [["BOOT", [td_x0 + taste_x, td_mitte_y - taste_quer]], ["KEY", [td_x0 + taste_x, td_mitte_y + taste_quer]]];
deckelschrauben = concat([for (h = pcb_loecher) if (h[0] == "H1" || h[0] == "H2") [h[1], h[2]]], deckeldome);

module schrift_deckel(t, u, v, size = 2.2, rot = 0) {
    bei(u, v, h_innen + deckel_d - 0.6) rotate([0, 0, rot])
        linear_extrude(1) text(t, size = size, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
}

// Hohe Bauteile: Tasche (Deckel innen ausgedünnt) oder Haube (Deckel nach oben aufgesetzt)
drv_mitte = [(kasten_drv[0] + kasten_drv[2]) / 2, (kasten_drv[1] + kasten_drv[3]) / 2];
function zu_hoch(b) = b[5] + luft_oben > h_innen;
function tasche(b) = zu_hoch(b) && b[5] + luft_oben <= h_innen + deckel_d - deckel_rest;
function haube(b) = zu_hoch(b) && !tasche(b);
module innenraum_hoch(b) kasten_uv(b[1] - haube_rand, b[2] - haube_rand, b[3] + haube_rand, b[4] + haube_rand, h_innen - 1, b[5] + luft_oben);
module haube_aussen(b) kasten_uv(b[1] - haube_rand - haube_wand, b[2] - haube_rand - haube_wand, b[3] + haube_rand + haube_wand,
                                 b[4] + haube_rand + haube_wand, h_innen, b[5] + luft_oben + deckel_d);
for (b = pcb_bauteile) if (zu_hoch(b)) echo(str(b[0], ": ", b[5], " mm → ", tasche(b) ? "Tasche" : "Haube"));

// Sockel: hinten rund, vorn gerade bis zur Deckelkante (Fläche für die Beschriftung)
module sockel_aussen(t) {
    d = sockel_innen + 2 * sockel_wand;
    bei(t[1][0], t[1][1], h_innen) cylinder(d = d, h = deckel_d + sockel_h);
    kasten_uv(t[1][0] - d / 2, t[1][1], t[1][0] + d / 2, pcb_t - yv, h_innen, h_innen + deckel_d + sockel_h);
}

module deckel_lokal() {
    difference() {
        union() {
            translate([u_min, yv, h_innen]) cube([u_max - u_min, yh - yv, deckel_d]);
            // Zentrierrand innen
            difference() {
                translate([-rand_l + spiel, -rand_v + spiel, h_innen - 2]) cube([pcb_b + rand_l + rand_r - 2 * spiel, pcb_t + rand_v + rand_h - 2 * spiel, 2.01]);
                translate([-rand_l + spiel + 1.2, -rand_v + spiel + 1.2, h_innen - 3]) cube([pcb_b + rand_l + rand_r - 2 * spiel - 2.4, pcb_t + rand_v + rand_h - 2 * spiel - 2.4, 4]);
                for (d = deckeldome) bei(d[0], d[1], h_innen - 3) cylinder(d = deckeldom_d + 1, h = 4);
                for (t = bananen) bei(t[1][0], t[1][1], h_innen - 3) cylinder(d = banane_koerper_d + 1, h = 4);
            }
            // Führungsrohre der Druckstifte
            for (t = tasten) bei(t[1][0], t[1][1], h_innen - 4) cylinder(d = rohr_d, h = 4.01);
            // KY-040: Stützsäule mit Zapfen ins Befestigungsloch (Verdrehsicherung)
            ky_rahmen() translate([ky_loch[0], ky_loch[1] - ky_enc_ab, 0]) {
                // zur Stiftleiste hin abgeflacht (Stiftleiste beginnt ky_l - ky_enc_ab - 2,6 ab Achse)
                intersection() {
                    cylinder(d = 6, h = ky_enc_h + 0.01);
                    translate([-5, -5, -1]) cube([10, 5 + (ky_l - 2.6 - ky_loch[1]) - 0.4, ky_enc_h + 2]);
                }
                translate([0, 0, -ky_d - 0.8]) cylinder(d = ky_zapfen_d, h = ky_d + 0.81);
            }
            // Lichtschächte LEDs: greifen über die Kuppe
            for (l = leds) bei(l[1][0], l[1][1], led_kuppe_w - led_greift) cylinder(d = led_schacht_d, h = h_innen - (led_kuppe_w - led_greift) + 0.01);
            // Hauben über Bauteilen, die höher sind, als eine Tasche erlaubt
            for (b = pcb_bauteile) if (haube(b)) haube_aussen(b);
            for (t = gleistaster) sockel_aussen(t);
            // Deckeldome hinten: drücken über H1/H2 auf die Platine
            for (h = pcb_loecher) if (h[0] == "H1" || h[0] == "H2") bei(h[1], h[2], 0.05) cylinder(d = 7, h = h_innen - 0.04);
        }
        fenster_lokal();
        for (t = tasten) bei(t[1][0], t[1][1], h_innen - 5) cylinder(d = stift_loch, h = 10);
        for (l = leds) bei(l[1][0], l[1][1], 0) cylinder(d = led_loch, h = 30);
        // Taschen und Hauben (innen)
        for (b = pcb_bauteile) if (tasche(b) || haube(b)) innenraum_hoch(b);
        // Drehgeber KY-040 und Bananenbuchsen
        bei(enc_pos[0], enc_pos[1], h_innen - 1) cylinder(d = enc_bohrung, h = 10);
        for (t = bananen) bei(t[1][0], t[1][1], h_innen - 1) cylinder(d = banane_loch, h = 10);
        // Gleistaster: Sockel innen hohl, Deckelstärke deckel_d bleibt (Gewinde ca. 8 mm)
        for (t = gleistaster) {
            bei(t[1][0], t[1][1], h_innen - 3) cylinder(d = sockel_innen, h = 3 + sockel_h);
            bei(t[1][0], t[1][1], h_innen) cylinder(d = taster_loch, h = sockel_h + 10);
            bei(t[1][0], 101.6, h_innen + sockel_h + deckel_d - 0.6) linear_extrude(1)
                text(t[0], size = 2.8, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
        }
        // Schrauben (Senkkopf)
        for (s = deckelschrauben) bei(s[0], s[1], -1) {
            cylinder(d = schraube_d, h = h_innen + 10);
            translate([0, 0, 1 + h_innen + deckel_d - (senk_d - schraube_d) / 2]) cylinder(d1 = schraube_d, d2 = senk_d, h = (senk_d - schraube_d) / 2 + 0.01);
        }
        // Schraubendreher-Löcher über den Klemmen
        for (k = klemmen) for (p = [k[1], k[2]]) bei(p[0], p[1], h_innen - 1) cylinder(d = 5, h = 10);
        // Lüftung über dem Pololu DRV8876
        for (i = [-2:2]) kasten_uv(drv_mitte[0] + i * 3.2 - 0.8, kasten_drv[1] + 3, drv_mitte[0] + i * 3.2 + 0.8, kasten_drv[3] - 3, h_innen - 1, h_innen + deckel_d + 1);
        // Beschriftung
        schrift_deckel("LOK-TESTSTAND", 42, 14, 4.0);
        // BOOT/KEY außen neben den Stiften (zum Fenster hin ist kein Platz)
        for (t = tasten) schrift_deckel(t[0], t[1][0], t[1][1] + sign(t[1][1] - td_mitte_y) * 4.5, 1.8);
        schrift_deckel("POWER", leds[0][1][0], leds[0][1][1] + 4.5, 1.8);
        schrift_deckel("Gleis", leds[1][1][0], leds[1][1][1] + 4.5, 2.2);
        for (k = klemmen) schrift_deckel(k[0], (k[1][0] + k[2][0]) / 2, k[1][1] + 9, 2.2);
        schrift_deckel("12–15 V", pos_dc[0], 9, 2.2);
        // A/B außen neben den Buchsen, davor stehen die Sockel der Gleistaster
        for (i = [0, 1]) schrift_deckel(bananen[i][0], bananen[i][1][0] + (i == 0 ? -8.5 : 8.5), bananen[i][1][1], 3.0);
    }
}
module deckel() pk() deckel_lokal();

// ------------------------------------------------------------------ Druckstifte, Knopf
stift_l = (h_innen + deckel_d + 1.5) - (taste_w + 0.3);
module stift() {
    cylinder(d = stift_d, h = stift_l);
    translate([0, 0, stift_l]) cylinder(d = 5, h = 2);
}
module stifte_eingebaut() pk() for (t = tasten) bei(t[1][0], t[1][1], taste_w + 0.3) stift();

module knopf() {   // für KY-040 (EC11, 6-mm-D-Welle, Abflachung 4,5 mm – prüfen), kopfüber drucken
    difference() {
        union() {
            cylinder(d = 20, h = 14, $fn = 60);
            for (a = [0:15:359]) rotate([0, 0, a]) translate([10, 0, 0]) cylinder(d = 1.6, h = 14, $fn = 12);
        }
        translate([0, 0, -0.1]) intersection() {
            cylinder(d = 6.15, h = 12.1);
            translate([-3.2, -1.65 - 0.05, 0]) cube([6.4, 4.5 + 0.1, 12.1]);
        }
        translate([0, 7, 13.4]) cylinder(d = 2, h = 1);   // Markierung
    }
}
module knopf_eingebaut() pk() bei(enc_pos[0], enc_pos[1], h_innen + deckel_d + 1) knopf();

// ------------------------------------------------------------------ Modelle für Ansicht und Kollision
module platine_lokal() translate([0, 0, -pcb_d]) linear_extrude(pcb_d) polygon([for (p = pcb_kontur) [p[0], V(p[1])]]);

module bauteile_lokal() {
    // Courtyard-Hüllquader um den Courtyard-Rand verkleinert ≈ Bauteilkörper
    for (b = pcb_bauteile) kasten_uv(b[1] + crtyd_rand, b[2] + crtyd_rand, b[3] - crtyd_rand, b[4] - crtyd_rand, 0, b[5]);
    // T-Display: Buchsenleisten, Board mit Rückseiten-Bauteilen, USB-Buchse, Glas
    for (y = [td_p1_y, td_p1_y + 22.86]) kasten_uv(td_x0 + 24 - 1.4, y - 1.27, td_x0 + 24 + 27.94 + 1.4, y + 1.27, 0, td_w);
    kasten_uv(td_x0, td_mitte_y - td_b / 2, td_x0 + td_l, td_mitte_y + td_b / 2, td_w - td_rueckseite, td_w + td_pcb_d);
    kasten_uv(td_x0 - 3.5, td_mitte_y - 4.5, td_x0 + 7.5, td_mitte_y + 4.5, td_w + td_pcb_d + usb_mitte - 1.65, td_w + td_pcb_d + usb_mitte + 1.65);
    kasten_uv(td_x0 + glas_x, td_mitte_y - 12.98, td_x0 + 56.53, td_mitte_y + 12.98, td_w + td_pcb_d, td_w + td_pcb_d + td_glas_ueber);
}
// KY-040: Ursprung = Achse auf Höhe Platinenoberseite, +y = Richtung Stiftleiste
module ky_rahmen() bei(enc_pos[0], enc_pos[1], h_innen - ky_enc_h) rotate([0, 0, ky_dreh]) children();
module ky040_lokal() ky_rahmen() difference() {
    union() {
        translate([-ky_b / 2, -ky_enc_ab, -ky_d]) cube([ky_b, ky_l, ky_d]);                 // Platine
        translate([-6.2, -6.6, 0]) cube([12.4, 13.2, ky_enc_h - 0.01]);                   // Drehgeber
        translate([-6.5, -7.5, -ky_d - 2]) cube([13, 15, 2]);                             // Lötstellen unten
        translate([-6.6, ky_l - ky_enc_ab - 2.6, 0]) cube([13.2, 2.6 + ky_stecker, 3]);   // Stiftleiste + Dupont
    }
    translate([ky_loch[0], ky_loch[1] - ky_enc_ab, -5]) cylinder(d = ky_loch_d, h = 10);
}
module bananen_lokal() for (t = bananen) bei(t[1][0], t[1][1], h_innen - banane_tiefe) cylinder(d = banane_koerper_d, h = banane_tiefe - 0.01);
// Gleistaster: Mutter/Körper, Lötfahnen, Litzenbogen nach hinten
module taster_lokal() for (t = gleistaster) {
    w = h_innen + sockel_h;
    bei(t[1][0], t[1][1], w - taster_koerper_t) cylinder(d = taster_mutter_d, h = taster_koerper_t - 0.01);
    bei(t[1][0], t[1][1], w - taster_tiefe) cylinder(d = taster_fahnen_d, h = taster_tiefe - 1);
    kasten_uv(t[1][0] - 3, t[1][1] - taster_fahnen_d / 2 - taster_litze, t[1][0] + 3, t[1][1], w - taster_tiefe, w - taster_koerper_t);
}
module taster_kappen() for (t = gleistaster) color(t[0] == "EIN" ? "green" : "red")
    pk() bei(t[1][0], t[1][1], h_innen + deckel_d + sockel_h) { cylinder(d = 10, h = 1.5); cylinder(d = 6, h = 6); }
module einbau_lokal() { ky040_lokal(); bananen_lokal(); taster_lokal(); }
module halter_dummy() translate([dock_x0 + dock_rand + spiel, wanne_y_min + 4 + dock_rand + spiel, boden]) cube([halter_b, halter_l, halter_h]);

// ------------------------------------------------------------------ Ausgabe
module zusammenbau(schnitt = false) {
    intersection() {
        union() {
            color("lightgray") wanne();
            color("darkgreen") pk() platine_lokal();
            color("goldenrod") pk() bauteile_lokal();
            color("dimgray") pk() einbau_lokal();
            color("steelblue", 0.55) deckel();
            color("orange") stifte_eingebaut();
            color("black") knopf_eingebaut();
            taster_kappen();
            color("white", 0.4) halter_dummy();
        }
        if (schnitt) translate([td_x0 + 30, -500, -500]) cube([1000, 1000, 1000]);
        else translate([-500, -500, -500]) cube([1000, 1000, 1000]);
    }
}

module druckplatte() {
    %translate([0, 0, -0.6]) difference() { cube([bett, bett, 0.5]); translate([1, 1, -1]) cube([bett - 2, bett - 2, 3]); }   // Druckbett
    translate([-u_min, -wanne_y_min, 0]) wanne();
    translate([-u_min, wanne_y_max - wanne_y_min + 8 + deckel_l, h_innen + deckel_d])
        rotate([180, 0, 0]) translate([0, -yv, 0]) deckel_lokal();
    for (i = [0, 1]) translate([dock_x1 - u_min + 8 + i * 8, 10, 0]) stift();
    translate([dock_x1 - u_min + 15, 30, 14]) rotate([180, 0, 0]) knopf();
}

if (teil == "zusammenbau") zusammenbau();
else if (teil == "schnitt") zusammenbau(true);
else if (teil == "wanne") wanne();
else if (teil == "deckel") rotate([180, 0, 0]) deckel_lokal();
else if (teil == "stifte") for (i = [0, 1]) translate([i * 8, 0, 0]) stift();
else if (teil == "knopf") rotate([180, 0, 0]) knopf();
else if (teil == "druckplatte") druckplatte();
else if (teil == "kollision_deckel") intersection() { deckel(); pk() union() { bauteile_lokal(); platine_lokal(); } }
else if (teil == "kollision_wanne") intersection() { wanne(); pk() union() { bauteile_lokal(); platine_lokal(); einbau_lokal(); } }
else if (teil == "kollision_einbau") intersection() { pk() einbau_lokal(); pk() union() { bauteile_lokal(); platine_lokal(); } }
else if (teil == "kollision_einbau_unter") {   // Einbauteile untereinander
    intersection() { pk() taster_lokal(); pk() union() { ky040_lokal(); bananen_lokal(); } }
    intersection() { pk() bananen_lokal(); pk() ky040_lokal(); }
}
else if (teil == "kollision_einbau_deckel") intersection() { pk() einbau_lokal(); deckel(); }
else if (teil == "kollision_stifte") intersection() { stifte_eingebaut(); pk() union() { bauteile_lokal(); platine_lokal(); } }
else if (teil == "kollision_deckel_wanne") intersection() { deckel(); wanne(); }
else if (teil == "kollision_halter") intersection() { halter_dummy(); wanne(); }
