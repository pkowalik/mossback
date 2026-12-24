"""A made-up mossy roof to try the robot's decisions in. It isn't a test of how
well a brush removes real moss, or of what it does to shingles."""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "firmware"))

import brain  # noqa: E402

CELL = 20.0          # mm
WIDTH = 168.0        # mm that the brush sweeps
AHEAD = 205.0        # mm from the middle of the drive wheels down to the brush


class Roof:
    """x runs across the roof and y up it, both in mm. The robot starts at y 0,
    and the eave is at `eave`."""

    def __init__(self, length=4600.0, across=1500.0, pitch=26.6, seed=1, eave=-330.0, tough=()):
        rng = self.rng = random.Random(seed)
        self.length, self.across, self.pitch, self.eave = length, across, pitch, eave
        self.nx, self.ny = int(across / CELL), int((length - eave) / CELL)
        clumps = [(rng.uniform(0, across), rng.uniform(eave, length), rng.uniform(60, 190), rng.uniform(4, 20))
                  for _ in range(int(across * length / 170000))]
        self.moss = []
        for j in range(self.ny):
            y = eave + j * CELL
            row = []
            for i in range(self.nx):
                x = i * CELL
                d = sum(h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / r ** 2) for a, b, r, h in clumps
                        if abs(x - a) < 3 * r and abs(y - b) < 3 * r) + rng.uniform(-1, 1.5)
                row.append(max(0.0, d))
            self.moss.append(row)
        self.tough = list(tough)          # (y, amps) of moss that won't come off
        self.brain = brain.Brain()
        self.amps, self.spin = 0.0, 0.0
        self.powered, self.accel, self.bumped = True, None, False
        self.caught = None                # a y that the robot can't get past
        self.frozen = False               # wheels blocked: going down, the rope goes slack
        self.switch_broken = False        # the slack switch never trips
        self.t = 0.0
        self.out = (0.0, 0.0, False)
        self.place(across / 2)

    def place(self, x, y=0.0):
        """Put the robot down for a new strip."""
        self.x, self.y0, self.y, self.heading = x, y, y, 0.0
        self.speed, self.rope = 0.0, 0.0        # rope: mm of slack

    def under(self):
        j = int((self.y - AHEAD - self.eave) / CELL)
        a, b = int((self.x - WIDTH / 2) / CELL), int((self.x + WIDTH / 2) / CELL)
        return [(jj, i) for jj in (j - 1, j, j + 1) if 0 <= jj < self.ny for i in range(max(0, a), min(self.nx, b))]

    def sense_edges(self):
        gone = self.y - AHEAD - 40 < self.eave
        return [400.0, 400.0] if gone else [80 + self.rng.gauss(0, 6) for _ in range(2)]

    def step(self, dt=0.04):
        self.t += dt
        p, h = math.radians(self.pitch), math.radians(self.heading)
        jolt = 0.03 + 0.03 * self.spin
        accel = self.accel or tuple(v + self.rng.gauss(0, jolt) for v in
                                    (math.sin(p) * math.cos(h), math.sin(p) * math.sin(h), math.cos(p)))
        speed, turn, brush = self.out = self.brain.step(
            self.t, self.y - self.y0, self.amps, accel, self.rope > 8 and not self.switch_broken, self.bumped, self.sense_edges(), self.powered)
        if not self.powered:
            speed = turn = 0.0
            brush = False
        self.spin += ((1.0 if brush else 0.0) - self.spin) * min(1.0, dt / 0.2)
        cells = self.under()
        thick = sum(self.moss[j][i] for j, i in cells) / max(1, len(cells))
        hard = max((a for y, a in self.tough if abs(self.y - AHEAD - y) < 40), default=0.0)
        self.amps = max(0.0, 0.2 + 0.035 * thick + hard + self.rng.gauss(0, 0.02)) if brush else 0.0
        for j, i in cells:                                       # each pass takes some away
            self.moss[j][i] *= math.exp(-2.6 * self.spin * dt)
        self.speed += (speed - self.speed) * min(1.0, dt / 0.15)
        move = self.speed * dt
        stuck = self.frozen or self.caught is not None and move > 0 and self.y + move > self.caught
        if stuck:
            if move < 0:
                self.rope -= move
            move = 0.0
        elif move > 0 and self.rope > 0:                         # wind in the slack first
            self.rope = max(0.0, self.rope - move)
            move = 0.0
        self.y += move
        self.x += move * math.sin(h)
        self.heading += (turn * 57.3 / 230 + self.rng.gauss(0, 0.4)) * dt if abs(move) > 0.1 else 0.0

    def cleaned(self, first):
        """Share of the moss gone from the strips that were brushed."""
        return 1 - sum(map(sum, self.moss)) / first

    def total(self, x=None, lo=None, hi=None):
        rows = range(self.ny) if lo is None else range(int((lo - self.eave) / CELL), int((hi - self.eave) / CELL))
        cols = range(self.nx) if x is None else range(int((x - 60) / CELL), int((x + 60) / CELL))
        return sum(self.moss[j][i] for j in rows for i in cols)


def run(r, seconds, keep_talking=True, until_idle=True):
    end = r.t + seconds
    while r.t < end:
        if keep_talking:
            r.brain.hello(r.t)
        r.step()
        if until_idle and r.brain.state == brain.IDLE:
            break
    return r


def ready(r):
    return run(r, 3.0, until_idle=False)
