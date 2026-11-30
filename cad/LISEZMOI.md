# Châssis imprimable — Fast line tracker (version 3.2)

Fichier source : `cad/fast_line_tracker_chassis.scad` (OpenSCAD, paramétrable).
Les STL et l'aperçu (`apercu_assemblage.png`) sont dans ce dossier.
Guide de montage : `cad/ASSEMBLAGE.md`. Visserie et achats : `docs/liste_achats.md`.

Pour réexporter une pièce : ouvrir le .scad dans OpenSCAD, mettre `PART = "chassis"` (ou une autre pièce), F6, puis Fichier → Exporter en STL.

## Pièces à imprimer
| Fichier STL | Qté | Réglages conseillés |
|---|---|---|
| chassis.stl (150 x 180 mm, déjà retourné) | 1 | PLA, 3 parois, 25-30 % (la plus longue, ~3-4 h) |
| console.stl (145 x 36 x 61 mm) | 1 | 3 parois, 25 %, sans supports |
| barre.stl (116 x 63 x 5 mm) | 1 | 3 parois, 30 % (doit être rigide) |
| entretoise.stl (Ø 9 x 23,76 mm, taraudée) | **2** | 100 % ou 4 parois |
| hcsr04.stl | 1 | Sans supports |
| cale_roulette.stl | 1 | **Attendre la roue folle** (mesurer hauteur + entraxe des trous) |

## Changements v3.2 (30 novembre 2026)
- **Console arrière** (nouvelle pièce `console`) : une face inclinée à 60° tournée vers l'arrière et vers le haut. Elle porte, vus de derrière le robot : le module **bouton** (gauche), la **matrice 8x8** (centre), le module **LED RGB** (au-dessus de la matrice) et le module **potentiomètre** (droite). La personne derrière le robot voit la matrice pendant qu'elle tourne le potentiomètre.
- Les 3 modules Keyestudio (bouton, potentiomètre, RGB) se fixent chacun avec 1 vis M3 x 10 + rondelle, vissée directement dans la console, entre des butées (le module potentiomètre ne peut pas tourner).
- **Plaque modifiée** : 2 trous pour les pattes de la console (X = ±68,5, Y = −72) et 2 fentes pour ses fils (X = ±45, Y = −76).
- **Entretoises taraudées** (Ø 9 mm, trou de 2,8 mm) : 2 vis M3 x 12 par entretoise (une par le dessus de la plaque, une par le dessous de la barre) au lieu d'une vis M3 x 40 introuvable dans les kits.
- Batterie externe (140,6 x 67,5 x 16,25 mm) posée **en travers**, de Y = −61 à +6,5 (centre 37 mm derrière l'axe).
- Breadboard demi-format (81,64 x 54 mm) : une seule, posée en travers de Y = +8 à +62.
- Paramètres : `mod_*` (modules), `con_*` (console), `sem_*` (semelle), `bb_*` (breadboard), `batt_*` (batterie).

## Changements v3 (29 novembre 2026)
- **Barre capteurs réglable** : les 2 trous de fixation sont devenus des fentes de 30 mm. On peut glisser la barre pour régler le bras (axe des roues → ligne des capteurs IR) de **90 à 120 mm** sans réimprimer. Repères gravés tous les 10 mm sous la barre, à côté des fentes.
- Barre plus épaisse (4 → 5 mm), car elle peut dépasser de 50 mm de la plaque. Les entretoises passent donc à 23,76 mm.
- Paramètres : `bras_min` (90), `reglage_barre` (30), `bras_capteurs` (position montrée dans l'assemblage).

### Choisir la position de la barre
| Virage le plus serré de la piste (rayon) | Bras conseillé |
|---|---|
| ≤ 150 mm | 90 mm (barre reculée au maximum) |
| ~200 mm | 100-110 mm |
| ≥ 300 mm | 120 mm (barre avancée au maximum) |

Plus le bras est long, plus l'angle est mesuré finement et plus le robot anticipe. En revanche, il perd la ligne plus facilement dans les virages serrés et il faut augmenter le D du PID. Commencer à 90 mm, puis avancer par pas de 10 mm.

Montage : vis M3 x 12 par le dessus de la plaque dans l'entretoise ; vis M3 x 12 + rondelle par le dessous, à travers la fente de la barre, dans l'entretoise. Pour régler, desserrer seulement les vis du dessous.

## Mesures prises
| Pièce | Mesure | Valeur |
|---|---|---|
| Moteur TT | Longueur / hauteur / épaisseur | 61,98 / 22,35 / 19,04 mm |
| Moteur TT | Bout du réducteur → axe (A) | 10,45 mm |
| Moteur TT | Axe → trous (C) | 17,68 mm |
| Moteur TT | Entre les 2 trous (B) / diamètre | 14,78 mm / ~2,26 mm (vis M2) |
| Roue | Diamètre / largeur | 65,57 / 25,13 mm |
| Capteur de ligne | Longueur / largeur | 41,65 / 10,45 mm |
| Capteur de ligne | Trous Ø3 à 26,49 et 37,70 mm du bout broches, 4,30 mm du bord | |
| Capteur de ligne | Bout capteur → centre IR / hauteur IR | 8,33 / 5,6 mm |
| Capteur de ligne | IR et potentiomètre du même côté ; broches coudées à 90° | |
| Matrice 8x8 | Longueur / largeur / épaisseur / entraxe trous | 51,81 / 32,37 / 8,65 / 21,63 mm |
| HC-SR04 | Entre les yeux / diamètre des yeux | 27,11 / 15,86 mm |
| HC-SR04 | Entraxe des vis (long. / haut.) | 41,65 / 16,70 mm |
| Batterie externe | Longueur / largeur / épaisseur | 140,6 / 67,5 / 16,25 mm |
| Batterie externe | Câble USB-C intégré, sort par un petit côté | 131 mm |
| Modules Keyestudio (bouton, potentiomètre, RGB) | Longueur | 30,05 / 29,91 / 30,11 mm |
| Modules Keyestudio | Largeur / bout côté broches → centre du trou | 20,02 / 9,11 mm |
| Module potentiomètre | Tige filetée perpendiculaire au circuit | |
| Module LED RGB | Broches G, R, B, V ; résistances sur le module | |
| Breadboard demi-format (30 colonnes) | Longueur / largeur | 81,64 / 54 mm |
| Imprimante | Bambu Lab, plateau | 256 x 256 mm |

## Valeurs calculées
- Dessous de la plaque au sol : 43,96 mm
- Bout des capteurs IR à ~8 mm du sol, de 90 à 120 mm devant l'axe (réglable)
- Batterie externe : centre 37,25 mm derrière l'axe
- Centre de gravité estimé : 15 à 20 mm derrière l'axe

## Encore à mesurer
- Roue folle : hauteur totale, entraxe des trous
- Piste : rayon du virage le plus serré (pour choisir la position de la barre)
