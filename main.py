# main.py — Fast line tracker : suit la ligne avec les 5 capteurs Keyestudio.
#
# Organisation (principe d'inversion des dépendances) :
#   interfaces.py  : abstractions (capteurs de ligne, moteurs, distance, vitesse, bouton, LED, afficheur)
#   suivi_ligne.py : algorithme de suivi, ne dépend d'aucun matériel
#   robot.py       : machine à états, ne dépend que des abstractions
#   materiel.py    : pièces réelles qui implémentent les abstractions
#   main.py        : seul endroit qui crée les pièces réelles et les donne au robot
#   config.py      : broches et réglages
#
# Utilisation :
#   - Démarrage : vérification, puis LED verte si tout est beau (rouge si le HC-SR04 ne répond pas).
#   - ATTENTE (orange) : la matrice affiche la vitesse choisie au potentiomètre (0 à 100 %).
#   - Bouton : le robot part et suit la ligne (bleu). Nouvel appui : retour en attente.
#   - Rouge : obstacle (repart quand la voie est libre), ligne perdue (repart si on le
#     replace sur la ligne), robot soulevé, ou capteur en panne (bouton = nouvel essai).
# Ctrl+C pour arrêter.

from time import ticks_ms, ticks_diff, sleep_ms

import config as cfg
from materiel import (KeyestudioLineSensors, TB6612Drive, HCSR04, Potentiometer, Button,
                      RgbStatusLed, Ht16k33Matrix)
from suivi_ligne import LineFollower
from robot import Robot


def build_robot(now):
    """Point de composition : crée les pièces réelles et les injecte dans le robot."""
    return Robot(
        line_sensors=KeyestudioLineSensors(cfg.LINE_PINS, cfg.LINE_BLACK),
        drive=TB6612Drive((cfg.PWMA, cfg.AIN1, cfg.AIN2), (cfg.PWMB, cfg.BIN1, cfg.BIN2),
                          cfg.PWM_FREQ, cfg.INVERT_LEFT, cfg.INVERT_RIGHT,
                          cfg.MAX_RAMP, cfg.MOTORS_PERIOD_MS),
        distance_sensor=HCSR04(cfg.TRIG, cfg.ECHO, cfg.ULTRASONIC_PERIOD_MS,
                               cfg.ECHO_TIMEOUT_US, cfg.MAX_ULTRASONIC_FAILURES),
        speed_input=Potentiometer(cfg.POT_PIN),
        button=Button(cfg.BUTTON_PIN, cfg.DEBOUNCE_MS),
        indicator=RgbStatusLed(cfg.LED_R, cfg.LED_G, cfg.LED_B, cfg.LED_COMMON_ANODE),
        display=Ht16k33Matrix(cfg.I2C_SDA, cfg.I2C_SCL, cfg.MATRIX_ADDR,
                              cfg.MATRIX_BRIGHTNESS, cfg.MATRIX_ROTATE_180),
        follower=LineFollower(cfg.LINE_WEIGHTS, cfg.KP, cfg.KI, cfg.KD, cfg.INTEGRAL_MAX,
                              cfg.PID_PERIOD_MS, cfg.SEARCH_SPEED, cfg.GAP_MS,
                              cfg.SWEEP_MS, cfg.LINE_LOST_MS, cfg.ALL_BLACK_MS),
        settings=cfg,
        now=now,
    )


def main():
    robot = build_robot(ticks_ms())
    print("Fast line tracker : vérification... (Ctrl+C pour arrêter)")
    t_debug = ticks_ms()
    last_line = None
    try:
        while True:
            now = ticks_ms()
            robot.update(now)
            if cfg.PRINT_LINE_CHANGES and robot.line != last_line:
                last_line = robot.line
                print("capteurs :", robot.describe_line())
            if ticks_diff(now, t_debug) >= cfg.DEBUG_PERIOD_MS:
                t_debug = now
                print(robot.describe())
            sleep_ms(cfg.LOOP_MS)
    except KeyboardInterrupt:
        print("Arrêt demandé")
    finally:
        robot.shutdown()
        print("Moteurs arrêtés")


main()
