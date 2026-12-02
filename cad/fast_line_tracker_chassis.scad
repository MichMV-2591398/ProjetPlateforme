// =====================================================================
//  Fast line tracker - châssis imprimable 3D (420-314) - version 3
//  Cotes mesurées par David le 27 novembre 2026.
//  v3 (29 nov. 2026) : barre capteurs réglable (fentes) -> bras de 90 à 120 mm.
//  v3.1 (30 nov. 2026) : batterie externe mesurée, posée en travers à l'arrière.
//  v3.2 (30 nov. 2026) : entretoises taraudées (2 vis M3 x 12 au lieu d'une M3 x 40) ;
//                        console arrière (remplace le support de matrice) : matrice 8x8,
//                        modules Keyestudio potentiomètre, bouton et LED RGB, tournés vers l'arrière.
//  Unités : mm.  Avant du robot = +Y.  Dessus de la plaque = +Z.
//
//  Choisir la pièce à exporter avec la variable PART :
//    "assemblage"      aperçu de toutes les pièces en position
//    "chassis"         plaque principale (déjà retournée pour l'impression)
//    "barre"           barre des 5 capteurs de ligne (fixation par fentes)
//    "entretoise"      entretoise de la barre capteurs (en imprimer 2)
//    "hcsr04"          support du capteur ultrason
//    "console"         console arrière inclinée : matrice, potentiomètre, bouton, LED
//    "cale_roulette"   cale de la roue folle (à imprimer quand on l'aura)
// =====================================================================

PART = "assemblage";

// ---------- Plaque ----------
plaque_l   = 150;     // largeur (X)
plaque_L   = 180;     // longueur (Y)
plaque_ep  = 4;       // épaisseur
coin_r     = 12;

// ---------- Roues et moteurs TT (mesurés) ----------
roue_d          = 65.57;
roue_largeur    = 25.13;
moteur_L        = 61.98;   // longueur réducteur + moteur
moteur_h        = 22.35;   // hauteur (verticale une fois monté)
moteur_ep       = 19.04;   // épaisseur (dans le sens de l'axe)
axe_depuis_bout = 10.45;   // A : bout du réducteur -> centre de l'axe
trous_axe       = 17.68;   // C : centre de l'axe -> centre des trous
trous_entraxe   = 14.78;   // B : distance entre les 2 trous (verticale)
trou_moteur_d   = 2.5;     // trou mesuré ~2,26 mm -> vis M2
axe_y           = 10;      // position Y de l'axe des roues sur la plaque

// ---------- Capteurs de ligne Keyestudio (mesurés) ----------
capt_L        = 41.65;     // longueur du circuit
capt_W        = 10.45;     // largeur du circuit
capt_trou1    = 26.49;     // bout côté broches -> trou 1
capt_trou2    = 37.70;     // bout côté broches -> trou 2
capt_ir       = 8.33;      // bout côté capteur -> centre du capteur IR
capt_ir_h     = 5.6;       // face du circuit -> bout du capteur IR
pcb_ep        = 1.6;       // épaisseur du circuit
ir_sol        = 8;         // hauteur voulue du bout du capteur IR au-dessus du sol
capteur_pas   = 18;        // espacement entre les capteurs (ligne de ~19 mm)
barre_ep      = 5;         // un peu plus épaisse qu'en v2 : la barre peut dépasser de 50 mm

// ---------- Bras des capteurs (axe des roues -> ligne des capteurs IR) ----------
bras_min       = 90;       // barre reculée au maximum
reglage_barre  = 30;       // longueur des fentes : bras réglable de 90 à 120 mm
bras_capteurs  = 90;       // position montrée dans l'assemblage (bras_min à bras_min + reglage_barre)
assert(bras_capteurs >= bras_min && bras_capteurs <= bras_min + reglage_barre,
       "bras_capteurs doit être entre bras_min et bras_min + reglage_barre");

// ---------- HC-SR04 (mesuré) ----------
hc_entraxe    = 27.11;     // distance entre les centres des yeux
hc_trou_d     = 16.6;      // yeux de 15,86 mm + jeu
hc_vis_L      = 41.65;     // entraxe des vis du circuit (horizontal)
hc_vis_H      = 16.70;     // entraxe des vis du circuit (vertical)

// ---------- Matrice 8x8 (mesurée) ----------
mat_L         = 51.81;
mat_W         = 32.37;
mat_entraxe   = 21.63;     // entraxe des trous de fixation

// ---------- Batterie externe (mesurée le 30 nov. 2026) ----------
batt_L   = 140.6;    // posée en travers (le long de X)
batt_l   = 67.5;     // profondeur (le long de Y)
batt_h   = 16.25;
batt_fil = 131;      // câble USB-C intégré, sort par un petit côté
batt_y   = -27.25;   // centre : entre le support de matrice (arrière) et la breadboard (avant)

// ---------- Modules Keyestudio (bouton et potentiomètre) ----------
mod_L        = 30.11;  // longueur mesurée (bouton 30,05 ; potentiomètre 29,91 ; RGB 30,11)
mod_W        = 20.02;  // largeur mesurée (30 nov. 2026)
mod_trou     = 9.11;   // bout côté broches -> centre du trou de fixation, mesuré (30 nov. 2026)
mod_dessous  = 2.5;    // hauteur des rails sous le circuit (soudures)

// ---------- Console arrière ----------
con_angle    = 60;     // inclinaison de la face (la face regarde vers l'arrière et vers le haut)
con_S        = 63;     // longueur de la face le long de la pente (matrice + module RGB au-dessus)
con_ep       = 3;      // épaisseur de la face
con_demi     = 61;     // demi-largeur de la console
sem_ep       = 5;      // épaisseur de la semelle
sem_y0       = -89;    // arrière de la semelle
sem_y1       = -64;    // avant de la semelle (la batterie commence à -61)
con_y_bas    = sem_y0 + con_ep * sin(con_angle) + 0.2;   // bas de la face
mod_u        = 44;     // centre des modules : potentiomètre à +X (droite), bouton à -X (gauche)
mod_v0       = 7;      // bout du module opposé aux broches (le long de la pente)
mat_v        = 20;     // centre de la matrice le long de la pente
rgb_v        = mat_v + mat_W / 2 + 4 + mod_W / 2;   // centre du module RGB (couché, au-dessus de la matrice)
con_fix      = [[-68.5, -72], [68.5, -72]];   // vis de la console dans la plaque (pattes)
con_fils     = [[-45, -76], [45, -76]];       // fentes des fils sous la console

// ---------- Disposition du dessus de la plaque ----------
bb_y     = 8;        // bord arrière de la breadboard (elle va jusqu'à Y = 62, juste derrière la fente des fils)
bb_L     = 81.64;    // breadboard mesurée (demi-format, 30 colonnes)
bb_l     = 54;

// ---------- Roue folle (à mesurer quand elle arrivera) ----------
roulette_h       = 20;     // hauteur totale de la roue folle
roulette_entraxe = 25;     // entraxe de ses 2 trous
roulette_y       = -75;

m3        = 3.3;   // passage de vis M3
m3_pilote = 2.8;   // vis M3 autotaraudeuse dans le plastique
$fn = 48;

// ---------- Valeurs calculées ----------
H_plaque     = roue_d / 2 + moteur_h / 2;                 // dessous de plaque -> sol
barre_sol    = ir_sol + capt_ir_h + pcb_ep;               // dessous de la barre -> sol
entretoise_h = H_plaque - barre_sol - barre_ep;
moteur_x     = plaque_l / 2 - moteur_ep / 2;              // centre du moteur en X
moteur_y_av  = axe_y + axe_depuis_bout;                   // bout avant (réducteur)
trous_y      = axe_y - trous_axe;                         // Y des trous du moteur
barre_fix    = [[-50, plaque_L / 2 - 6], [50, plaque_L / 2 - 6]];  // trous de la plaque
hc_fix_y     = plaque_L / 2 - 12;
cale_h       = H_plaque - roulette_h;
// Dans son propre repère, la barre est dessinée en position avancée au maximum
// (ligne IR à axe_y + bras_min + reglage_barre). On la recule de "recul" à l'assemblage.
barre_ir     = axe_y + bras_min + reglage_barre;
recul        = bras_min + reglage_barre - bras_capteurs;

echo(str("Dessous de plaque / sol = ", H_plaque, " mm"));
echo(str("Entretoises capteurs = ", entretoise_h, " mm"));
echo(str("Cale de roue folle = ", cale_h, " mm"));
echo(str("Batterie externe : Y de ", batt_y - batt_l / 2, " à ", batt_y + batt_l / 2,
         " mm (centre ", axe_y - batt_y, " mm derrière l'axe)"));
echo(str("Bras des capteurs réglable de ", bras_min, " à ", bras_min + reglage_barre,
         " mm (assemblage : ", bras_capteurs, " mm)"));

// ---------- Outils ----------
module plaque_arrondie(l, L, ep, r) {
    linear_extrude(ep) offset(r) square([l - 2 * r, L - 2 * r], center = true);
}
module oblong(l, w, h) {           // trou oblong le long de Y
    hull() for (s = [-1, 1]) translate([0, s * (l - w) / 2, 0]) cylinder(d = w, h = h);
}
module oblong_x(l, w, h) { rotate([0, 0, 90]) oblong(l, w, h); }

// ---------- Plaque principale ----------
module chassis() {
    rail_x = moteur_x - moteur_ep / 2 - 0.3;               // face intérieure du moteur
    difference() {
        union() {
            plaque_arrondie(plaque_l, plaque_L, plaque_ep, coin_r);
            for (s = [-1, 1]) {
                // Support vertical du moteur (vissé avec 2 vis M2)
                translate([s > 0 ? rail_x - 4 : -rail_x, moteur_y_av - moteur_L + 4, -moteur_h])
                    cube([4, moteur_L - 4, moteur_h]);
                // Butée avant
                translate([s > 0 ? rail_x - 4 : -plaque_l / 2, moteur_y_av, -8])
                    cube([moteur_ep + 4.3, 3, 8]);
            }
        }
        // Trous M2 du moteur dans le support (même position que les trous du moteur)
        for (s = [-1, 1]) for (dz = [-1, 1])
            translate([s * (rail_x - 6), trous_y, -moteur_h / 2 + dz * trous_entraxe / 2])
                rotate([0, 90, 0]) cylinder(d = trou_moteur_d, h = 12, center = true);
        // Fentes de serre-câbles (arrière du moteur, hors de la zone de la roue)
        for (s = [-1, 1]) for (y = [axe_y - roue_d / 2 - 5, moteur_y_av - moteur_L + 4]) {
            translate([s * (rail_x - 7), y, -1]) oblong(5, 2.8, plaque_ep + 2);
            translate([s * plaque_l / 2, y, plaque_ep / 2]) cube([3, 5, plaque_ep + 2], center = true);
        }
        // Grille M3 au pas de 10 mm (breadboard, batterie externe, matrice, serre-câbles)
        for (x = [-40 : 10 : 40]) for (y = [-60 : 10 : 60])
            translate([x, y, -1]) cylinder(d = m3, h = plaque_ep + 2);
        // Fixation de la barre capteurs
        for (p = barre_fix) translate([p[0], p[1], -1]) cylinder(d = m3, h = plaque_ep + 2);
        // Fixation du support HC-SR04
        for (x = [-18, 18]) translate([x, hc_fix_y, -1]) cylinder(d = m3, h = plaque_ep + 2);
        // Fixation de la cale de roue folle (2 vis M3 par le dessus)
        for (dy = [-9, 9]) translate([0, roulette_y + dy, -1]) cylinder(d = m3, h = plaque_ep + 2);
        // Fixation de la console arrière + fentes de ses fils
        for (p = con_fix) translate([p[0], p[1], -1]) cylinder(d = m3, h = plaque_ep + 2);
        for (p = con_fils) translate([p[0], p[1], -1]) oblong(12, 6, plaque_ep + 2);
        // Passages de fils
        translate([0, plaque_L / 2 - 23, -1]) oblong_x(30, 8, plaque_ep + 2);
        for (s = [-1, 1]) translate([s * 47, axe_y + 22, -1]) oblong(16, 6, plaque_ep + 2);
    }
}

// ---------- Barre des capteurs ----------
// Les circuits sont vissés SOUS la barre, dos à plat, composants vers le sol.
// Broches vers l'arrière, capteur IR vers l'avant.
// Fixation par 2 fentes de "reglage_barre" mm : on glisse la barre puis on serre
// (vis M3 + rondelle sous la barre, écrou sur le dessus de la plaque).
module barre() {
    fix_y = barre_fix[0][1];
    y_min = fix_y - 7;
    y_max = barre_ir + capt_ir + 2;
    difference() {
        translate([-58, y_min, 0]) cube([116, y_max - y_min, barre_ep]);
        // fentes de réglage (de fix_y à fix_y + reglage_barre)
        for (p = barre_fix) translate([p[0], fix_y + reglage_barre / 2, -1])
            oblong(reglage_barre + m3, m3, barre_ep + 2);
        // repères tous les 10 mm à côté des fentes (petites encoches sur le dessous)
        for (p = barre_fix) for (d = [0 : 10 : reglage_barre])
            translate([p[0] + (p[0] > 0 ? 3.5 : -5.5), fix_y + d - 0.4, -0.01]) cube([2, 0.8, 0.6]);
        for (i = [-2 : 2]) {
            x = i * capteur_pas;
            // 2 trous par capteur (trous oblongs : ±1,2 mm de réglage)
            for (t = [capt_trou1, capt_trou2]) {
                y = barre_ir + capt_ir - (capt_L - t);
                translate([x, y, -1]) hull() for (dx = [-1.2, 1.2]) translate([dx, 0, 0]) cylinder(d = m3, h = barre_ep + 2);
            }
            // fenêtre au-dessus du potentiomètre de réglage (accès au tournevis)
            translate([x, barre_ir + capt_ir - capt_L + 16, -1]) oblong(8, 6, barre_ep + 2);
        }
        // allègements entre les fentes et les capteurs
        for (s = [-1, 1]) translate([s * 47, fix_y + reglage_barre + 14, -1]) oblong(14, 8, barre_ep + 2);
    }
}

// Entretoise taraudée : 1 vis M3 x 12 par le dessus de la plaque, 1 vis M3 x 12 (+ rondelle) par
// le dessous de la barre. Pour régler la barre, on desserre seulement la vis du dessous.
module entretoise() {
    difference() { cylinder(d = 9, h = entretoise_h); translate([0, 0, -1]) cylinder(d = m3_pilote, h = entretoise_h + 2); }
}

// ---------- Support HC-SR04 ----------
hc_l = 50; hc_h = 32; hc_ep = 3; hc_base = 16;
module hcsr04() {
    zc = hc_ep + 14;                   // hauteur du centre des yeux
    difference() {
        union() {
            cube([hc_l, hc_ep, hc_h]);
            cube([hc_l, hc_base, hc_ep]);
            for (x = [0, hc_l - 3]) hull() {
                translate([x, 0, 0]) cube([3, hc_base, hc_ep]);
                translate([x, 0, 0]) cube([3, hc_ep, hc_h - 6]);
            }
        }
        for (s = [-1, 1]) translate([hc_l / 2 + s * hc_entraxe / 2, -1, zc]) rotate([-90, 0, 0]) cylinder(d = hc_trou_d, h = hc_ep + 2);
        // 4 petits trous pour les vis du circuit (M2) ou des serre-câbles
        for (sx = [-1, 1]) for (sz = [-1, 1])
            translate([hc_l / 2 + sx * hc_vis_L / 2, -1, zc + sz * hc_vis_H / 2]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = hc_ep + 2);
        for (s = [-1, 1]) translate([hc_l / 2 + s * 18, hc_base / 2 + 2, -1]) cylinder(d = m3, h = hc_ep + 2);
    }
}

// ---------- Console arrière (matrice + potentiomètre + bouton + LED) ----------
// Repère de la face : u = X du robot, v = le long de la pente (0 en bas), w = vers l'extérieur.
// Côté extérieur de la face = vers l'arrière et vers le haut (vu par la personne derrière le robot).
module sur_face() {             // place un objet dessiné en (u, v, w) sur la face
    translate([0, con_y_bas, sem_ep]) rotate([con_angle, 0, 0]) children();
}
module socle_module(u) {        // rails + butées pour un module Keyestudio (broches vers le haut)
    lip_h = mod_dessous + 1.6 + 1;
    translate([u, 0, con_ep - 0.5]) {
        // rails sous les bords longs du circuit
        for (s = [-1, 1]) translate([s * (mod_W / 2 - 1.5) - 1, mod_v0, 0]) cube([2, mod_L, mod_dessous + 0.5]);
        // bossage sous le trou de fixation
        translate([0, mod_v0 + mod_L - mod_trou, 0]) cylinder(d = 7, h = mod_dessous + 0.5);
        // butées latérales (empêchent le module de tourner quand on tourne le bouton)
        for (s = [-1, 1]) translate([s > 0 ? mod_W / 2 + 0.3 : -mod_W / 2 - 2.3, mod_v0, 0])
            cube([2, mod_L * 0.6, lip_h + 0.5]);
        // butée du bas
        translate([-mod_W / 2 - 2.3, mod_v0 - 2, 0]) cube([mod_W + 4.6, 2, lip_h + 0.5]);
    }
}
module socle_rgb() {            // module RGB couché : long côté le long de u, broches vers -u (gauche)
    translate([0, rgb_v, con_ep - 0.5]) {
        for (s = [-1, 1]) translate([-mod_L / 2, s * (mod_W / 2 - 1.5) - 1, 0]) cube([mod_L, 2, mod_dessous + 0.5]);
        translate([-mod_L / 2 + mod_trou, 0, 0]) cylinder(d = 7, h = mod_dessous + 0.5);
        translate([-mod_L / 2, -mod_W / 2 - 2.3, 0]) cube([mod_L, 2, mod_dessous + 3.1]);   // butée du bas
    }
}
module console() {
    face_y1 = con_y_bas + con_S * cos(con_angle);
    face_z1 = sem_ep + con_S * sin(con_angle);
    difference() {
        union() {
            // semelle + pattes de fixation
            translate([-con_demi, sem_y0, 0]) cube([2 * con_demi, sem_y1 - sem_y0, sem_ep]);
            for (p = con_fix) translate([p[0] - (p[0] > 0 ? 8 : -8) * 0 - 4, p[1] - 5, 0]) hull() {
                translate([p[0] > 0 ? -4 : 4, 0, 0]) cube([8, 10, 4]);
                translate([0, 0, 0]) cube([8, 10, 4]);
            }
            // face inclinée
            sur_face() translate([-con_demi, 0, 0]) cube([2 * con_demi, con_S, con_ep]);
            // pied : soude le bas de la face à la semelle
            hull() {
                sur_face() translate([-con_demi, 0, 0]) cube([2 * con_demi, 4, con_ep]);
                translate([-con_demi, sem_y0, 0]) cube([2 * con_demi, 6, sem_ep]);
            }
            // goussets (ceux du milieu ont un passage de fils en bas) ; ils entrent de 1,5 mm dans la face
            dn = [-1.5 * sin(con_angle), 1.5 * cos(con_angle)];
            for (x = [-con_demi, -29.5, 26.5, con_demi - 3])
                translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(3) difference() {
                    polygon([[con_y_bas + dn[0], sem_ep - 0.5], [con_y_bas + dn[0], sem_ep + dn[1]],
                             [face_y1 + dn[0], face_z1 + dn[1]], [sem_y1, sem_ep - 0.5]]);
                    if (abs(x) < 40) translate([sem_y1 - 14, sem_ep - 1]) square([12, 9]);
                }
            // supports des modules
            sur_face() { socle_module(mod_u); socle_module(-mod_u); socle_rgb(); }
            // canons derrière la face pour les vis autotaraudeuses des modules
            sur_face() {
                for (s = [-1, 1]) translate([s * mod_u, mod_v0 + mod_L - mod_trou, -6]) cylinder(d = 7, h = 6.5);
                translate([-mod_L / 2 + mod_trou, rgb_v, -6]) cylinder(d = 7, h = 6.5);
            }
        }
        // trous des vis des modules (M3 autotaraudeuse, pilote 2,8 mm)
        sur_face() {
            for (s = [-1, 1]) translate([s * mod_u, mod_v0 + mod_L - mod_trou, -7]) cylinder(d = m3_pilote, h = 20);
            translate([-mod_L / 2 + mod_trou, rgb_v, -7]) cylinder(d = m3_pilote, h = 20);
        }
        // matrice : 2 paires de trous à 21,63 mm + fente pour ses broches
        sur_face() {
            for (s = [-1, 1]) translate([s * mat_entraxe / 2, mat_v, -1]) cylinder(d = m3, h = 20);
            for (s = [-1, 1]) translate([0, mat_v + s * mat_entraxe / 2, -1]) cylinder(d = m3, h = 20);
            translate([0, mat_v, -1]) oblong_x(16, 6, 20);
        }
        // vis de la console et fentes des fils
        for (p = con_fix) translate([p[0], p[1], -1]) cylinder(d = m3, h = 10);
        for (p = con_fils) translate([p[0], p[1], -1]) oblong(12, 6, sem_ep + 2);
        // dégagement des têtes de vis de la cale de roue folle (vissée avant la console)
        for (dy = [-9, 9]) translate([0, roulette_y + dy, -1]) cylinder(d = 7, h = 4);
        // rien ne dépasse de la plaque
        translate([-150, -plaque_L / 2 - 100, -1]) cube([300, 100, 200]);
    }
}

// ---------- Cale de la roue folle ----------
module cale_roulette() {
    prof = min(10, cale_h / 2 - 1);
    difference() {
        translate([-(roulette_entraxe / 2 + 6), -14, 0]) cube([roulette_entraxe + 12, 28, cale_h]);
        // vis de la roue folle (par le dessous)
        for (s = [-1, 1]) translate([s * roulette_entraxe / 2, 0, -1]) cylinder(d = m3_pilote, h = prof + 1);
        // vis de fixation à la plaque (par le dessus)
        for (dy = [-9, 9]) translate([0, dy, cale_h - prof]) cylinder(d = m3_pilote, h = prof + 1);
    }
}

// ---------- Aperçu des composants (non imprimés) ----------
module fantomes() {
    for (s = [-1, 1]) {
        color("gold") translate([s * moteur_x - moteur_ep / 2, moteur_y_av - moteur_L, -moteur_h])
            cube([moteur_ep, moteur_L, moteur_h]);
        color("dimgray") translate([s * (plaque_l / 2 + 4 + roue_largeur / 2), axe_y, -moteur_h / 2])
            rotate([0, 90, 0]) cylinder(d = roue_d, h = roue_largeur, center = true);
    }
    color("silver") translate([0, roulette_y, -H_plaque + roulette_h / 2]) sphere(d = roulette_h * 0.8);
    color("white") translate([-bb_L / 2, bb_y, plaque_ep]) cube([bb_L, bb_l, 9]);             // breadboard
    color("teal")  translate([-bb_L / 2, bb_y + bb_l / 2 - 9, plaque_ep + 9]) cube([45, 18, 4]); // Nano ESP32 (USB vers la gauche, côté câble de la batterie)
    color("royalblue") translate([-batt_L / 2, batt_y - batt_l / 2, plaque_ep]) cube([batt_L, batt_l, batt_h]);  // batterie externe
    color("darkgreen") for (i = [-2 : 2])
        translate([i * capteur_pas - capt_W / 2, axe_y + bras_capteurs + capt_ir - capt_L, -(H_plaque - barre_sol) - pcb_ep])
            cube([capt_W, capt_L, pcb_ep]);
}

module fantomes_console() {
    sur_face() {
        color("black") translate([-mat_L / 2, mat_v - mat_W / 2, con_ep + 3]) cube([mat_L, mat_W, 8.65]);  // matrice
        for (s = [-1, 1]) {
            color("black") translate([s * mod_u - mod_W / 2, mod_v0, con_ep + mod_dessous]) cube([mod_W, mod_L, 1.6]);
            color("gold")  translate([s * mod_u - 1.25, mod_v0 + mod_L, con_ep + mod_dessous + 1.6]) cube([2.5, 6, 2.5]);  // broches
        }
        color("gray")   translate([mod_u, mod_v0 + 12, con_ep + mod_dessous + 1.6]) cylinder(d = 6, h = 22);   // tige du potentiomètre
        color("yellow") translate([-mod_u, mod_v0 + 7, con_ep + mod_dessous + 1.6]) cylinder(d = 12, h = 8);   // bouton
        color("black")  translate([-mod_L / 2, rgb_v - mod_W / 2, con_ep + mod_dessous]) cube([mod_L, mod_W, 1.6]);  // module RGB
        color("gold")   translate([-mod_L / 2 - 6, rgb_v - 1.25, con_ep + mod_dessous + 1.6]) cube([6, 2.5, 2.5]);       // broches RGB
        color("white")  translate([mod_L / 2 - 9, rgb_v, con_ep + mod_dessous + 1.6]) cube([5, 5, 1.5], center = true); // DEL
    }
}

// ---------- Sélection ----------
if (PART == "chassis") {
    rotate([180, 0, 0]) translate([0, 0, -plaque_ep]) chassis();
} else if (PART == "barre") {
    barre();
} else if (PART == "entretoise") {
    entretoise();
} else if (PART == "hcsr04") {
    rotate([90, 0, 0]) hcsr04();
} else if (PART == "console") {
    console();
} else if (PART == "cale_roulette") {
    cale_roulette();
} else {
    color("burlywood") chassis();
    color("tan") translate([0, -recul, -(H_plaque - barre_sol)]) barre();
    color("tan") for (p = barre_fix) translate([p[0], p[1], -entretoise_h]) entretoise();
    color("tan") translate([hc_l / 2, hc_fix_y + hc_base / 2 + 2, plaque_ep]) rotate([0, 0, 180]) hcsr04();
    color("tan") translate([0, 0, plaque_ep]) console();
    %translate([0, 0, plaque_ep]) fantomes_console();
    color("tan") translate([0, roulette_y, -cale_h]) cale_roulette();
    %fantomes();
}
