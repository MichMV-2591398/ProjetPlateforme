# Guide de montage — Fast line tracker (châssis v3.2)

Repère : **avant du robot = +Y** (côté capteurs), **gauche = −X** quand on regarde le robot de dessus, l'avant vers le haut.
Les positions (en mm) sont celles du fichier `fast_line_tracker_chassis.scad`. L'origine est au centre de la plaque et l'axe des roues est à Y = +10.

---

## 0. Avant de commencer
- Imprimer toutes les pièces, **sauf la cale de la roue folle** (attendre la roue folle pour la mesurer).
- Tester chaque composant seul avec les programmes de `test/` **avant** de tout fixer. C'est beaucoup plus simple à déboguer sur la table que sous le châssis.
- Quincaillerie : voir `docs/liste_achats.md` (longueurs corrigées pour la v3).

## 1. Impression
| Pièce | Qté | Orientation | Conseils |
|---|---|---|---|
| chassis | 1 | Déjà retournée dans le fichier (supports moteurs vers le haut) | PLA, 3 parois, 25-30 % de remplissage. Pièce la plus longue (~3-4 h) |
| barre | 1 | À plat | 3 parois, 30 % : elle peut dépasser de 50 mm, elle doit être rigide |
| entretoise | 2 | Debout | 100 % ou 4 parois (les vis se taraudent dedans) |
| hcsr04 | 1 | Déjà couchée dans le fichier | Pas de supports |
| console | 1 | Semelle à plat, telle qu'exportée | Face inclinée à 60° : pas de supports. 3 parois, 25 % |

Après l'impression : passer un foret de 3 mm dans les trous M3 et de 2 mm dans les trous M2 s'ils sont un peu fermés.

## 2. Préparer les moteurs (avant de les fixer)
1. Souder 2 fils (~15 cm) sur chaque moteur.
2. Souder un **condensateur 0,1 µF** directement sur les 2 bornes de chaque moteur.
3. Isoler les bornes (gaine thermorétractable ou ruban), car le canal B du TB6612 a déjà grillé.
4. Marquer les fils : moteur **gauche → AO1/AO2**, moteur **droit → BO1/BO2**.

## 3. Moteurs sur le châssis
1. Poser la plaque **à l'envers** (supports moteurs vers le haut).
2. Placer chaque moteur contre la face intérieure de son support, le **bout du réducteur contre la butée avant**, l'axe vers l'extérieur.
3. Visser avec 2 vis **M2 x 25** (ou x 30) + écrous par moteur. Le support fait 4 mm et le moteur 19 mm : x 25 suffit tout juste.
4. Faire passer les fils par les fentes latérales (X = ±47, Y = +32) et les tenir avec un serre-câble dans les petites fentes.
5. Enfoncer les roues sur les axes.

## 4. Capteurs sur la barre
1. Mettre la barre **à l'envers** (le dessous vers le haut).
2. Poser les 5 capteurs **dos à plat contre la barre**, composants (IR) vers le haut, donc vers le sol une fois monté.
   - Capteur IR vers l'**avant**, broches vers l'**arrière**.
   - Ordre vu de dessus : S1 (gauche) … S5 (droite). La barre étant retournée pendant le montage, **S1 se retrouve à droite** sur la table.
3. Visser chaque capteur avec 2 vis **M3 x 10** + écrous (barre 5 mm + circuit 1,6 mm + écrou).
4. Vérifier que chaque potentiomètre est sous sa fenêtre (accès au tournevis par le dessus).
5. Brancher les fils Dupont **maintenant** (plus difficile une fois la barre posée). Prévoir ~25 cm.

## 5. Barre sous le châssis
1. Châssis toujours à l'envers.
2. Pour chaque côté, l'entretoise (23,76 mm) est taraudée aux deux bouts (le PLA se taraude en vissant) :
   - 1 vis **M3 x 12** par le **dessus** de la plaque, vissée dans le haut de l'entretoise ;
   - 1 vis **M3 x 12** + rondelle par le **dessous**, à travers la fente de la barre, vissée dans le bas de l'entretoise.
3. **Position de départ : bras de 90 mm** = vis à l'**extrémité avant** des fentes (barre reculée au maximum).
   Pour avancer les capteurs : desserrer seulement les 2 vis du dessous, glisser la barre vers l'avant (repères gravés tous les 10 mm), resserrer. Vis à l'extrémité arrière des fentes = bras de 120 mm.
4. Passer les fils des capteurs par la fente centrale de la plaque (Y = +67).

## 6. Roue folle (quand elle arrivera)
1. Mesurer sa **hauteur totale** et l'**entraxe de ses trous**, puis mettre les valeurs dans `roulette_h` et `roulette_entraxe` du fichier .scad.
2. Imprimer `cale_roulette`, visser la roue folle dessous (vis M3 x 10 directement dans le plastique), puis visser la cale sous la plaque à Y = −75 (2 vis M3 x 10 par le dessus).
3. En attendant : faire les tests moteurs avec le robot **posé sur un support, roues dans le vide**.

## 7. Dessus du châssis
Remettre le robot à l'endroit. **La cale de la roue folle doit déjà être vissée** : ses 2 vis passent sous la console.

### 7a. Préparer la console arrière (avant de la visser)
La console regroupe tout ce que la personne derrière le robot doit voir ou toucher. Tout est tourné vers l'arrière et vers le haut.

| Élément (vu de derrière le robot) | Position sur la face | Fixation |
|---|---|---|
| Module **bouton** Keyestudio | À gauche | 1 vis M3 x 10 + rondelle dans le trou du module. Le module glisse entre les butées, **broches vers le haut** |
| **Matrice 8x8** | Au centre | 2 x M3 x 12, chacune avec 1 écrou comme entretoise entre la matrice et la face, + 1 écrou derrière. Ses fils passent par la fente derrière elle |
| Module **LED RGB** Keyestudio | Au-dessus de la matrice, couché, broches vers la gauche | 1 vis M3 x 10 + rondelle |
| Module **potentiomètre** Keyestudio | À droite (main droite) | 1 vis M3 x 10 + rondelle, broches vers le haut. Les butées empêchent le module de tourner quand on tourne le bouton |

Brancher les fils Dupont sur les modules **avant** de visser la console : les vis de la matrice se serrent par l'intérieur de la console.

### 7b. Disposition, de l'avant vers l'arrière
| Élément | Position (Y) | Fixation |
|---|---|---|
| Support HC-SR04 | Avant, de +72 à +88 (2 trous dédiés, X = ±18) | 2 x M3 x 10 + écrous |
| HC-SR04 | Yeux dans les 2 grands trous | Vis M2 ou serre-câbles dans les 4 petits trous |
| *(fente des fils des capteurs)* | +63 à +71 | Laisser dégagée |
| Breadboard demi-format (81,64 x 54 mm) : Nano + TB6612 seulement | De +8 à +62, centrée, long côté en travers. Nano à un bout (colonnes 1-15), **port USB vers le côté où sort le câble de la batterie** ; TB6612 à l'autre bout | Adhésif double face d'origine ou serre-câbles dans la grille |
| **Batterie externe** (140,6 x 67,5 x 16,25 mm) | **En travers**, de −61 à +6,5 | 2 bandes de velcro ; elle est coincée entre la breadboard et la console |
| **Console arrière** | De −64 à −89 (la face dépasse au-dessus de la batterie, sans la toucher) | 2 x M3 x 12 + écrous dans les pattes (X = ±68,5, Y = −72) |

**Fils de la console :** ils descendent dans la console, passent par les 2 fentes de la semelle et de la plaque (X = ±45, Y = −76), longent le dessous de la plaque, puis remontent par les fentes latérales (X = ±47, Y = +32) jusqu'à la breadboard. Les goussets du milieu ont un passage en bas pour les fils de la matrice. Prévoir des fils Dupont de 30 cm.

**Câble de la batterie (USB-C intégré, 131 mm) :** il sort par un petit côté de la batterie. Le faire longer l'avant de la batterie jusqu'au Nano, puis tenir le surplus avec un serre-câble. Il doit rester loin des roues.

**Centre de gravité estimé :** environ 15 à 20 mm derrière l'axe des roues. La majorité du poids repose sur les roues motrices : très bonne adhérence. Si on voit le robot piquer du nez aux arrêts, ralentir progressivement dans le code (rampe de vitesse).

## 8. Câblage
Suivre `docs/PLAN_ELECTRIQUE.md` et `docs/schema_cablage.svg`. Rappels :
- Batterie externe → câble USB-C → Nano. **VBUS → VM** du TB6612, **3V3 → rail 3V3**, masses communes.
- **470 µF** entre VM et GND du TB6612 (respecter la polarité).
- STBY du TB6612 au 3V3.
- Capteurs : S1→A0, S2→A1, S3→A2, S4→A3, S5→A4.
- Modules Keyestudio : voir la section « Modules Keyestudio » de `docs/PLAN_ELECTRIQUE.md` (la LED RGB et le bouton sont peut-être **inversés** par rapport au code actuel : les vérifier avec leurs tests).
- Regrouper les fils avec des serre-câbles. Aucun fil ne doit pendre près des roues ni sous la barre (il frotterait sur la piste).

## 9. Vérifications avant de rouler
1. **Équilibre :** poser le robot sur la table et appuyer légèrement sur l'avant, puis relâcher. Il doit revenir sur la roue folle.
2. **Hauteur des capteurs :** les capteurs IR doivent être à ~8 mm du sol, et la barre bien parallèle au sol.
3. **Tests dans cet ordre** (`test/`) :
   1. `test_button.py`, `test_potentiometer.py`, `test_rgb_led.py`, `test_matrix.py`
   2. `test_line_sensors.py` : régler les potentiomètres des capteurs par les fenêtres. La DEL de chaque capteur doit changer **seulement** sur la ligne noire.
   3. `test_motors.py`, **roues dans le vide**. Vérifier que les 2 roues avancent dans le même sens. Sinon, inverser les fils du moteur en cause.
   4. `test_ultrasonic.py`
   5. `test_line_follow.py` à basse vitesse, puis `main.py`.
4. Régler le PID avec la barre à 90 mm, puis avancer la barre de 10 mm à la fois si le robot suit bien (augmenter un peu le D à chaque fois).
