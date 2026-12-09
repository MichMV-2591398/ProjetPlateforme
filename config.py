# config.py — Toutes les constantes du robot (broches, seuils, vitesses).
# Pour ajuster le comportement, on modifie seulement ce fichier.

from pins import Pins

# ---------------- Capteurs de ligne (de gauche à droite) ----------------
LINE_PINS = (Pins.A0, Pins.A1, Pins.A2, Pins.A3, Pins.A4)
LINE_BLACK = 1                   # valeur lue quand le capteur est au-dessus de la ligne noire
LINE_WEIGHTS = (-2, -1, 0, 1, 2) # poids de chaque capteur pour calculer la position
ALL_BLACK_MS = 300               # 5 capteurs « noirs » plus longtemps que ça = robot soulevé

# ---------------- Moteurs (TB6612FNG, STBY relié au 3V3) ----------------
PWMA, AIN1, AIN2 = Pins.D3, Pins.D4, Pins.D5   # moteur gauche
PWMB, BIN1, BIN2 = Pins.D9, Pins.D7, Pins.D8   # moteur droit
PWM_FREQ = 1000                  # Hz
INVERT_LEFT = False              # testé le 2026-12-09 : True faisait reculer la roue gauche
INVERT_RIGHT = False             # le moteur droit tournait déjà dans le bon sens
MAX_RAMP = 8                     # variation max de vitesse (%) par mise à jour : évite les chutes de tension
MOTORS_PERIOD_MS = 10

# ---------------- Capteur ultrason HC-SR04 ----------------
TRIG, ECHO = Pins.D10, Pins.D11
ULTRASONIC_PERIOD_MS = 60        # le HC-SR04 a besoin d'environ 60 ms entre deux mesures
ECHO_TIMEOUT_US = 5000           # environ 85 cm : au-delà, la voie est considérée libre
OBSTACLE_DIST_CM = 15            # on s'arrête sous cette distance
CLEAR_DIST_CM = 22               # on repart au-dessus de cette distance (hystérésis)
RESUME_DELAY_MS = 300            # la voie doit rester libre ce temps avant de repartir
MAX_ULTRASONIC_FAILURES = 10     # mesures sans aucun écho d'affilée = capteur débranché
REQUIRE_ULTRASONIC = True        # False : le robot roule même si le HC-SR04 ne répond pas

# ---------------- Alimentation ----------------
# Batterie externe USB (5 V) branchée dans le port USB du Nano : VBUS -> VM du TB6612.
# Plus de batterie 2S ni de diviseur de tension à mesurer.

# ---------------- Potentiomètre (vitesse) ----------------
POT_PIN = Pins.A6
MIN_SPEED = 25                   # % ; en dessous, les moteurs TT calent
MAX_SPEED = 100
POT_DEAD_ZONE = 3                # % ; ignore les petites variations du potentiomètre

# ---------------- Bouton ----------------
BUTTON_PIN = Pins.D2
DEBOUNCE_MS = 50
LONG_PRESS_MS = 1500

# ---------------- Module LED RGB (anode commune, V -> 3V3) ----------------
LED_R, LED_G, LED_B = Pins.D1, Pins.A7, Pins.D6   # D13 est endommagée sur notre carte
LED_COMMON_ANODE = True          # une couleur s'allume quand sa broche est à 0

# ---------------- Matrice de DEL 8x8 Keyestudio (HT16K33, I2C) ----------------
I2C_SDA, I2C_SCL = Pins.A5, Pins.D12
MATRIX_ADDR = 0x70               # interrupteurs d'adresse A0-A2 à 0
MATRIX_BRIGHTNESS = 5            # 0 à 15
MATRIX_ROTATE_180 = True         # matrice montée tête en bas sur la console

# ---------------- Suivi de ligne ----------------
KP = 15                          # correction (%) par unité de position (-2 à +2) ; 22 faisait zigzaguer
KI = 5                           # corrige une dérive qui dure (0 = désactivé) ; monter doucement
KD = 0                           # 0.5 donnait des à-coups de 25 % : capteurs tout-ou-rien, la dérivée ne fait que des pics
INTEGRAL_MAX = 2                 # limite du terme I (unités x s) : KI x 2 = 10 % de correction max
PID_PERIOD_MS = 20               # période de calcul du PID
GAP_MS = 400                     # ligne entre deux capteurs : on garde la dernière correction ce temps
SEARCH_SPEED = 35                # % des roues pendant le balayage (pivot sur place)
SWEEP_MS = 300                   # premier pivot du balayage ; ensuite 2 x SWEEP_MS de chaque côté
LINE_LOST_MS = 2000              # temps total de recherche avant de déclarer la ligne perdue (arrêt)

# ---------------- Machine à états ----------------
STARTUP_CHECK_MS = 700           # vérification au démarrage (le HC-SR04 fait une dizaine de mesures)
READY_MS = 1500                  # durée du vert « tout est beau » avant l'attente
REFUSED_SIGNAL_MS = 1000         # durée du rouge quand on appuie avec la vitesse à 0 %
LOOP_MS = 5                      # pause de la boucle principale

# ---------------- Affichage et débogage ----------------
DISPLAY_PERIOD_MS = 50
DEBUG_PERIOD_MS = 500
PRINT_LINE_CHANGES = True        # affiche les 5 capteurs dès que l'un d'eux change d'état
                                 # (mettre False si la console ralentit trop le suivi)
