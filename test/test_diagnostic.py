# test_diagnostic.py — Teste toutes les pièces, une à la fois puis ensemble, avec les
# mêmes classes et les mêmes broches que main.py (materiel.py + config.py).
# But : trouver pourquoi les moteurs ne tournent plus quand tout est branché.
#
# Avant de lancer : copier config.py, pins.py, interfaces.py et materiel.py sur la carte.
# SURÉLEVER LE ROBOT : les roues doivent tourner dans le vide.
#
# Déroulement (environ 1 min 30) :
#   Partie 1 — chaque pièce seule : rapport OK / PROBLÈME dans la console.
#              (passer la ligne noire sous les capteurs, tourner le potentiomètre,
#               appuyer sur le bouton quand c'est demandé)
#   Partie 2 — moteurs, avec de plus en plus de pièces actives en même temps.
#              Regarder les roues à chaque étape : la matrice affiche le numéro de l'étape.
#   Partie 3 — résumé, et ce que main.py ferait avec ces mesures.
#
# Chaque étape est écrite dans diag_log.txt AVANT de commencer. Si le Nano redémarre
# (chute de tension au démarrage des moteurs), relancer ce test : il affiche la dernière
# étape commencée, donc celle qui a fait redémarrer la carte.
# Le test marche aussi sans ordinateur (batterie externe) : relancer ensuite avec
# l'ordinateur branché pour lire diag_log.txt.
# Ctrl+C pour arrêter.

import os
import machine
from time import ticks_ms, ticks_diff, sleep_ms

import config as cfg
from materiel import (KeyestudioLineSensors, TB6612Drive, HCSR04, Potentiometer, Button,
                      RgbStatusLed, Ht16k33Matrix, DIGITS)
from interfaces import FOLLOWING

LOG_FILE = "diag_log.txt"
MOTOR_STEP_MS = 3000
problems = []           # problèmes trouvés, affichés dans le résumé


# ---------- Journal (survit à un redémarrage) ----------
def log(text):
    with open(LOG_FILE, "a") as f:
        f.write(text + "\n")


def check_previous_run():
    try:
        with open(LOG_FILE) as f:
            lines = [l.strip() for l in f if l.strip()]
    except OSError:
        return
    if not lines:
        return
    last = lines[-1]
    print("Dernière ligne du test précédent :", last)
    if last.startswith("DEBUT"):
        print("!!! Le test précédent s'est arrêté PENDANT cette étape : la carte a")
        print("!!! probablement redémarré (chute de tension). Voir l'étape ci-dessus.")
    print()


def report(ok, name, detail=""):
    print("  [{}] {} {}".format("OK" if ok else "PROBLÈME", name, detail))
    if not ok:
        problems.append(name + " " + detail)


def step_number(n):
    """Numéro d'étape (0 à 9) en gros sur la matrice."""
    rows = [0] * 8
    for r in range(5):
        rows[r + 1] = DIGITS[n % 10][r] << 2
    display._draw(rows)


# ---------- Démarrage ----------
check_previous_run()
causes = {machine.PWRON_RESET: "mise sous tension (ou chute de tension)",
          machine.HARD_RESET: "bouton reset", machine.WDT_RESET: "chien de garde",
          machine.SOFT_RESET: "redémarrage logiciel"}
print("Cause du dernier démarrage :", causes.get(machine.reset_cause(), machine.reset_cause()))
try:
    os.remove(LOG_FILE)
except OSError:
    pass
log("DEMARRAGE")

# Les moteurs sont créés en premier : broches à 0, donc roues arrêtées pendant la partie 1
drive = TB6612Drive((cfg.PWMA, cfg.AIN1, cfg.AIN2), (cfg.PWMB, cfg.BIN1, cfg.BIN2),
                    cfg.PWM_FREQ, cfg.INVERT_LEFT, cfg.INVERT_RIGHT,
                    cfg.MAX_RAMP, cfg.MOTORS_PERIOD_MS)
line = KeyestudioLineSensors(cfg.LINE_PINS, cfg.LINE_BLACK)
ultrasonic = HCSR04(cfg.TRIG, cfg.ECHO, cfg.ULTRASONIC_PERIOD_MS,
                    cfg.ECHO_TIMEOUT_US, cfg.MAX_ULTRASONIC_FAILURES)
pot = Potentiometer(cfg.POT_PIN)
button = Button(cfg.BUTTON_PIN, cfg.DEBOUNCE_MS)
led = RgbStatusLed(cfg.LED_R, cfg.LED_G, cfg.LED_B, cfg.LED_COMMON_ANODE)
display = Ht16k33Matrix(cfg.I2C_SDA, cfg.I2C_SCL, cfg.MATRIX_ADDR,
                        cfg.MATRIX_BRIGHTNESS, cfg.MATRIX_ROTATE_180)


def measure_ultrasonic(duration_ms, during=None):
    """Mesures du HC-SR04 pendant duration_ms. Renvoie (nb mesures, nb sans écho, distance min)."""
    count = fails = 0
    d_min = None
    t0 = ticks_ms()
    while ticks_diff(ticks_ms(), t0) < duration_ms:
        now = ticks_ms()
        before = ultrasonic._last
        ultrasonic.update(now)
        if ultrasonic._last != before:          # une nouvelle mesure vient d'être faite
            count += 1
            if ultrasonic._failures:
                fails += 1
            d = ultrasonic.distance_cm()
            if d is not None and (d_min is None or d < d_min):
                d_min = d
        if during:
            during(now)
        sleep_ms(cfg.LOOP_MS)
    return count, fails, d_min


try:
    # ================= Partie 1 : chaque pièce seule =================
    print("=== PARTIE 1 : chaque pièce seule ===")

    # --- Matrice 8x8 ---
    log("DEBUT 1a matrice")
    matrix_ok = display._i2c is not None
    report(matrix_ok, "Matrice 8x8", "" if matrix_ok else
           "introuvable à {} (SDA A5, SCL D12, VCC, GND)".format(hex(cfg.MATRIX_ADDR)))
    if matrix_ok:
        display._draw([0xFF] * 8)
        print("  -> la matrice doit être entièrement allumée")
        sleep_ms(1000)
        display.clear()

    # --- LED RGB ---
    log("DEBUT 1b led")
    print("  LED RGB : rouge, vert, bleu (vérifier à l'oeil)")
    for color in ("red", "green", "blue"):
        led._set(color)
        sleep_ms(600)
    led.off()

    # --- Capteurs de ligne ---
    log("DEBUT 1c capteurs de ligne")
    print("  Capteurs de ligne : passe la ligne noire sous CHAQUE capteur (5 s)...")
    seen = [set() for _ in cfg.LINE_PINS]
    t0 = t_print = ticks_ms()
    while ticks_diff(ticks_ms(), t0) < 5000:
        states = line.read()
        for i, s in enumerate(states):
            seen[i].add(s)
        if ticks_diff(ticks_ms(), t_print) >= 300:
            t_print = ticks_ms()
            print("    capteurs =", "".join(str(s) for s in states))
        sleep_ms(20)
    rest = line.read()
    for i, values in enumerate(seen):
        report(len(values) == 2, "Capteur de ligne S{}".format(i + 1),
               "" if len(values) == 2 else "n'a jamais changé (toujours {})".format(min(values)))

    # --- Potentiomètre ---
    log("DEBUT 1d potentiometre")
    print("  Potentiomètre : tourne-le d'un bout à l'autre (4 s)...")
    p_min, p_max = 100, 0
    t0 = ticks_ms()
    while ticks_diff(ticks_ms(), t0) < 4000:
        p = pot.percent()
        p_min, p_max = min(p_min, p), max(p_max, p)
        sleep_ms(20)
    report(p_max - p_min >= 50, "Potentiomètre", "min={}% max={}%".format(p_min, p_max))
    print("    -> remets-le vers 50 % pour la suite")
    sleep_ms(2000)
    pot_now = pot.percent()

    # --- Bouton ---
    log("DEBUT 1e bouton")
    if button._pin.value() == 0:
        report(False, "Bouton", "lu comme appuyé au repos (vérifier D2 et GND)")
    else:
        print("  Bouton : appuie dessus (5 s)...")
        pressed = False
        t0 = ticks_ms()
        while not pressed and ticks_diff(ticks_ms(), t0) < 5000:
            pressed = button.was_pressed(ticks_ms())
            sleep_ms(5)
        report(pressed, "Bouton", "" if pressed else "aucun appui détecté")

    # --- HC-SR04 ---
    log("DEBUT 1f ultrason")
    print("  HC-SR04 : rien devant le capteur (2 s)...")
    n, fails, d_min = measure_ultrasonic(2000)
    us_ok = fails < n
    report(us_ok, "HC-SR04", "{} mesures, {} sans écho, distance min = {}".format(
        n, fails, "--" if d_min is None else "{:.0f} cm".format(d_min)))
    us_false_obstacle = d_min is not None and d_min < cfg.OBSTACLE_DIST_CM
    if us_false_obstacle:
        report(False, "HC-SR04", "voit un obstacle à {:.0f} cm alors que la voie est libre".format(d_min))

    # ================= Partie 2 : moteurs + de plus en plus de pièces =================
    print()
    print("=== PARTIE 2 : moteurs (robot SURÉLEVÉ, regarde les roues) ===")
    sleep_ms(2000)

    def run_motors(number, label, left, right, during=None, ramp=True):
        print("Étape {} : {}".format(number, label))
        step_number(number)
        log("DEBUT 2.{} {}".format(number, label))
        if ramp:
            drive.set_speeds(left, right)
            n, fails, d_min = measure_ultrasonic(MOTOR_STEP_MS, lambda now: (
                during(now) if during else None, drive.update(now)))
        else:                                   # sans rampe : démarrage brusque (pire cas)
            for motor, speed in zip(drive._motors, (left, right)):
                motor.apply(speed)
            n, fails, d_min = measure_ultrasonic(MOTOR_STEP_MS, during)
        drive.stop()
        log("FIN 2.{}".format(number))
        print("    HC-SR04 pendant l'étape : {} mesures, {} sans écho, min = {}".format(
            n, fails, "--" if d_min is None else "{:.0f} cm".format(d_min)))
        sleep_ms(1000)
        return n, fails, d_min

    half = 60
    run_motors(1, "moteur GAUCHE seul, avant {}%".format(half), half, 0)
    run_motors(2, "moteur DROIT seul, avant {}%".format(half), 0, half)
    run_motors(3, "les deux à MIN_SPEED ({}%) : doivent tourner".format(cfg.MIN_SPEED),
               cfg.MIN_SPEED, cfg.MIN_SPEED)
    run_motors(4, "les deux avant {}%".format(half), half, half)

    # Charge maximale sur le 3V3 : matrice pleine luminosité + LED blanche
    def full_light(now):
        display._draw([0xFF] * 8)
        led._set("orange")
        led._pins[2].value(0 if cfg.LED_COMMON_ANODE else 1)    # + bleu = blanc
    if matrix_ok:
        display._i2c.writeto(cfg.MATRIX_ADDR, bytes((0xEF,)))  # luminosité 15
    run_motors(5, "les deux {}% + matrice et LED au maximum".format(half), half, half, full_light)
    if matrix_ok:
        display._i2c.writeto(cfg.MATRIX_ADDR, bytes((0xE0 | cfg.MATRIX_BRIGHTNESS,)))
    led.off()

    # Toutes les pièces actives comme dans main.py
    def like_main(now):
        states = line.read()
        pot.percent()
        led.show(FOLLOWING, now)
        active = sum(states)
        pos = sum(w for w, s in zip(cfg.LINE_WEIGHTS, states) if s) / active if active else 0
        display.show(FOLLOWING, 50, pos)
    _, main_fails, main_dmin = run_motors(6, "les deux {}% + toutes les pièces comme main.py".format(half),
                                          half, half, like_main)

    run_motors(7, "les deux à 100% (avec la rampe de main.py)", 100, 100, like_main)
    run_motors(8, "demi-tour à 100% (avec la rampe)", 100, -100, like_main)
    run_motors(9, "démarrage brusque à 100% SANS rampe (pire cas)", 100, 100, ramp=False)

    # ================= Partie 3 : résumé =================
    log("TERMINE")
    print()
    print("=== PARTIE 3 : résumé ===")
    print("Aucun redémarrage pendant les moteurs : l'alimentation tient le coup.")
    if problems:
        print("Problèmes trouvés :")
        for p in problems:
            print(" -", p)
    else:
        print("Toutes les pièces répondent.")

    print()
    print("Ce que main.py ferait avec ces mesures :")
    blocked = False
    if not us_ok or main_fails >= cfg.MAX_ULTRASONIC_FAILURES:
        blocked = True
        if cfg.REQUIRE_ULTRASONIC:
            print(" - HC-SR04 sans écho -> état ERREUR (rouge rapide) : les moteurs ne tournent JAMAIS.")
            print("   Pour rouler quand même : REQUIRE_ULTRASONIC = False dans config.py.")
    if us_false_obstacle or (main_dmin is not None and main_dmin < cfg.OBSTACLE_DIST_CM):
        blocked = True
        print(" - Le HC-SR04 voit un obstacle à moins de {} cm -> état OBSTACLE : moteurs arrêtés.".format(
            cfg.OBSTACLE_DIST_CM))
        print("   Vérifier que rien (fils, console, matrice) n'est devant le capteur.")
    if pot_now < cfg.POT_DEAD_ZONE:
        blocked = True
        print(" - Potentiomètre à {}% (sous {}%) -> appui refusé (rouge 1 s).".format(pot_now, cfg.POT_DEAD_ZONE))
    if sum(rest) == len(rest):
        print(" - Les 5 capteurs voient du noir -> état SOULEVÉ après {} ms : moteurs arrêtés.".format(
            cfg.ALL_BLACK_MS))
    elif sum(rest) == 0:
        print(" - Aucun capteur ne voit la ligne -> LIGNE PERDUE après {} ms : moteurs arrêtés.".format(
            cfg.LINE_LOST_MS))
    if not blocked:
        print(" - Rien ne bloque au démarrage.")
    print("RAPPEL : dans main.py les roues ne tournent QUE si un capteur voit la ligne.")
    print("  Roues dans le vide -> les 5 capteurs lisent « noir » -> SOULEVÉ, arrêt après 0,3 s.")
    print("  Sur une table blanche -> LIGNE PERDUE, arrêt après 0,4 s.")
    print("  Pour tester main.py : poser le robot SUR la piste, ligne sous le capteur du centre.")

except KeyboardInterrupt:
    log("ARRET Ctrl+C")
    print("Arrêt demandé")
finally:
    drive.stop()
    led.off()
    display.clear()
    print("Moteurs arrêtés")
