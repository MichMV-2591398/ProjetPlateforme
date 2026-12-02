# main.py — Programme de test de toutes les pièces du robot (selon docs/schema_cablage.svg).
#
# Fonctionnement :
#   - Démarrage : vérification des pièces. LED verte 2 s si tout est beau, rouge sinon.
#   - ATTENTE (LED orange) : moteurs arrêtés. La matrice affiche la vitesse de 0 à 100 %
#     selon la position du potentiomètre. 0 % = arrêt ; 1 à 100 % correspond à une puissance
#     réelle de 25 à 100 % (sous 25 % les moteurs TT calent).
#   - Appui sur le bouton -> MARCHE (LED bleue) : les deux moteurs roulent vers l'avant à
#     cette vitesse. Tourner le potentiomètre change la vitesse en direct.
#     Nouvel appui -> retour en ATTENTE.
#   - PROBLÈME (LED rouge clignotante) : obstacle à moins de 15 cm pendant la marche
#     (moteurs arrêtés, X sur la matrice) ou HC-SR04 qui ne répond pas.
#   - Capteur de ligne S3 : deux DEL s'allument en bas de la matrice quand il voit du noir.
#   - La console affiche toutes les mesures.
#
# Branchements (docs/schema_cablage.svg) :
#   Capteur de ligne S3 (centre) -> A2, V -> 3V3, G -> GND (seul capteur branché)
#   Potentiomètre : extrémités -> 3V3 et GND, milieu -> A6
#   Bouton : une patte -> D2, l'autre -> GND (pull-up interne)
#   HC-SR04 : VCC -> 3V3, GND -> GND, TRIG -> D10, ECHO -> D11
#   LED RGB : R -> 220 Ω -> D1, G -> 100 Ω -> A7, B -> 100 Ω -> D6
#   Matrice 8x8 I2C (HT16K33, 0x70) : SDA -> A5, SCL -> D12, VCC -> 3V3 (ou 5 V), GND -> GND
#   TB6612 : VM -> VBUS 5 V, VCC et STBY -> 3V3, GND commun
#            D3 -> PWMA, D4 -> AIN1, D5 -> AIN2 (moteur gauche sur AO1/AO2)
#            D9 -> PWMB, D7 -> BIN1, D8 -> BIN2 (moteur droit sur BO1/BO2)
# Ctrl+C pour arrêter.

from machine import Pin, PWM, ADC, I2C, time_pulse_us
from time import ticks_ms, ticks_diff, sleep_ms, sleep_us

# ---------- Broches (numéros GPIO) ----------
LINE_S3_PIN = 3                 # A2
POT_PIN = 13                    # A6
BUTTON_PIN = 5                  # D2
TRIG_PIN = 21                   # D10
ECHO_PIN = 38                   # D11
LED_R, LED_G, LED_B = 43, 14, 9 # D1, A7, D6
I2C_SDA, I2C_SCL = 12, 47       # A5, D12
PWMA, AIN1, AIN2 = 6, 7, 8      # D3, D4, D5
PWMB, BIN1, BIN2 = 18, 10, 17   # D9, D7, D8

# ---------- Réglages ----------
MIN_SPEED = 25                  # % : sous cette valeur les moteurs TT calent
POT_DEADZONE = 5                # % : potentiomètre sous cette valeur = vitesse 0

OBSTACLE_CM = 15                # arrêt sous cette distance
CLEAR_CM = 22                   # reprise au-dessus (hystérésis)
ULTRASONIC_PERIOD_MS = 60       # une mesure toutes les 60 ms
ECHO_TIMEOUT_US = 5000          # environ 85 cm : au-delà, la voie est libre
MAX_ECHO_FAILURES = 10          # mesures sans écho d'affilée = capteur débranché
CHECK_ULTRASONIC = True         # False pour ignorer un HC-SR04 qui ne répond pas

LED_COMMON_ANODE = True         # True : 1 éteint la couleur (voir test/test_rgb_led.py)
MATRIX_ADDR = 0x70
MATRIX_BRIGHTNESS = 5           # 0 à 15
MATRIX_ROTATE_180 = True        # matrice montée tête en bas (même réglage que test_matrix.py)
MATRIX_MIRROR = False           # True si les chiffres s'affichent en miroir

STARTUP_MS = 2000               # durée de la couleur de démarrage (vert ou rouge)
DEBOUNCE_MS = 50
PRINT_PERIOD_MS = 300


class Motor:
    def __init__(self, pwm_pin, in1_pin, in2_pin):
        self.pwm = PWM(Pin(pwm_pin), freq=1000, duty_u16=0)
        self.in1 = Pin(in1_pin, Pin.OUT, value=0)
        self.in2 = Pin(in2_pin, Pin.OUT, value=0)

    def set_speed(self, speed):
        """speed : -100 (arrière) à 100 (avant), 0 = arrêt"""
        speed = max(-100, min(100, int(speed)))
        self.in1.value(1 if speed > 0 else 0)
        self.in2.value(1 if speed < 0 else 0)
        self.pwm.duty_u16(abs(speed) * 65535 // 100)

    def stop(self):
        self.set_speed(0)


class Potentiometer:
    def __init__(self, pin):
        self.adc = ADC(Pin(pin), atten=ADC.ATTN_11DB)

    def percent(self):
        total = 0
        for _ in range(8):              # moyenne de 8 lectures : valeur plus stable
            total += self.adc.read_u16()
        return total // 8 * 100 // 65535


class Button:
    """Bouton vers GND avec pull-up interne : 1 au repos, 0 appuyé."""

    def __init__(self, pin):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.stable = 1
        self.change_start = ticks_ms()

    def pressed(self, now):
        """True une seule fois à chaque appui (anti-rebond)."""
        raw = self.pin.value()
        if raw == self.stable:
            self.change_start = now
            return False
        if ticks_diff(now, self.change_start) < DEBOUNCE_MS:
            return False
        self.stable = raw
        return raw == 0


class Ultrasonic:
    """HC-SR04 : une mesure toutes les ULTRASONIC_PERIOD_MS."""

    def __init__(self, trig_pin, echo_pin):
        self.trig = Pin(trig_pin, Pin.OUT, value=0)
        self.echo = Pin(echo_pin, Pin.IN)
        self.distance = None        # cm ; None = rien de proche
        self.failures = 0
        self.last_measure = ticks_ms()

    def measure(self):
        self.trig.value(1)
        sleep_us(10)
        self.trig.value(0)
        duration = time_pulse_us(self.echo, 1, ECHO_TIMEOUT_US)   # bloque 5 ms au plus
        if duration == -2:          # l'écho n'a jamais commencé : capteur débranché ?
            self.failures += 1
            self.distance = None
        elif duration == -1:        # écho trop long : rien de proche
            self.failures = 0
            self.distance = None
        else:
            self.failures = 0
            d = duration * 0.0343 / 2
            self.distance = d if 2 <= d <= 400 else None

    def update(self, now):
        if ticks_diff(now, self.last_measure) >= ULTRASONIC_PERIOD_MS:
            self.last_measure = now
            self.measure()

    def missing(self):
        return self.failures >= MAX_ECHO_FAILURES


class RgbLed:
    COLORS = {
        "off":    (0, 0, 0),
        "red":    (1, 0, 0),
        "green":  (0, 1, 0),
        "blue":   (0, 0, 1),
        "orange": (1, 1, 0),   # rouge + vert
    }

    def __init__(self, r_pin, g_pin, b_pin):
        off = 1 if LED_COMMON_ANODE else 0
        self.pins = (Pin(r_pin, Pin.OUT, value=off),
                     Pin(g_pin, Pin.OUT, value=off),
                     Pin(b_pin, Pin.OUT, value=off))

    def show(self, color, now=0, blink_ms=0):
        if blink_ms and (now // blink_ms) % 2:   # moitié « éteinte » du clignotement
            color = "off"
        for pin, on in zip(self.pins, self.COLORS[color]):
            pin.value(on ^ 1 if LED_COMMON_ANODE else on)


# Chiffres 3x5 (3 bits par ligne, bit 2 = colonne de gauche)
DIGITS = (
    (0b111, 0b101, 0b101, 0b101, 0b111),  # 0
    (0b010, 0b110, 0b010, 0b010, 0b111),  # 1
    (0b111, 0b001, 0b111, 0b100, 0b111),  # 2
    (0b111, 0b001, 0b111, 0b001, 0b111),  # 3
    (0b101, 0b101, 0b111, 0b001, 0b001),  # 4
    (0b111, 0b100, 0b111, 0b001, 0b111),  # 5
    (0b111, 0b100, 0b111, 0b101, 0b111),  # 6
    (0b111, 0b001, 0b001, 0b001, 0b001),  # 7
    (0b111, 0b101, 0b111, 0b101, 0b111),  # 8
    (0b111, 0b101, 0b111, 0b001, 0b111),  # 9
)
CROSS = (0b10000001, 0b01000010, 0b00100100, 0b00011000,
         0b00011000, 0b00100100, 0b01000010, 0b10000001)
LINE_DOT = 0b00011000           # ligne du bas : capteur S3 sur le noir


def percent_rows(value, line_seen):
    """8 lignes (bit 7 = colonne de gauche) : le pourcentage en haut, S3 en bas."""
    rows = [0] * 8
    tens, units = divmod(value, 10)
    for r in range(5):
        if value >= 100:        # « 100 » : un 1 étroit + deux 0 collés
            rows[r] = 0b10000000 | (DIGITS[0][r] << 3) | DIGITS[0][r]
        else:
            rows[r] = DIGITS[units][r]              # colonnes 5 à 7
            if tens:
                rows[r] |= DIGITS[tens][r] << 4     # colonnes 1 à 3
    if line_seen:
        rows[7] = LINE_DOT
    return rows


def reverse_bits(b):
    """Miroir d'un octet (bit 7 <-> bit 0). MicroPython ne gère pas [::-1] sur les chaînes."""
    r = 0
    for _ in range(8):
        r = (r << 1) | (b & 1)
        b >>= 1
    return r


class MatrixDisplay:
    """Matrice 8x8 Keyestudio (HT16K33). Si elle est absente, le test continue sans elle."""

    def __init__(self, sda_pin, scl_pin, addr):
        self.i2c = None
        self.addr = addr
        self.previous = None
        try:
            i2c = I2C(0, sda=Pin(sda_pin), scl=Pin(scl_pin), freq=400000)
            found = i2c.scan()
            print("Appareils I2C trouvés :", [hex(a) for a in found])
            if addr not in found:
                return
            i2c.writeto(addr, bytes((0x21,)))                       # oscillateur
            i2c.writeto(addr, bytes((0x81,)))                       # affichage allumé
            i2c.writeto(addr, bytes((0xE0 | MATRIX_BRIGHTNESS,)))   # luminosité
            self.i2c = i2c
            self.draw([0] * 8)
        except Exception as e:
            print("Matrice 8x8 indisponible :", e)
            self.i2c = None

    def ok(self):
        return self.i2c is not None

    def draw(self, rows):
        """Affiche 8 lignes (n'envoie rien si c'est déjà la même image)."""
        rows = tuple(rows)
        if self.i2c is None or rows == self.previous:
            return
        self.previous = rows
        if MATRIX_ROTATE_180:   # lignes inversées + chaque ligne en miroir
            rows = [reverse_bits(b) for b in reversed(rows)]
        data = bytearray(17)    # adresse 0x00 + 8 lignes x 2 octets
        for r, bits in enumerate(rows):
            data[1 + 2 * r] = reverse_bits(bits) if MATRIX_MIRROR else bits
        try:
            self.i2c.writeto(self.addr, data)
        except OSError as e:
            print("Erreur d'écriture sur la matrice :", e)


def speed_from_pot(pct):
    """Vitesse affichée de 0 à 100 % sur toute la course du potentiomètre (0 près du minimum)."""
    return 0 if pct < POT_DEADZONE else pct


def duty_from_speed(speed):
    """Puissance réelle des moteurs : 1 à 100 % affiché -> MIN_SPEED à 100 % (0 = arrêt)."""
    if speed == 0:
        return 0
    return MIN_SPEED + (100 - MIN_SPEED) * speed // 100


left = Motor(PWMA, AIN1, AIN2)
right = Motor(PWMB, BIN1, BIN2)
line_s3 = Pin(LINE_S3_PIN, Pin.IN)
pot = Potentiometer(POT_PIN)
button = Button(BUTTON_PIN)
ultrasonic = Ultrasonic(TRIG_PIN, ECHO_PIN)
led = RgbLed(LED_R, LED_G, LED_B)
display = MatrixDisplay(I2C_SDA, I2C_SCL, MATRIX_ADDR)

# ---------- Vérification au démarrage ----------
problems = []
if not display.ok():
    problems.append("matrice 8x8 introuvable à {} : vérifier SDA (A5), SCL (D12), VCC, GND".format(hex(MATRIX_ADDR)))
for _ in range(MAX_ECHO_FAILURES):
    ultrasonic.measure()
    sleep_ms(ULTRASONIC_PERIOD_MS)
if CHECK_ULTRASONIC and ultrasonic.missing():
    problems.append("HC-SR04 ne répond pas : vérifier TRIG (D10), ECHO (D11), VCC, GND")
if button.pin.value() == 0:
    problems.append("bouton lu comme appuyé au repos : vérifier D2 et GND")

if problems:
    print("PROBLÈME au démarrage :")
    for p in problems:
        print(" -", p)
else:
    print("Toutes les pièces répondent : tout est beau")

start = ticks_ms()
while ticks_diff(ticks_ms(), start) < STARTUP_MS:
    if problems:
        led.show("red", ticks_ms(), 150)
    else:
        led.show("green")
    sleep_ms(10)

print("ATTENTE : tourne le potentiomètre, appuie sur le bouton pour lancer les moteurs (Ctrl+C pour arrêter)")

# ---------- Boucle de test ----------
running = False
obstacle = False
t_print = ticks_ms()

try:
    while True:
        now = ticks_ms()
        ultrasonic.update(now)
        pot_pct = pot.percent()
        speed = speed_from_pot(pot_pct)
        line_seen = line_s3.value() == 1        # 1 = ligne noire

        if button.pressed(now):
            running = not running
            print(">>> MARCHE" if running else ">>> ATTENTE")

        # Obstacle avec hystérésis : arrêt sous 15 cm, reprise au-dessus de 22 cm
        d = ultrasonic.distance
        if d is not None and d < OBSTACLE_CM:
            obstacle = True
        elif d is None or d > CLEAR_CM:
            obstacle = False

        if CHECK_ULTRASONIC and ultrasonic.missing():
            status = "PROBLÈME : HC-SR04 ne répond pas"
        elif running and obstacle:
            status = "PROBLÈME : obstacle"
        elif running:
            status = "MARCHE"
        else:
            status = "ATTENTE"

        motor_speed = duty_from_speed(speed) if status == "MARCHE" else 0
        left.set_speed(motor_speed)
        right.set_speed(motor_speed)

        if status.startswith("PROBLÈME"):
            led.show("red", now, 150)
        elif status == "MARCHE":
            led.show("blue")
        else:
            led.show("orange")

        if status == "PROBLÈME : obstacle":
            display.draw(CROSS)
        else:
            display.draw(percent_rows(speed, line_seen))

        if ticks_diff(now, t_print) >= PRINT_PERIOD_MS:
            t_print = now
            print("pot={:3d}%  vitesse={:3d}%  moteurs={:3d}%  S3={}  dist={:>6}  bouton={}  {}".format(
                pot_pct, speed, motor_speed, "noir " if line_seen else "blanc",
                "--" if d is None else "{:.0f}cm".format(d),
                "appuyé" if button.pin.value() == 0 else "repos ", status))
        sleep_ms(5)
except KeyboardInterrupt:
    print("Arrêt demandé")
finally:
    left.stop()
    right.stop()
    led.show("off")
    display.draw([0] * 8)
    print("Moteurs arrêtés")
