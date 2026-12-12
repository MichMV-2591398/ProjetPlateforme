# Fast Line Tracker — Robot suiveur de ligne rapide

**Cours :** 420-314 — Épreuve finale (Automne 2026)  
**Plateforme :** Arduino Nano ESP32 (ABX00083), programmé en MicroPython   

## Membres de l'équipe
- David
- Michael

---

## Livrable 1 — Choix de projet et plan de projet

| Élément demandé | Où le trouver |
| :--- | :--- |
| **Description du problème choisi et de la fonction du prototype** | [Section 1](#1-problème-choisi-et-fonction-du-prototype) |
| **Diagramme :** | [`docs/diagramme_fonctionnel.png`](docs/diagramme_fonctionnel.png) |
| **Liste préliminaire des composants** | [Section 4](#4-liste-préliminaire-du-matériel) |
| **Attribution préliminaire des broches** | [Section 6](#6-branchements-et-numéros-de-broches-attribution-préliminaire) |
| **Répartition initiale du travail** | [Section 7](#7-répartition-initiale-du-travail) |

---

## 1. Problème choisi et fonction du prototype

### Problème
Dans les entrepôts et les usines, des robots mobiles suivent des lignes tracées au sol pour transporter du matériel. Ces robots doivent :
- aller le plus vite possible sans quitter leur trajet ;
- s'arrêter d'eux-mêmes si quelque chose bloque le passage ;
- signaler clairement leur état aux personnes autour, par exemple quand un obstacle les bloque ou quand ils ont perdu leur trajet.

### Fonction du prototype
Le prototype est un robot suiveur de ligne rapide, à l'échelle réduite. Il :
- lit en continu 5 capteurs infrarouges pour savoir où se trouve la ligne ;
- corrige la vitesse de ses deux roues pour rester centré sur la ligne ;
- s'arrête devant un obstacle détecté par un capteur ultrason, puis repart quand la voie est libre ;
- signale s'il a perdu la ligne, au lieu de continuer au hasard.

Une personne peut démarrer et arrêter le robot avec un bouton et régler sa vitesse avec un potentiomètre, sans modifier le code. L'état du robot est affiché par une LED RGB et une matrice de DEL 8x8.

---

## 2. Diagramme fonctionnel

> **Fonctionnement :**
> - Les entrées (à gauche) sont lues et filtrées par le Nano ESP32.
> - La position de la ligne sert à calculer l'écart de vitesse entre la roue gauche et la roue droite.
> - La machine à états décide du mode selon la distance de l'obstacle, la présence de la ligne et les appuis sur le bouton.
> - Les sorties (à droite) dépendent du mode et des mesures : les moteurs bougent, la LED RGB indique l'état et la matrice 8x8 affiche la vitesse choisie (en attente), la direction (en suivi) ou un symbole d'état.

---

## 3. Correspondance avec le cahier des charges

| Exigence de l'énoncé | Réalisation |
| :--- | :--- |
| **Capteur à sortie analogique** | Potentiomètre (vitesse de base), lu par l'ADC — à faire valider par l'enseignant |
| **Capteur à sortie numérique** | 5 capteurs de ligne Keyestudio + capteur ultrason HC-SR04 |
| **Sortie analogique / PWM** | 2 moteurs TT commandés en PWM par le TB6612FNG |
| **Sortie numérique (marche/arrêt)** | LED RGB d'état (chaque couleur allumée ou éteinte) |
| **Composant nouveau** | Matrice de DEL 8x8 Keyestudio (puce HT16K33, bus I2C) |
| **Au moins 2 modes** | VÉRIFICATION, PRÊT, ATTENTE, REFUS, SUIVI, RECHERCHE, LIGNE PERDUE, SOULEVÉ, OBSTACLE, ERREUR (`interfaces.py`) |
| **Interaction locale** | Bouton (démarrer / arrêter) + potentiomètre (vitesse de base) |
| **Rétroaction perceptible** | Mouvement + lumière (LED RGB et matrice 8x8) |
| **Fonctionnement autonome** | Démarre seul à la mise sous tension (`main.py`) |

---

## 4. Liste préliminaire du matériel

| Qté | Composant | Rôle |
| :-: | :--- | :--- |
| 1 | Arduino Nano ESP32 (ABX00083) | Microcontrôleur |
| 1 | Pilote moteurs TB6612FNG | Commande des 2 moteurs |
| 2 | Moteurs TT jaunes + roues 65 mm | Propulsion |
| 1 | Roue folle à bille | Appui arrière |
| 5 | Capteurs de suivi de ligne Keyestudio | Détection de la ligne |
| 1 | Capteur ultrason HC-SR04 (alimenté en 3,3 V) | Détection d'obstacle |
| 1 | Matrice de DEL 8x8 Keyestudio (HT16K33, I2C) | Affichage de la direction et du mode |
| 1 | Module LED RGB Keyestudio (résistances intégrées) | État du robot |
| 1 | Module bouton Keyestudio | Démarrer / arrêter |
| 1 | Module potentiomètre Keyestudio 10 kΩ | Réglage de la vitesse |
| 1 | Batterie externe USB 5 V (power bank) | Alimentation |
| 1 | Châssis imprimé en 3D (voir `cad/`) | Structure |
| 1 | Mini breadboard + fils Dupont | Raccordement |
---

## 5. Schéma de câblage

* Image : [`docs/schema_cablage.png`](docs/schema_cablage.png) — version vectorielle : `docs/schema_cablage.svg`
* Le plan électrique détaillé (calculs, justification des raccordements, sécurité) se trouve dans [`docs/PLAN_ELECTRIQUE.md`](docs/PLAN_ELECTRIQUE.md).

### Alimentation
- Batterie externe USB (5 V) branchée dans le port USB du Nano ESP32.
- `VBUS` (5 V) du Nano, puis `VM` du TB6612FNG (moteurs).
- `3V3` du Nano, puis rail 3V3 : capteurs de ligne, HC-SR04, matrice 8x8, modules potentiomètre, bouton et LED RGB, `VCC` et `STBY` du TB6612.
- Toutes les masses sont communes.

---

## 6. Branchements et numéros de broches (attribution préliminaire)

> ℹ️ *En MicroPython, on utilise le numéro GPIO (colonne GPIO), pas le nom de la broche Arduino.*

| Broche Nano | GPIO | Raccordée à | Type |
| :--- | :-: | :--- | :--- |
| **A0** | 1 | Capteur de ligne S1 (extrême gauche) | Entrée numérique |
| **A1** | 2 | Capteur de ligne S2 | Entrée numérique |
| **A2** | 3 | Capteur de ligne S3 (centre) | Entrée numérique |
| **A3** | 4 | Capteur de ligne S4 | Entrée numérique |
| **A4** | 11 | Capteur de ligne S5 (extrême droite) | Entrée numérique |
| **A5** | 12 | Matrice 8x8 — SDA | I2C |
| **A6** | 13 | Potentiomètre 10 kΩ (curseur) | Entrée analogique (ADC) |
| **A7** | 14 | LED RGB — vert | Sortie numérique |
| **D1** | 43 | LED RGB — rouge (D13 est endommagée sur notre carte) | Sortie numérique |
| **D2** | 5 | Bouton de mode | Entrée numérique, pull-up interne |
| **D3** | 6 | TB6612 PWMA (vitesse moteur gauche) | Sortie PWM |
| **D4** | 7 | TB6612 AIN1 | Sortie numérique |
| **D5** | 8 | TB6612 AIN2 | Sortie numérique |
| **D6** | 9 | LED RGB — bleu | Sortie numérique |
| **D7** | 10 | TB6612 BIN1 | Sortie numérique |
| **D8** | 17 | TB6612 BIN2 | Sortie numérique |
| **D9** | 18 | TB6612 PWMB (vitesse moteur droit) | Sortie PWM |
| **D10** | 21 | HC-SR04 TRIG | Sortie numérique |
| **D11** | 38 | HC-SR04 ECHO | Entrée numérique |
| **D12** | 47 | Matrice 8x8 — SCL | I2C |
| **VBUS** | — | VM du TB6612 (5 V de la batterie externe) | Alimentation |
| **3V3** | — | Rail 3V3 | Alimentation |
| **GND** | — | Rail GND commun | Masse |

La broche `STBY` du TB6612 est reliée en permanence au rail 3V3, ce qui laisse le pilote toujours actif.
Le module LED RGB est à anode commune : une couleur s'allume quand sa broche est à 0. Détails : [`docs/PLAN_ELECTRIQUE.md`](docs/PLAN_ELECTRIQUE.md).

---

## 7. Répartition initiale du travail

Le travail est partagé en deux volets. Chaque membre fait ses propres commits pour la partie dont il est responsable, et les deux membres doivent comprendre l'ensemble du projet.

| Volet | Responsable | Tâches |
| :--- | :--- | :--- |
| **Matériel et mouvement** | David | Câblage et alimentation (batterie externe USB, rail 3V3), châssis imprimé en 3D, classe Moteurs (TB6612FNG, PWM), lecture et calibration des 5 capteurs de ligne, algorithme de suivi (position pondérée, PID, balayage quand la ligne est perdue). |
| **Interaction, sécurité et rétroaction** | Michael | HC-SR04 (distance, obstacle), potentiomètre et bouton (anti-rebond), LED RGB et matrice 8x8 (HT16K33), machine à états et gestion des erreurs. |
| **Commun** | Les deux | Programmes de test dans `test/`, intégration dans `main.py`, `README`, vidéo de secours, journal de contribution. |

> *Mise à jour : la batterie 2S (interrupteur, mesure de tension), la barre WS2812B et l'écran OLED prévus au départ ont été abandonnés au profit de la batterie externe USB et de la matrice 8x8.*


---

## 8. Installation et exécution

### Prérequis
- Firmware MicroPython pour Arduino Nano ESP32 installé sur la carte (disponible via *Arduino Lab for MicroPython* ou [micropython.org](https://micropython.org)).
- [`mpremote`](https://docs.micropython.org/en/latest/reference/mpremote.html) (ou l'extension Pymakr de VS Code) pour copier les fichiers sur la carte.

### Étapes
1. Cloner le dépôt :
   ```bash
   git clone https://github.com/MichMV-2591398/ProjetPlateforme.git
   cd ProjetPlateforme
   ```
2. Brancher le Nano ESP32 en USB (fermer Pymakr ou tout autre programme qui utilise le port série).
3. Copier les fichiers sur la carte, puis la redémarrer :
   ```bash
   mpremote connect /dev/ttyACM0 fs cp boot.py config.py interfaces.py main.py materiel.py pins.py robot.py suivi_ligne.py : + reset
   ```
4. Au démarrage, `main.py` s'exécute seul : vérification (LED verte si tout est beau), puis attente (LED orange).
   Choisir la vitesse au potentiomètre (affichée sur la matrice) et appuyer sur le bouton pour partir.
5. Pour voir l'état du robot dans la console : `mpremote connect /dev/ttyACM0 repl`. Les réglages (vitesses, PID, seuils) se changent dans `config.py`.

Les programmes de `test/` vérifient chaque pièce séparément : les copier et les lancer un à un, par exemple `mpremote connect /dev/ttyACM0 run test/test_line_sensors.py`.
