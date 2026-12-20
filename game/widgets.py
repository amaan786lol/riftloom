"""Pixel-cut panels and a clickable region list rebuilt by each UI pass."""

from functools import lru_cache

import pygame as pg

from assets_gen.ink import CYAN, GOLD, INK, LINE, MUTED, PANEL, PAPER, jewel, mix, text
from assets_gen.terrain import HEIGHT, WIDTH

RAISED = "#243953"
DIM = "#627991"


def panel(s, bounds, fill=PANEL, edge=LINE, cut=6):
    r = pg.Rect(bounds)
    x, y, w, h = r
    a, b = x + w - 1, y + h - 1
    shape = [
        (x + cut, y),
        (a - cut, y),
        (a, y + cut),
        (a, b - cut),
        (a - cut, b),
        (x + cut, b),
        (x, b - cut),
        (x, y + cut),
    ]
    pg.draw.polygon(s, fill, shape)
    pg.draw.lines(s, edge, True, shape, 2)
    return r


@lru_cache(maxsize=4)
def veil(alpha):
    s = pg.Surface((WIDTH, HEIGHT))
    s.fill("#080f23")
    s.set_alpha(alpha)
    return s


class Controls:
    def __init__(self, surface, app):
        self.s = surface
        self.app = app
        self.zones = []

    def zone(self, key, rect, enabled=True):
        r = pg.Rect(rect)
        if enabled:
            self.zones.append((key, r))
        return bool(enabled and r.collidepoint(self.app.mouse))

    def button(self, key, rect, label, accent=None, enabled=True, scale=2):
        r = pg.Rect(rect)
        active = self.zone(key, r, enabled)
        fg = INK if accent else PAPER
        fill = accent or RAISED
        edge = mix(accent, PAPER, 0.52) if accent else LINE
        if active:
            fill = mix(fill, PAPER, 0.22 if accent else 0.11)
            edge = PAPER if accent else CYAN
        if not enabled:
            fill, edge, fg = "#162339", "#293d53", DIM
        panel(self.s, r.move(0, 3), INK, INK)
        panel(self.s, r, fill, edge)
        pg.draw.line(
            self.s, mix(fill, INK, 0.34), (r.left + 5, r.bottom - 4), (r.right - 5, r.bottom - 4), 3
        )
        text(self.s, label, r.centerx, r.centery - 1, fg, scale, "center", r.width - 14)
        return active

    def header(self, title, sub):
        text(self.s, title, 576, 62, PAPER, 5, "center", 1020)
        text(self.s, sub, 576, 109, MUTED, 2, "center")
        self.button("back", (35, 35, 121, 46), "< Back")

    def dialog(self, title, sub, color=GOLD):
        self.s.blit(veil(174), (0, 0))
        panel(self.s, (307, 89, 538, 475), INK, LINE, 15)
        panel(self.s, (316, 98, 520, 457), PANEL, color, 12)
        jewel(self.s, (576, 99), 16, 23, color)
        text(self.s, title, 576, 164, color, 5, "center", 470)
        text(self.s, sub, 576, 216, PAPER, 2, "center", 480)
