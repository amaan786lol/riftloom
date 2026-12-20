"""Short-lived render records, kept outside the authoritative simulation."""

from collections import deque
from dataclasses import dataclass
from math import cos, sin, tau
from random import Random

import pygame as pg

from assets_gen.ink import CYAN, GOLD, INK, PAPER, RED, text
from data.balance import BLAST_RADIUS, TOWERS
from game.board import DX, DY, project
from game.match import Event

DURATION = {
    "arc": 0.19,
    "ray": 0.20,
    "damage": 0.56,
    "burst": 0.25,
    "kill": 0.55,
    "heal": 0.55,
    "build": 0.55,
    "sell": 0.6,
    "leak": 0.60,
    "aura": 0.74,
    "warp": 0.38,
    "weave": 0.72,
    "shield": 0.62,
    "regent": 0.65,
}


@dataclass
class Effect:
    event: Event
    life: float
    seed: int


def thread(s, a, b, time, color=CYAN, height=65):
    x, y = project(a)
    u, v = project(b)
    for sign in (-1, 1):
        points = []
        for n in range(41):
            t = n / 40
            arch = sin(t * 3.14159)
            wave = 5 * sin(t * 22 + time * 6) * sign
            points.append((round(x + (u - x) * t), round(y + (v - y) * t - arch * (height + wave))))
        pg.draw.lines(s, "#23536a", False, points, 3)
        pg.draw.lines(s, color, False, points, 1)
        for phase in (0, 13, 26):
            pos = points[(int(time * 30) + phase) % 41]
            pg.draw.circle(s, PAPER, pos, 2)


class Effects:
    def __init__(self):
        self.records: deque[Effect] = deque(maxlen=200)
        self.rng = Random(75)
        self.shake = 0.0
        self.labels: dict[tuple[int, int], float] = {}

    def update(self, dt):
        self.shake = max(0.0, self.shake - 26 * dt)
        for fx in self.records:
            fx.life -= dt
        self.records = deque((fx for fx in self.records if fx.life > 0), maxlen=200)
        self.labels = {key: value - dt for key, value in self.labels.items() if value > dt}

    def accept(self, event):
        name = event.name
        if name == "damage":
            x, y = project(event.pos)
            key = x // 46, y // 38
            if key in self.labels:
                return
            self.labels[key] = 0.26
        if name in ("leak", "regent", "weave", "shield"):
            self.shake = 4.0
        elif name == "burst" and event.value == 1:
            self.shake = max(1.8, self.shake)
        if name in DURATION:
            self.records.append(Effect(event, DURATION[name], self.rng.randrange(2000)))

    def offset(self):
        n = round(self.shake)
        return (self.rng.randint(-n, n), self.rng.randint(-n, n)) if n else (0, 0)

    def draw(self, s):
        for fx in self.records:
            e = fx.event
            x, y = project(e.pos)
            n = e.name
            p = 1 - fx.life / DURATION[n]
            if n in ("arc", "ray") and e.end:
                a, b = project(e.end)
                b -= 30 if e.value else 12
                color = TOWERS[3 if n == "arc" else 4].color
                start = y - (34 if n == "ray" else 24)
                line = [(x, start)]
                if n == "arc":
                    for k in range(1, 6):
                        jitter = int(6 * sin(fx.seed + k * 9 + int(p * 4)))
                        line.append(
                            (x + (a - x) * k // 6 + jitter, start + (b - start) * k // 6 - jitter)
                        )
                line.append((a, b))
                pg.draw.lines(s, color, False, line, 4 if p < 0.52 else 2)
                pg.draw.lines(s, PAPER, False, line, 1)
            elif n in ("damage", "sell", "heal"):
                msg = "+" if n == "heal" else ("+" if n == "sell" else "") + str(int(e.value))
                color = CYAN if n == "heal" else GOLD if e.value > 50 or n == "sell" else PAPER
                xx, yy = x + fx.seed % 24 - 12, y - 24 - int(p * 30)
                scale = 2 if n != "damage" or e.value > 45 else 1
                text(s, msg, xx + 1, yy + 1, INK, scale, "center")
                text(s, msg, xx, yy, color, scale, "center")
            elif n == "aura":
                radius = e.value * p
                if p < 0.7:
                    for j in range(12):
                        angle = j * tau / 12 + p
                        pg.draw.circle(
                            s,
                            CYAN,
                            (x + round(cos(angle) * radius * DX), y + round(sin(angle) * radius * DY)),
                            2,
                        )
            else:
                color = {"kill": GOLD, "leak": RED, "shield": RED, "regent": RED}.get(n, CYAN)
                if n in ("burst", "build"):
                    color = TOWERS[int(e.value)].color
                if n == "warp" and e.end:
                    x, y = project(e.end)
                count = 6 if n == "burst" else 12
                radius = 5 + p * (19 if n == "burst" else 33)
                if n == "burst" and e.value == 1:
                    radius = DX * BLAST_RADIUS[0] * p
                if n != "burst" or e.value == 1:
                    pg.draw.ellipse(
                        s, color, (x - radius, y - radius * 0.56, radius * 2, radius * 1.12), 2
                    )
                for j in range(count):
                    a = j * tau / count + fx.seed
                    u, v = x + cos(a) * radius, y + sin(a) * radius * 0.59 - 11
                    if n == "build":
                        v -= p * 30
                    r = max(1, round(5 * (1 - p)))
                    pg.draw.rect(s, color if j % 2 else PAPER, (u, v, r, r))
