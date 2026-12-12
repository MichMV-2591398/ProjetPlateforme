# Plan électrique — Fast line tracker (à jour au 12 décembre 2026)

Plateforme : **Arduino Nano ESP32 (ABX00083)**, MicroPython. Le code utilise les **numéros GPIO**.
Schéma : `docs/schema_cablage.svg` (image : `docs/schema_cablage.png`) — à jour pour la batterie externe, la matrice 8x8 et le module LED RGB.

## Alimentation
- **Batterie externe USB (5 V)** branchée dans le port USB du Nano.
- **VBUS (5 V) → VM du TB6612** : alimentation des moteurs.
- **3V3 du Nano → rail 3V3** de la breadboard : capteurs de ligne, HC-SR04, matrice 8x8, modules potentiomètre, bouton et LED RGB, VCC et STBY du TB6612.
- **Toutes les masses sont communes** (rail GND).
- Plus de batterie 2S, d'interrupteur, de diviseur de batterie ni de buck.

## Attribution des broches

| Broche Nano | GPIO | Raccordée à | Type |
|---|---|---|---|
| A0 | 1 | Capteur de ligne S1 (gauche) | Entrée numérique |
| A1 | 2 | Capteur de ligne S2 | Entrée numérique |
| A2 | 3 | Capteur de ligne S3 (centre) | Entrée numérique |
| A3 | 4 | Capteur de ligne S4 | Entrée numérique |
| A4 | 11 | Capteur de ligne S5 (droite) | Entrée numérique |
| A5 | 12 | Matrice 8x8 — SDA (I2C) | I2C |
| A6 | 13 | Module potentiomètre — S — vitesse | Entrée analogique (ADC) |
| A7 | 14 | Module LED RGB — G (vert) | Sortie numérique |
| D1 | 43 | Module LED RGB — R (rouge) — **D13 ne fonctionne pas sur notre carte** | Sortie numérique |
| D2 | 5 | Module bouton — S | Entrée numérique |
| D3 | 6 | TB6612 PWMA (moteur gauche) | PWM |
| D4 | 7 | TB6612 AIN1 | Sortie numérique |
| D5 | 8 | TB6612 AIN2 | Sortie numérique |
| D6 | 9 | Module LED RGB — B (bleu) | Sortie numérique |
| D7 | 10 | TB6612 BIN1 | Sortie numérique |
| D8 | 17 | TB6612 BIN2 | Sortie numérique |
| D9 | 18 | TB6612 PWMB (moteur droit) | PWM |
| D10 | 21 | HC-SR04 TRIG | Sortie numérique |
| D11 | 38 | HC-SR04 ECHO | Entrée numérique |
| D12 | 47 | Matrice 8x8 — SCL (I2C) | I2C |
| VBUS | — | VM du TB6612 | Alimentation 5 V |
| 3V3 | — | Rail 3V3 | Alimentation |
| GND | — | Rail GND commun | Masse |

Moteurs : gauche sur AO1/AO2, droit sur BO1/BO2. STBY du TB6612 relié en permanence au 3V3.
Broche libre : D0 (GPIO44). D13 (GPIO48) : à éviter (endommagée).

## Modules Keyestudio (30 novembre 2026)
Montés sur la console arrière (voir `cad/ASSEMBLAGE.md`). Toujours alimentés en **3V3**, jamais en 5 V (leur sortie arrive sur une broche de l'ESP32).

| Module | Broches | Raccordement | À vérifier |
|---|---|---|---|
| Potentiomètre | S, V, G | S → A6, V → 3V3, G → GND | Rien : même branchement qu'avant |
| Bouton | S, V, G | S → D2, V → 3V3, G → GND | Le module a sa propre résistance (R1). Avec `test/test_button.py`, vérifier si S vaut **1 ou 0 quand on appuie** ; le code supposait jusqu'ici 0 (bouton vers GND + pull-up interne) |
| LED RGB | G, R, B, V | R → D1, G → A7, B → D6, V → 3V3 | Les résistances sont **sur le module** (plus de résistances externes). Module à **anode commune** (confirmé avec `test/test_rgb_led.py`) : une couleur s'allume quand sa broche est à **0**. `main.py` et les tests en tiennent compte |

## Composants et remarques
- **Matrice de DEL 8x8 Keyestudio (HT16K33)** — composant nouveau, I2C adresse 0x70 (interrupteurs A0-A2 à 0). Keyestudio indique 4,5-5,5 V : essayer 3V3 d'abord ; sinon VCC sur VBUS.
- **HC-SR04** en 3,3 V : fonctionne (le robot exige qu'il réponde au démarrage, `REQUIRE_ULTRASONIC = True`). S'il cessait de répondre, passer en 5 V : VCC → VBUS et **diviseur 1 kΩ / 2 kΩ obligatoire sur ECHO** (ECHO → 1 kΩ → D11 → 2 kΩ → GND).
- **Potentiomètre** : seul capteur analogique depuis le passage à la batterie externe — **à faire valider par l'enseignant**.
- **Découplage recommandé** : 470 µF entre VM et GND du TB6612, 0,1 µF sur les bornes de chaque moteur. Facultatif : à ajouter si le Nano redémarre quand les moteurs démarrent ou changent de sens.

## Calculs
- Diviseur ECHO (si HC-SR04 en 5 V) : 5 V × 2/3 ≈ 3,3 V.
- HC-SR04 : distance (cm) = durée de l'écho (µs) × 0,0343 / 2.

## Sécurité électrique
- Ne jamais brancher un 5 V sur une broche GPIO (l'ESP32 est en 3,3 V).
- Toujours une résistance en série avec une DEL (le module LED RGB les a déjà).
- Isoler les bornes des moteurs (court-circuit possible du canal B du TB6612).
- Tester chaque composant seul avec les programmes de `test/`.
