# suivi_ligne.py — Algorithme de suivi de ligne (logique pure, aucun accès au matériel).
# Reçoit l'état des capteurs et la vitesse de base, renvoie la vitesse de chaque roue.

from time import ticks_diff

from interfaces import FOLLOWING, SEARCHING, LINE_LOST, LIFTED


class LineFollower:
    def __init__(self, weights, kp, search_speed, lost_ms, all_black_ms):
        self.weights = weights          # poids de chaque capteur, de gauche à droite
        self.kp = kp                    # correction (%) par unité de position
        self.search_speed = search_speed
        self.lost_ms = lost_ms          # durée de la recherche avant d'abandonner
        self.all_black_ms = all_black_ms
        self.position = 0               # dernière position connue : -2 (gauche) à +2 (droite)
        self._t_line_seen = 0
        self._t_not_all_black = 0

    def reset(self, now):
        """À appeler au départ (et pendant un arrêt) pour repartir avec des minuteries neuves."""
        self._t_line_seen = now
        self._t_not_all_black = now

    def update(self, states, base_speed, now):
        """Renvoie (vitesse gauche, vitesse droite, état) à partir des 5 capteurs."""
        active = sum(states)

        # Les 5 capteurs sur le noir trop longtemps : le robot est soulevé (ou posé sur du noir)
        if active < len(states):
            self._t_not_all_black = now
        elif ticks_diff(now, self._t_not_all_black) >= self.all_black_ms:
            return 0, 0, LIFTED

        # Ligne vue : correction proportionnelle à l'écart avec le centre
        if active:
            self.position = sum(w for w, s in zip(self.weights, states) if s) / active
            self._t_line_seen = now
            correction = self.kp * self.position
            return base_speed + correction, base_speed - correction, FOLLOWING

        # Ligne perdue depuis peu : on pivote du côté où on l'a vue en dernier
        if ticks_diff(now, self._t_line_seen) < self.lost_ms:
            s = self.search_speed
            if self.position < 0:
                return -s, s, SEARCHING
            if self.position > 0:
                return s, -s, SEARCHING
            return s, s, SEARCHING

        return 0, 0, LINE_LOST
