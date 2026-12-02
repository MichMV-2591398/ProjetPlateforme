# test_rgb_led.py — Test du module LED RGB d'état (anode commune).
# Branchements : R -> D1, G -> A7, B -> D6, V -> 3V3 (résistances sur le module).
# Chaque couleur s'allume pendant 1,5 s.

from machine import Pin
from time import sleep_ms

RED_PIN = 43     # D1
GREEN_PIN = 14   # A7
BLUE_PIN = 9     # D6

# Anode commune : 1 sur une broche éteint sa couleur.
r = Pin(RED_PIN, Pin.OUT, value=1)
g = Pin(GREEN_PIN, Pin.OUT, value=1)
b = Pin(BLUE_PIN, Pin.OUT, value=1)

# Dans ce tableau, 1 signifie « je veux cette couleur ».
COLORS = (
    ("Rouge (arrêt)", 1, 0, 0),
    ("Vert (suivi)", 0, 1, 0),
    ("Bleu (attente)", 0, 0, 1),
    ("Rouge + vert (problème)", 1, 1, 0),
    ("Blanc (les 3)", 1, 1, 1),
    ("Éteint", 0, 0, 0),
)

def show(red, green, blue):
    # 1 demandé → 0 sur la broche (allumé)
    # 0 demandé → 1 sur la broche (éteint)
    r.value(1 - red)
    g.value(1 - green)
    b.value(1 - blue)

try:
    for name, red, green, blue in COLORS:
        print(name)
        show(red, green, blue)
        sleep_ms(1500)

    print("Clignotement rouge (batterie faible)")
    for _ in range(6):
        show(1, 0, 0)
        sleep_ms(250)
        show(0, 0, 0)
        sleep_ms(250)

    print("Test terminé")

finally:
    show(0, 0, 0)  # Envoie 1 aux trois broches : tout est éteint.