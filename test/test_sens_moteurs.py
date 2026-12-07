# test_sens_moteurs.py — Vérifie le sens des roues avec les MÊMES réglages que main.py
# (config.py : broches, INVERT_LEFT, INVERT_RIGHT), sans le suivi de ligne.
#
# Avant de lancer : copier config.py, pins.py, interfaces.py et materiel.py sur la carte.
# SURÉLEVER LE ROBOT : les roues doivent tourner dans le vide.
#
# À chaque étape, noter si la roue indiquée tourne VERS L'AVANT du robot
# (le côté du HC-SR04 et des capteurs de ligne).
# Ctrl+C pour arrêter.

from time import ticks_ms, ticks_diff, sleep_ms

import config as cfg
from materiel import TB6612Drive

SPEED = 50          # %
STEP_MS = 3000

drive = TB6612Drive((cfg.PWMA, cfg.AIN1, cfg.AIN2), (cfg.PWMB, cfg.BIN1, cfg.BIN2),
                    cfg.PWM_FREQ, cfg.INVERT_LEFT, cfg.INVERT_RIGHT,
                    cfg.MAX_RAMP, cfg.MOTORS_PERIOD_MS)


def run(left, right, label):
    print(label)
    drive.set_speeds(left, right)
    t0 = ticks_ms()
    while ticks_diff(ticks_ms(), t0) < STEP_MS:
        drive.update(ticks_ms())
        sleep_ms(5)
    drive.stop()
    sleep_ms(1500)


print("INVERT_LEFT = {}, INVERT_RIGHT = {}".format(cfg.INVERT_LEFT, cfg.INVERT_RIGHT))
print("Robot surélevé ? Début dans 2 s...")
sleep_ms(2000)
try:
    run(SPEED, 0, "1) Seulement la roue GAUCHE devrait tourner, vers l'AVANT")
    run(0, SPEED, "2) Seulement la roue DROITE devrait tourner, vers l'AVANT")
    run(SPEED, SPEED, "3) Les DEUX roues devraient tourner vers l'AVANT")
    print()
    print("Résultat :")
    print(" - Étape 1 : c'est la roue droite qui tourne -> moteurs gauche/droite échangés.")
    print(" - Une roue tourne vers l'arrière -> changer son INVERT_... dans config.py.")
    print(" - Les 3 étapes sont bonnes -> config.py est correct.")
finally:
    drive.stop()
    print("Moteurs arrêtés")
