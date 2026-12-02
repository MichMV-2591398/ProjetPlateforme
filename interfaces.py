# interfaces.py — Abstractions dont dépend la logique du robot (principe d'inversion des dépendances).
#
# La logique (suivi_ligne.py et robot.py) ne connaît QUE ces classes : elle ne sait pas quelles
# broches, quel pilote moteur ou quel afficheur sont utilisés. Le matériel réel (materiel.py)
# implémente ces interfaces, et main.py est le seul endroit qui branche le tout ensemble.
# On peut donc changer une pièce (ou la remplacer par une fausse pour tester sur PC)
# sans toucher à la logique.

# ---------- États du robot ----------
CHECKING = "VÉRIFICATION"   # démarrage : on laisse le HC-SR04 faire quelques mesures
READY = "PRÊT"              # vérification réussie (LED verte)
WAITING = "ATTENTE"         # moteurs arrêtés, on attend le bouton (LED orange)
REFUSED = "REFUS"           # bouton appuyé alors que la vitesse est à 0 %
FOLLOWING = "SUIVI"         # suit la ligne (LED bleue)
SEARCHING = "RECHERCHE"     # ligne perdue depuis peu : on tourne du côté où on l'a vue
LINE_LOST = "LIGNE PERDUE"  # ligne introuvable : arrêt
LIFTED = "SOULEVÉ"          # les 5 capteurs voient du noir : robot soulevé, arrêt
OBSTACLE = "OBSTACLE"       # obstacle devant : arrêt jusqu'à ce que la voie soit libre
ERROR = "ERREUR"            # capteur en panne : arrêt


class LineSensorArray:
    def read(self):
        """Tuple d'états de gauche à droite : 1 = ligne noire sous le capteur, 0 = blanc."""
        raise NotImplementedError


class Drive:
    def set_speeds(self, left, right):
        """Vitesses visées de -100 (arrière) à 100 (avant) pour chaque roue."""
        raise NotImplementedError

    def stop(self):
        """Arrêt immédiat des deux roues."""
        raise NotImplementedError

    def update(self, now):
        """Fait progresser les vitesses réelles vers les vitesses visées."""
        raise NotImplementedError

    def speeds(self):
        """Vitesses réelles (gauche, droite) en %."""
        raise NotImplementedError


class DistanceSensor:
    def update(self, now):
        """Fait une nouvelle mesure quand c'est le moment (non bloquant entre les mesures)."""
        raise NotImplementedError

    def distance_cm(self):
        """Dernière distance en cm, ou None si rien de proche."""
        raise NotImplementedError

    def is_faulty(self):
        """True si le capteur ne répond plus (débranché)."""
        raise NotImplementedError


class SpeedInput:
    def percent(self):
        """Vitesse demandée par l'utilisateur, de 0 à 100 %."""
        raise NotImplementedError


class PushButton:
    def was_pressed(self, now):
        """True une seule fois à chaque appui."""
        raise NotImplementedError


class StatusIndicator:
    def show(self, state, now):
        """Affiche l'état du robot (ex. une couleur)."""
        raise NotImplementedError

    def off(self):
        raise NotImplementedError


class Display:
    def show(self, state, speed, position):
        """Affiche l'état, la vitesse demandée (%) et la position de la ligne (-2 à +2)."""
        raise NotImplementedError

    def clear(self):
        raise NotImplementedError
