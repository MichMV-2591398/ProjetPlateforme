# robot.py — Machine à états du robot.
# Ne dépend que des abstractions de interfaces.py : les vraies pièces sont fournies par main.py.

from time import ticks_diff

from interfaces import (CHECKING, READY, WAITING, REFUSED, FOLLOWING, SEARCHING,
                        LINE_LOST, LIFTED, OBSTACLE, ERROR)

MOVING_STATES = (FOLLOWING, SEARCHING)      # seuls états où les roues tournent


class Robot:
    def __init__(self, line_sensors, drive, distance_sensor, speed_input, button,
                 indicator, display, follower, settings, now):
        # Dépendances injectées (des abstractions, pas des classes de materiel.py)
        self.line_sensors = line_sensors
        self.drive = drive
        self.distance_sensor = distance_sensor
        self.speed_input = speed_input
        self.button = button
        self.indicator = indicator
        self.display = display
        self.follower = follower
        self.settings = settings            # constantes (le module config en pratique)

        self.state = CHECKING
        self.state_since = now
        self.line = ()
        self.speed = 0                      # vitesse demandée au potentiomètre, 0 à 100 %
        self.obstacle = False
        self._clear_since = None
        self._t_display = now

    # ---------- Boucle ----------
    def update(self, now):
        self._read_inputs(now)
        self._step(now, self.button.was_pressed(now))
        self.drive.update(now)
        self.indicator.show(self.state, now)
        if ticks_diff(now, self._t_display) >= self.settings.DISPLAY_PERIOD_MS:
            self._t_display = now
            self.display.show(self.state, self.speed, self.follower.position)

    def shutdown(self):
        self.drive.stop()
        self.indicator.off()
        self.display.clear()

    def describe_line(self):
        """Les 5 capteurs de gauche à droite, ex. « S1=0 S2=1 S3=1 S4=0 S5=0  [.##..] »
        (# = ligne noire sous le capteur)."""
        if not self.line:
            return "capteurs : pas encore lus"
        labels = " ".join("S{}={}".format(i + 1, s) for i, s in enumerate(self.line))
        bar = "".join("#" if s else "." for s in self.line)
        return "{}  [{}]".format(labels, bar)

    def describe(self):
        d = self.distance_sensor.distance_cm()
        left, right = self.drive.speeds()
        return "{}  pos={:+.1f}  dist={:>5}  vitesse={:3d}%  G={:4d}%  D={:4d}%  {}".format(
            self.describe_line(), self.follower.position,
            "--" if d is None else "{:.0f}cm".format(d),
            self.speed, int(left), int(right), self.state)

    # ---------- Entrées ----------
    def _read_inputs(self, now):
        s = self.settings
        self.line = self.line_sensors.read()
        self.distance_sensor.update(now)
        pct = self.speed_input.percent()
        self.speed = 0 if pct < s.POT_DEAD_ZONE else pct
        self._update_obstacle(now)

    def _update_obstacle(self, now):
        """Hystérésis : arrêt sous OBSTACLE_DIST_CM, reprise quand la voie est libre
        (au-delà de CLEAR_DIST_CM) depuis RESUME_DELAY_MS."""
        s = self.settings
        d = self.distance_sensor.distance_cm()
        if d is not None and d < s.OBSTACLE_DIST_CM:
            self.obstacle = True
            self._clear_since = None
        elif self.obstacle:
            if d is not None and d <= s.CLEAR_DIST_CM:
                self._clear_since = None
            elif self._clear_since is None:
                self._clear_since = now
            elif ticks_diff(now, self._clear_since) >= s.RESUME_DELAY_MS:
                self.obstacle = False

    def _sensor_fault(self):
        return self.settings.REQUIRE_ULTRASONIC and self.distance_sensor.is_faulty()

    def _base_duty(self):
        """1 à 100 % demandé -> MIN_SPEED à MAX_SPEED réels (sous MIN_SPEED les moteurs calent)."""
        s = self.settings
        return s.MIN_SPEED + (s.MAX_SPEED - s.MIN_SPEED) * self.speed // 100

    # ---------- Machine à états ----------
    def _go(self, state, now):
        if state != self.state:
            self.state = state
            self.state_since = now
            print(">>>", state)
        if state not in MOVING_STATES:
            self.drive.stop()

    def _step(self, now, pressed):
        s = self.settings
        elapsed = ticks_diff(now, self.state_since)

        if self.state == CHECKING:
            if elapsed >= s.STARTUP_CHECK_MS:
                self._go(ERROR if self._sensor_fault() else READY, now)
            else:
                self.drive.stop()
        elif self.state == READY:
            if elapsed >= s.READY_MS:
                self._go(WAITING, now)
        elif self.state == REFUSED:
            if elapsed >= s.REFUSED_SIGNAL_MS:
                self._go(WAITING, now)
        elif self.state == WAITING:
            if pressed:
                if self.speed == 0:
                    self._go(REFUSED, now)          # vitesse à 0 % : on refuse de partir
                else:
                    self.follower.reset(now)
                    self._go(FOLLOWING, now)
            else:
                self.drive.stop()
        elif self.state == ERROR:
            if pressed:
                self._go(CHECKING, now)             # nouvel essai
            else:
                self.drive.stop()
        else:
            self._run(now, pressed)

    def _run(self, now, pressed):
        """États « en marche » : SUIVI, RECHERCHE, LIGNE PERDUE, SOULEVÉ, OBSTACLE."""
        if pressed or self.speed == 0:
            self._go(WAITING, now)
        elif self._sensor_fault():
            self._go(ERROR, now)
        elif self.obstacle:
            self.follower.reset(now)                # l'arrêt ne compte pas comme une ligne perdue
            self._go(OBSTACLE, now)
        else:
            left, right, line_state = self.follower.update(self.line, self._base_duty(), now)
            self._go(line_state, now)
            if line_state in MOVING_STATES:
                self.drive.set_speeds(left, right)
