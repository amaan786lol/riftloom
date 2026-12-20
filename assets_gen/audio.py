"""Short envelopes synthesized once at the mixer's native sample rate."""

from array import array
from math import sin, tau
from random import Random

import pygame as pg

# Start Hz, end Hz, seconds, noise mix, volume.
TONES = {
    "click": (510, 800, 0.055, 0, 0.14),
    "bad": (178, 80, 0.14, 0.16, 0.23),
    "build": (340, 940, 0.23, 0.05, 0.26),
    "sell": (770, 310, 0.16, 0.02, 0.20),
    "wave": (196, 392, 0.4, 0.04, 0.24),
    "clear": (587, 1174, 0.38, 0, 0.26),
    "weave": (130, 1040, 0.65, 0.03, 0.27),
    "warp": (800, 420, 0.15, 0, 0.12),
    "leak": (175, 49, 0.42, 0.22, 0.32),
    "kill": (313, 100, 0.08, 0.42, 0.14),
    "regent": (120, 41, 0.91, 0.21, 0.38),
    "shield": (142, 399, 0.53, 0.14, 0.25),
    "victory": (392, 1568, 1.0, 0, 0.28),
    "defeat": (293, 58, 1.0, 0.03, 0.28),
    "shot0": (675, 193, 0.06, 0.18, 0.09),
    "shot1": (142, 37, 0.28, 0.53, 0.22),
    "shot2": (1130, 620, 0.19, 0.04, 0.12),
    "shot3": (370, 95, 0.18, 0.47, 0.15),
    "shot4": (1140, 88, 0.28, 0.28, 0.17),
}


def synth(key, rate, channels):
    start, stop, seconds, noise, volume = TONES[key]
    rng = Random(94)
    buf = array("h")
    phase = 0.0
    length = int(seconds * rate)
    for i in range(length):
        t = i / length
        frequency = start + t * (stop - start)
        if key in ("victory", "clear", "wave", "defeat"):
            notes = (1, 1.25, 1.5, 2) if key != "defeat" else (1, 0.84, 0.75, 0.5)
            frequency = start * notes[int(4 * t)]
        phase += tau * frequency / rate
        wave = (sin(phase) + 0.23 * sin(phase * 2)) * (1 - noise) + noise * rng.uniform(-1, 1)
        envelope = min(1, t * 35) * (1 - t) ** 1.45
        sample = int(26000 * volume * wave * envelope)
        for _ in range(channels):
            buf.append(sample)
    return pg.mixer.Sound(buffer=buf)


class Audio:
    def __init__(self):
        self.sounds = {}
        self.muted = False
        self.last = {}
        try:
            if not pg.mixer.get_init():
                pg.mixer.init(22050, -16, 1, 512)
            rate, fmt, channels = pg.mixer.get_init()
            if fmt == -16:
                self.sounds = {k: synth(k, rate, channels) for k in TONES}
        except (pg.error, OSError):
            self.sounds = {}

    def play(self, key):
        if self.muted or key not in self.sounds:
            return
        now = pg.time.get_ticks()
        if now - self.last.get(key, -100) < 55:
            return
        self.last[key] = now
        try:
            self.sounds[key].play()
        except pg.error:
            self.sounds.clear()

    def toggle(self):
        self.muted = not self.muted
        if self.muted and pg.mixer.get_init():
            pg.mixer.stop()
        self.play("click")
