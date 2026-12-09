# materiel.py — Pièces réelles du robot. Chaque classe implémente une interface de interfaces.py.
# Les broches et réglages sont reçus en paramètres (fournis par main.py à partir de config.py).

from machine import Pin, PWM, ADC, I2C, time_pulse_us
from time import ticks_ms, ticks_diff, sleep_us

from interfaces import (LineSensorArray, Drive, DistanceSensor, SpeedInput, PushButton,
                        StatusIndicator, Display,
                        CHECKING, READY, WAITING, REFUSED, FOLLOWING, SEARCHING,
                        LINE_LOST, LIFTED, OBSTACLE, ERROR)


def clamp(value, low=-100, high=100):
    return max(low, min(high, value))


# ---------- Capteurs de ligne ----------
class KeyestudioLineSensors(LineSensorArray):
    """5 capteurs IR Keyestudio à sortie numérique."""

    def __init__(self, pins, black_value=1, samples=5):
        self._pins = [Pin(p, Pin.IN) for p in pins]
        self._black = black_value       # valeur lue au-dessus de la ligne noire
        self._samples = samples

    def read(self):
        # Vote majoritaire : le comparateur du module oscille près de son seuil (bord de la ligne)
        votes = [0] * len(self._pins)
        for _ in range(self._samples):
            for i, p in enumerate(self._pins):
                votes[i] += p.value() == self._black
        return tuple(1 if v * 2 > self._samples else 0 for v in votes)


# ---------- Moteurs ----------
class _Motor:
    """Un canal du TB6612FNG : PWM pour la vitesse, IN1/IN2 pour le sens."""

    def __init__(self, pwm_pin, in1_pin, in2_pin, freq, inverted):
        self.pwm = PWM(Pin(pwm_pin), freq=freq, duty_u16=0)
        self.in1 = Pin(in1_pin, Pin.OUT, value=0)
        self.in2 = Pin(in2_pin, Pin.OUT, value=0)
        self.inverted = inverted

    def apply(self, speed):
        speed = int(clamp(-speed if self.inverted else speed))
        self.in1.value(1 if speed > 0 else 0)
        self.in2.value(1 if speed < 0 else 0)
        self.pwm.duty_u16(abs(speed) * 65535 // 100)


class TB6612Drive(Drive):
    """Deux moteurs TT. Les vitesses changent d'au plus max_ramp % par période
    pour éviter les chutes de tension (le Nano redémarre sinon)."""

    def __init__(self, left_pins, right_pins, freq, invert_left, invert_right, max_ramp, period_ms):
        self._motors = (_Motor(left_pins[0], left_pins[1], left_pins[2], freq, invert_left),
                        _Motor(right_pins[0], right_pins[1], right_pins[2], freq, invert_right))
        self._max_ramp = max_ramp
        self._period_ms = period_ms
        self._target = [0, 0]
        self._current = [0, 0]
        self._last = ticks_ms()

    def set_speeds(self, left, right):
        self._target = [clamp(left), clamp(right)]

    def stop(self):
        self._target = [0, 0]
        self._current = [0, 0]
        for motor in self._motors:
            motor.apply(0)

    def update(self, now):
        if ticks_diff(now, self._last) < self._period_ms:
            return
        self._last = now
        for i, motor in enumerate(self._motors):
            step = clamp(self._target[i] - self._current[i], -self._max_ramp, self._max_ramp)
            self._current[i] += step
            motor.apply(self._current[i])

    def speeds(self):
        return self._current[0], self._current[1]


# ---------- Capteur ultrason ----------
class HCSR04(DistanceSensor):
    def __init__(self, trig_pin, echo_pin, period_ms, timeout_us, max_failures):
        self._trig = Pin(trig_pin, Pin.OUT, value=0)
        self._echo = Pin(echo_pin, Pin.IN)
        self._period_ms = period_ms
        self._timeout_us = timeout_us
        self._max_failures = max_failures
        self._distance = None
        self._failures = 0
        self._last = ticks_ms()

    def update(self, now):
        if ticks_diff(now, self._last) < self._period_ms:
            return
        self._last = now
        self._trig.value(1)
        sleep_us(10)
        self._trig.value(0)
        duration = time_pulse_us(self._echo, 1, self._timeout_us)   # bloque 5 ms au plus
        if duration == -2:          # l'écho n'a jamais commencé : capteur débranché ?
            self._failures += 1
            self._distance = None
        elif duration == -1:        # écho trop long : rien de proche, voie libre
            self._failures = 0
            self._distance = None
        else:
            self._failures = 0
            d = duration * 0.0343 / 2
            self._distance = d if 2 <= d <= 400 else None

    def distance_cm(self):
        return self._distance

    def is_faulty(self):
        return self._failures >= self._max_failures


# ---------- Potentiomètre ----------
class Potentiometer(SpeedInput):
    def __init__(self, pin, samples=8):
        self._adc = ADC(Pin(pin), atten=ADC.ATTN_11DB)
        self._samples = samples

    def percent(self):
        total = 0
        for _ in range(self._samples):  # moyenne : valeur plus stable
            total += self._adc.read_u16()
        return total // self._samples * 100 // 65535


# ---------- Bouton ----------
class Button(PushButton):
    """Bouton avec anti-rebond. pressed_value = valeur lue quand on appuie."""

    def __init__(self, pin, debounce_ms, pressed_value=0):
        self._pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self._debounce_ms = debounce_ms
        self._pressed_value = pressed_value
        self._stable = self._pin.value()
        self._change_start = ticks_ms()

    def was_pressed(self, now):
        raw = self._pin.value()
        if raw == self._stable:
            self._change_start = now
            return False
        if ticks_diff(now, self._change_start) < self._debounce_ms:
            return False
        self._stable = raw
        return raw == self._pressed_value


# ---------- LED RGB ----------
class RgbStatusLed(StatusIndicator):
    """Module LED RGB : vert = tout est beau, orange = attente, bleu = en marche, rouge = problème."""

    COLORS = {
        "off":    (0, 0, 0),
        "red":    (1, 0, 0),
        "green":  (0, 1, 0),
        "blue":   (0, 0, 1),
        "orange": (1, 1, 0),    # rouge + vert
    }
    # État -> (couleur, clignotement en ms ; 0 = fixe)
    STATE_COLORS = {
        CHECKING:  ("off", 0),
        READY:     ("green", 0),
        WAITING:   ("orange", 0),
        REFUSED:   ("red", 0),
        FOLLOWING: ("blue", 0),
        SEARCHING: ("blue", 0),
        OBSTACLE:  ("red", 0),
        LINE_LOST: ("red", 250),
        LIFTED:    ("red", 250),
        ERROR:     ("red", 100),
    }

    def __init__(self, r_pin, g_pin, b_pin, common_anode):
        self._anode = common_anode
        off = 1 if common_anode else 0
        self._pins = tuple(Pin(p, Pin.OUT, value=off) for p in (r_pin, g_pin, b_pin))

    def _set(self, color):
        for pin, on in zip(self._pins, self.COLORS[color]):
            pin.value(1 - on if self._anode else on)

    def show(self, state, now):
        color, blink_ms = self.STATE_COLORS.get(state, ("off", 0))
        if blink_ms and (now // blink_ms) % 2:     # moitié « éteinte » du clignotement
            color = "off"
        self._set(color)

    def off(self):
        self._set("off")


# ---------- Matrice 8x8 ----------
# Motifs 8x8 (une ligne = un octet, bit 7 = colonne de gauche)
PATTERNS = {
    "straight": (0b00011000, 0b00111100, 0b01111110, 0b11011011,
                 0b00011000, 0b00011000, 0b00011000, 0b00011000),   # flèche vers l'avant
    "left":     (0b00010000, 0b00110000, 0b01110000, 0b11111111,
                 0b11111111, 0b01110000, 0b00110000, 0b00010000),   # flèche à gauche
    "right":    (0b00001000, 0b00001100, 0b00001110, 0b11111111,
                 0b11111111, 0b00001110, 0b00001100, 0b00001000),   # flèche à droite
    "cross":    (0b10000001, 0b01000010, 0b00100100, 0b00011000,
                 0b00011000, 0b00100100, 0b01000010, 0b10000001),   # X (obstacle)
    "question": (0b00111100, 0b01100110, 0b00000110, 0b00001100,
                 0b00011000, 0b00011000, 0b00000000, 0b00011000),   # ? (ligne perdue)
    "alert":    (0b00011000, 0b00011000, 0b00011000, 0b00011000,
                 0b00011000, 0b00000000, 0b00011000, 0b00011000),   # ! (problème)
    "check":    (0b00000000, 0b00000001, 0b00000011, 0b10000110,
                 0b11001100, 0b01111000, 0b00110000, 0b00000000),   # ✓ (prêt)
    "blank":    (0,) * 8,
}
STATE_PATTERNS = {
    READY: "check", SEARCHING: "question", LINE_LOST: "question",
    OBSTACLE: "cross", LIFTED: "alert", ERROR: "alert",
}
# Chiffres 3x5 (3 bits par ligne, bit 2 = colonne de gauche)
DIGITS = (
    (0b111, 0b101, 0b101, 0b101, 0b111), (0b010, 0b110, 0b010, 0b010, 0b111),
    (0b111, 0b001, 0b111, 0b100, 0b111), (0b111, 0b001, 0b111, 0b001, 0b111),
    (0b101, 0b101, 0b111, 0b001, 0b001), (0b111, 0b100, 0b111, 0b001, 0b111),
    (0b111, 0b100, 0b111, 0b101, 0b111), (0b111, 0b001, 0b001, 0b001, 0b001),
    (0b111, 0b101, 0b111, 0b101, 0b111), (0b111, 0b101, 0b111, 0b001, 0b111),
)


def percent_rows(value):
    """Pourcentage 0 à 100 en chiffres 3x5 sur les 5 lignes du haut."""
    value = max(0, min(100, int(value)))
    rows = [0] * 8

    if value >= 100:
        # Motif « 100 » sur 5 lignes (r = 0..4)
        hundred = [
            0b10000000 | (DIGITS[0][r] << 3) | DIGITS[0][r]
            for r in range(5)
        ]
        # Rotation de 180° du bloc de 5 lignes si le « 100 » apparaît tête en bas
        hundred = [reverse_bits(b) for b in reversed(hundred)]
        for r in range(5):
            rows[r] = hundred[r]
    else:
        tens, units = divmod(value, 10)
        for r in range(5):
            rows[r] = DIGITS[units][r]              # colonnes 5 à 7
            if tens:
                rows[r] |= DIGITS[tens][r] << 4     # colonnes 1 à 3

    return rows


def reverse_bits(b):
    """Miroir d'un octet (bit 7 <-> bit 0). MicroPython ne gère pas [::-1] sur les chaînes."""
    r = 0
    for _ in range(8):
        r = (r << 1) | (b & 1)
        b >>= 1
    return r


class Ht16k33Matrix(Display):
    """Matrice de DEL 8x8 Keyestudio (puce HT16K33) en I2C. Si elle est absente, le robot continue sans elle."""

    def __init__(self, sda_pin, scl_pin, addr, brightness, rotate_180):
        self._addr = addr
        self._rotate = rotate_180
        self._i2c = None
        self._previous = None
        try:
            i2c = I2C(0, sda=Pin(sda_pin), scl=Pin(scl_pin), freq=400000)
            if addr not in i2c.scan():
                print("Matrice 8x8 introuvable à", hex(addr), ": vérifier SDA (A5), SCL (D12), VCC et GND")
                return
            i2c.writeto(addr, bytes((0x21,)))               # oscillateur
            i2c.writeto(addr, bytes((0x81,)))               # affichage allumé
            i2c.writeto(addr, bytes((0xE0 | brightness,)))  # luminosité 0 à 15
            self._i2c = i2c
            self.clear()
        except OSError as e:
            print("Matrice 8x8 indisponible :", e)
            self._i2c = None

    def _draw(self, rows):
        rows = tuple(rows)
        if self._i2c is None or rows == self._previous:
            return
        self._previous = rows
        if self._rotate:        # rotation de 180° = lignes inversées + chaque ligne en miroir
            rows = [reverse_bits(b) for b in reversed(rows)]
        data = bytearray(17)    # adresse 0x00 + 8 lignes x 2 octets
        for r, bits in enumerate(rows):
            data[1 + 2 * r] = bits
        try:
            self._i2c.writeto(self._addr, data)
        except OSError as e:
            print("Erreur d'écriture sur la matrice :", e)

    def show(self, state, speed, position):
        if state in (WAITING, REFUSED):
            self._draw(percent_rows(speed))         # vitesse choisie au potentiomètre
        elif state == FOLLOWING:
            if position <= -1:
                self._draw(PATTERNS["left"])
            elif position >= 1:
                self._draw(PATTERNS["right"])
            else:
                self._draw(PATTERNS["straight"])
        else:
            self._draw(PATTERNS[STATE_PATTERNS.get(state, "blank")])

    def clear(self):
        self._draw(PATTERNS["blank"])
