# suivi_ligne.py — Algorithme de suivi de ligne (logique pure, aucun accès au matériel).
# Reçoit l'état des capteurs et la vitesse de base, renvoie la vitesse de chaque roue.

from time import ticks_diff

from interfaces import FOLLOWING, SEARCHING, LINE_LOST, LIFTED


class LineFollower:
    def __init__(self, weights, kp, ki, kd, integral_max, period_ms,
                 search_speed, lost_ms, all_black_ms):
        self.weights = weights          # poids de chaque capteur, de gauche à droite
        self.kp = kp                    # correction (%) par unité de position
        self.ki = ki                    # correction (%) par unité de position x seconde
        self.kd = kd                    # correction (%) par unité de position / seconde
        self.integral_max = integral_max  # anti-emballement du terme I (unités x s)
        self.period_ms = period_ms      # le PID est calculé à cette période fixe
        self.search_speed = search_speed
        self.lost_ms = lost_ms          # durée de la recherche avant d'abandonner
        self.all_black_ms = all_black_ms
        self.position = 0               # dernière position connue : -2 (gauche) à +2 (droite)
        self._t_line_seen = 0
        self._t_not_all_black = 0
        self._reset_pid(0)

    def _reset_pid(self, now):
        self._integral = 0
        self._previous = self.position
        self._t_pid = now
        self._correction = 0

    def reset(self, now):
        """À appeler au départ (et pendant un arrêt) pour repartir avec des minuteries neuves."""
        self._t_line_seen = now
        self._t_not_all_black = now
        self._reset_pid(now)

    def _pid(self, now):
        """Correction (%) : P + I + D sur la position. Calculée toutes les period_ms seulement :
        les capteurs sont tout-ou-rien, une dérivée sur 5 ms ne donnerait que des pics."""
        dt_ms = ticks_diff(now, self._t_pid)
        if dt_ms < self.period_ms:
            return self._correction
        dt = dt_ms / 1000
        self._t_pid = now
        lim = self.integral_max
        self._integral = max(-lim, min(lim, self._integral + self.position * dt))
        derivative = (self.position - self._previous) / dt
        self._previous = self.position
        self._correction = (self.kp * self.position + self.ki * self._integral
                            + self.kd * derivative)
        return self._correction

    def update(self, states, base_speed, now):
        """Renvoie (vitesse gauche, vitesse droite, état) à partir des 5 capteurs."""
        active = sum(states)

        # Les 5 capteurs sur le noir trop longtemps : le robot est soulevé (ou posé sur du noir)
        if active < len(states):
            self._t_not_all_black = now
        elif ticks_diff(now, self._t_not_all_black) >= self.all_black_ms:
            return 0, 0, LIFTED

        # Ligne vue : correction PID selon l'écart avec le centre
        if active:
            self.position = sum(w for w, s in zip(self.weights, states) if s) / active
            self._t_line_seen = now
            correction = self._pid(now)
            return base_speed + correction, base_speed - correction, FOLLOWING

        # Ligne perdue : le PID repartira à neuf quand on la retrouvera
        self._reset_pid(now)

        # Ligne perdue depuis peu : on pivote du côté où on l'a vue en dernier
        if ticks_diff(now, self._t_line_seen) < self.lost_ms:
            s = self.search_speed
            if self.position < 0:
                return -s, s, SEARCHING
            if self.position > 0:
                return s, -s, SEARCHING
            return s, s, SEARCHING

        return 0, 0, LINE_LOST
