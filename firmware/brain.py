# What the robot decides. Nothing in here touches a pin, so the same file runs
# on the Pico, in the tests and in the simulator.
#
# Distances are mm up the roof from where the robot was put down, near the eave.
# The robot faces down the roof, with its rope end uphill. The brush rests on the
# shingles and always sweeps downhill. So it turns whenever the robot moves, up or
# down: a still brush would be dragged up against the edges of the shingles.

import math

IDLE, UP, BRUSH, DRIVE = "idle", "winding up", "brushing down", "driving"

LINK_TIMEOUT = 0.7      # s without hearing from the phone before everything stops
SETTLE = 2.0            # s it must sit still on the slope before it may start
MIN_PITCH, MAX_PITCH = 12.0, 38.0    # degrees. 3/12 is 14, 8/12 is 34, 9/12 is 37
BAD_PITCH = 45.0        # degrees while moving
BAD_HEADING = 40.0      # degrees away from pointing straight down the roof
UP_SPEED = 60.0         # mm/s
BRUSH_SPEED = 45.0      # mm/s with an easy load
SLOWEST = 0.35          # share of that speed on thick moss
EASY_AMPS, JAM_AMPS = 0.30, 0.85      # through the brush motor
BACK_OFF = 80.0         # mm to climb away from a jam
SAME_SPOT = 130.0       # mm: jams this close together count as one
TRIES = 4
BOTTOM_GAP = 60.0       # mm above the start where a strip ends
EDGE = 130.0            # mm: an edge sensor that sees further than this is past the eave. On the roof it reads 64 to 106
EDGE_BACK = 150.0       # mm to climb after seeing the eave
SLACK_TIME = 1.2        # s of slack rope, with the robot not moving, before it gives up
CREEP = 40.0            # mm: sliding this far while stopped means that the winch isn't holding
LONGEST = 5400.0        # mm. A fuller spool can shed cord over its rim
STEER_LIMIT = 15.0      # degrees that the phone's steering may ask for
SLICE = 100.0           # mm for each bar in the picture


def slope(a):
    """(pitch, heading) in degrees from the motion sensor's (uphill, left, out of the roof)."""
    up, left, out = a
    size = math.sqrt(up * up + left * left + out * out)
    if size < 0.1:
        return 90.0, 0.0
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, out / size))))
    return pitch, (math.degrees(math.atan2(left, up)) if pitch > 5 else 0.0)


class Brain:
    """Call step() about 25 times a second. It returns what the motors should do:
    (speed up the roof in mm/s, clockwise turn in mm/s at each wheel, brush on or off)."""

    def __init__(self):
        self.state, self.message = IDLE, "Set the robot on the roof with both ropes tied, then press Start"
        self.pos = self.far = 0.0
        self.top = 0.0
        self.passes = self.done = 0
        self.steer = 0.0
        self.want = 0.0
        self.heard = -1e9
        self.since = None
        self.ok, self.reason = False, ""
        self.smooth, self.pitch, self.heading = None, 0.0, 0.0
        self.last = None
        self.still = self.slack = self.high = self.bad = self.spin_up = self.off_edge = 0.0
        self.jam_at, self.tries, self.climb_to, self.after = None, 0, None, ""
        self.load = {}
        self.blocked = None        # pos where driving down was refused
        self.parked = None         # pos where it last stopped

    # Requests from the phone. Each one also counts as hearing from it.
    def hello(self, now):
        self.heard = now

    def start(self, now, feet, passes=1):
        """feet is how far up the roof to go. It must stop short of the ridge."""
        self.heard = now
        if self.state != IDLE:
            return False
        if not self.ok:
            self.message = self.reason or "Waiting for the robot to sit still"
            return False
        top = feet * 304.8
        if not BOTTOM_GAP + 200 < top <= LONGEST:
            self.message = "Set a distance from 1 to %d ft" % int(LONGEST / 304.8)
            return False
        self.top, self.passes, self.done, self.load = top, max(1, min(3, int(passes))), 0, {}
        self.jam_at, self.tries, self.climb_to = None, 0, None
        self._go(UP, "Winding up")
        return True

    def drive(self, now, want):
        """Held-down buttons: 1 is up the roof, -1 is down."""
        self.heard = now
        want = float(want)
        want = max(-1.0, min(1.0, want)) if want == want else 0.0       # NaN means stop
        if not want or not self.ok:
            self.stop("Ready" if self.ok else self.reason)
            return
        if want < 0 and self.blocked is not None:
            self.stop("That's the eave, or something in the way. Drive up instead")
            return
        if self.state != DRIVE:
            self._go(DRIVE, "Driving")
        self.want = want

    def turn(self, now, degrees):
        """Lean the strip, to follow the edge of the last one. Plus leans its top to
        the right, as seen from the ground facing this side of the roof."""
        self.heard = now
        degrees = float(degrees)
        self.steer = max(-STEER_LIMIT, min(STEER_LIMIT, degrees)) if degrees == degrees else 0.0

    def stop(self, why="Stopped. The winch should hold it where it is"):
        self.state, self.message, self.want, self.climb_to = IDLE, why, 0.0, None
        self.parked = None

    def reset_start(self):
        """This spot is the start: used when the robot is put down for a new strip."""
        if self.state == IDLE:
            self.pos = self.far = 0.0
            self.load, self.blocked = {}, None

    def _go(self, state, message):
        self.state, self.message = state, message
        self.still = self.slack = self.high = self.off_edge = 0.0
        self.spin_up = 0.6

    def step(self, now, pos, amps, accel, slack, bumped, edges, powered):
        """slack: the rope is loose. bumped: the front flap is pressed.
        edges: mm from each front sensor down to the roof."""
        dt = 0.04 if self.last is None else max(0.001, min(0.2, now - self.last))
        self.last = now
        moved = pos - self.pos
        self.pos, self.far = pos, max(self.far, pos)
        if self.blocked is not None and pos > self.blocked + 50:
            self.blocked = None
        self._watch(now, accel, powered, dt)
        if self.state == IDLE:
            if self.parked is None or pos > self.parked:
                self.parked = pos
            elif self.parked - pos > CREEP:
                self.message = "It slid down while stopped. Keep clear, and have your helper hold the safety rope"
            return 0.0, 0.0, False
        why = ("Red button pressed" if not powered else
               "Lost touch with the phone, so it stopped" if now - self.heard > LINK_TIMEOUT else
               "" if self.ok else self.reason or "Something moved")
        if why:
            self.stop(why)
            return 0.0, 0.0, False
        speed, brush = 0.0, True
        if self.state == UP:
            speed = self._up(moved, dt)
        elif self.state == BRUSH:
            speed, brush = self._brush(moved, amps, slack, bumped, edges, dt)
        elif self.state == DRIVE and self.spin_up > 0:
            self.spin_up -= dt
        elif self.state == DRIVE:
            speed = self.want * (UP_SPEED if self.want > 0 else BRUSH_SPEED)
            if speed < 0 and (bumped or self._over_edge(edges, dt)):
                self.stop("That's the eave, or something in the way. Drive up instead")
                self.blocked = pos
            elif speed > 0 and self.pos >= LONGEST:
                self.stop("That's as far as the rope goes")
            elif speed < 0 and self._loose(slack, dt) or self._stuck(moved, speed, dt):
                self.stop("It's stuck. Check it before you try again")
        if self.state == IDLE:
            return 0.0, 0.0, False
        if speed < 0 and slack:
            speed = -0.001              # stop paying out rope until it's tight again
        turn = max(-25.0, min(25.0, 2.0 * (self.steer - self.heading)))
        return speed, turn, brush

    def _watch(self, now, accel, powered, dt):
        size = math.sqrt(sum(a * a for a in accel))
        k = min(1.0, dt / 0.35)
        old = self.smooth or accel
        self.smooth = tuple(o + k * (n - o) for o, n in zip(old, accel))
        self.pitch, self.heading = slope(self.smooth)
        moving = self.state != IDLE
        steep = self.pitch > (BAD_PITCH if moving else MAX_PITCH)
        flat = self.pitch < (MIN_PITCH - 6 if moving else MIN_PITCH)
        turned = abs(self.heading) > (BAD_HEADING if moving else 20)
        now_bad = steep or flat or turned
        self.bad = self.bad + dt if now_bad else 0.0
        why = ("Red button pressed" if not powered else
               "Robot is falling or was dropped" if size < 0.4 else
               "" if self.bad <= 0.3 and (moving or not now_bad) else
               "Too steep for this robot, or it has tipped" if steep else
               "Not on a sloped roof" if flat else
               "It isn't pointing straight down the roof")
        if why:
            self.since, self.ok, self.reason = None, False, why
        elif not now_bad:
            if self.since is None:
                self.since = now
            if now - self.since >= SETTLE:
                self.ok, self.reason = True, ""

    def _stuck(self, moved, speed, dt):
        """True when it has hardly moved for a while."""
        self.still = self.still + dt if abs(moved) < 0.2 * abs(speed) * dt else max(0.0, self.still - 2 * dt)
        return self.still > 1.0

    def _loose(self, slack, dt):
        self.slack = self.slack + dt if slack else max(0.0, self.slack - dt)
        return self.slack > SLACK_TIME

    def _over_edge(self, edges, dt):
        self.off_edge = self.off_edge + dt if any(e > EDGE for e in edges) else 0.0
        return self.off_edge > 0.08

    def _up(self, moved, dt):
        if self.spin_up > 0:                                # get the brush turning first
            self.spin_up -= dt
            return 0.0
        if self.pos >= self.top:
            self._go(BRUSH, "Brushing down")
            return 0.0
        if self._stuck(moved, UP_SPEED, dt):
            self.stop("It can't climb. The rope may be caught, or the brush blocked")
            return 0.0
        return UP_SPEED * max(0.4, min(1.0, (self.top - self.pos) / 150))

    def _finish(self, message):
        self.done += 1
        self.jam_at, self.tries = None, 0
        if self.done < self.passes:
            self._go(UP, "Winding up for another pass")
        else:
            self.stop(message)
        return 0.0, False

    def _brush(self, moved, amps, slack, bumped, edges, dt):
        if self.climb_to is not None:                       # climbing away
            if self.pos >= self.climb_to:
                self.climb_to, after = None, self.after
                if after:
                    return self._finish(after)
                self._go(BRUSH, "Trying that spot again")
                return 0.0, True
            if self._stuck(moved, UP_SPEED, dt):
                self.stop("It can't climb away. The rope may be caught")
                return 0.0, False
            return UP_SPEED, True
        if self._over_edge(edges, dt):
            self.climb_to, self.after = self.pos + EDGE_BACK, "Saw the eave, so it ended this strip early"
            self.message, self.still = "Saw the eave. Climbing away", 0.0
            return UP_SPEED, True
        if bumped:
            return self._back_off("Something is in the way. Check it before you go on")
        if self.pos <= BOTTOM_GAP:
            return self._finish("Strip done. Move both ropes over, then start the next one")
        if self._loose(slack, dt):
            return self._back_off("It keeps getting stuck there. Check that spot by eye")
        if self.spin_up > 0:                                # the current jumps while the brush starts
            self.spin_up -= dt
            return 0.0, True
        n = int(self.pos // SLICE)
        self.load[n] = max(self.load.get(n, 0.0), amps)
        self.high = self.high + dt if amps > JAM_AMPS else 0.0
        if self.high > 0.25:
            return self._back_off("This moss won't come off gently. Leave it, or treat it and come back")
        ease = max(SLOWEST, min(1.0, 1 - (amps - EASY_AMPS) / (JAM_AMPS - EASY_AMPS)))
        # The slack switch may fail, so also notice that the wheels have stopped
        if self._stuck(moved, BRUSH_SPEED * ease, dt):
            return self._back_off("It keeps getting stuck there. Check that spot by eye")
        return -BRUSH_SPEED * ease, True

    def _back_off(self, give_up):
        if self.jam_at is not None and self.pos > self.jam_at - SAME_SPOT:
            self.tries += 1
        else:
            self.jam_at, self.tries = self.pos, 1
        if self.tries >= TRIES:
            self.stop(give_up)
            return 0.0, False
        self.climb_to, self.after = min(LONGEST, self.pos + BACK_OFF), ""
        self.message, self.still = "Climbing back for another go", 0.0
        self.high = self.slack = 0.0
        return UP_SPEED, True

    def status(self):
        top = max(self.load) + 1 if self.load else 0
        return {"state": self.state, "message": self.message, "ready": self.ok, "why": self.reason,
                "feet": round(self.pos / 304.8, 1), "pitch": round(self.pitch), "steer": self.steer,
                "load": [round(self.load.get(i, 0.0), 2) for i in range(top)], "jam": JAM_AMPS}
