"""Miniature brass-and-porcelain machines. Each part is drawn at half resolution."""

from functools import lru_cache

import pygame as pg

from assets_gen.ink import CYAN, GOLD, INK, PAPER, jewel, mix
from data.balance import TOWERS

STEEL, LIGHT, DARK = "#60769a", "#c4d8e2", "#313752"


def plinth(s, x, y, r, height, color):
    """An eight-sided column lit from the upper left."""
    top = [
        (x - r + 3, y - 3),
        (x + r - 3, y - 3),
        (x + r, y - 1),
        (x + r, y + 1),
        (x + r - 3, y + 3),
        (x - r + 3, y + 3),
        (x - r, y + 1),
        (x - r, y - 1),
    ]
    for i in (2, 3, 4, 5, 6):
        (a, b), (c, d) = top[i : i + 2]
        paint = mix(color, INK, (0.71, 0.56, 0.35, 0.22, 0.08)[i - 2])
        pg.draw.polygon(s, paint, [(a, b), (c, d), (c, d + height), (a, b + height)])
        pg.draw.line(s, INK, (a, b + height), (c, d + height))
    pg.draw.polygon(s, color, top)
    pg.draw.lines(s, INK, True, top)
    pg.draw.line(s, mix(color, PAPER, 0.53), (x - r + 3, y - 2), (x + r - 3, y - 2))


def strut(s, a, b, color, w=3):
    pg.draw.line(s, INK, a, b, w + 2)
    pg.draw.line(s, color, a, b, w)
    pg.draw.line(s, mix(color, PAPER, 0.65), (a[0], a[1] - 1), (b[0], b[1] - 1))


def gun(s, y, tier, recoil, color, long):
    reach = (16 if long else 11) + tier - 2 * recoil
    for off in (-2, 2) if tier >= 2 and not long else (0,):
        a, b = (18, y + off), (18 + reach, y + off - 3)
        strut(s, a, b, LIGHT if long else STEEL, 2 if long else 3)
        pg.draw.rect(s, INK, (b[0] - 3, b[1] - 2, 5, 5))
        pg.draw.rect(s, color, (b[0] - 2, b[1] - 1, 3, 3))
        s.set_at((b[0] - 2, b[1] - 1), PAPER)
        if recoil:
            jewel(s, (b[0] + 3, b[1]), 4, 3, GOLD)
    if long:
        pg.draw.polygon(s, INK, [(8, y - 4), (18, y - 4), (23, y - 1), (18, y + 5), (11, y + 4)])
        pg.draw.polygon(s, color, [(9, y - 3), (16, y - 3), (21, y - 1), (17, y + 2), (12, y + 2)])
        strut(s, (14, y - 4), (21, y - 5), DARK)
        pg.draw.rect(s, PAPER, (20, y - 6, 2, 3))
        if tier >= 2:
            strut(s, (11, y), (7, y - 6), color, 2)
        if tier == 3:
            strut(s, (16, y + 2), (10, y + 6), GOLD, 2)
    else:
        plinth(s, 16, y - 1, 6, 4, color)
        for x in (12, 15, 18):
            pg.draw.rect(s, INK, (x, y + 1, 2, 3))
        if tier:
            strut(s, (12, y), (12, y - 5), GOLD, 2)
        if tier == 3:
            jewel(s, (17, y - 4), 4, 5, PAPER)


def mortar(s, y, tier, recoil, color):
    x = 19
    y += recoil * 2
    pg.draw.circle(s, INK, (16, y + 1), 8)
    pg.draw.circle(s, color, (16, y + 1), 7)
    strut(s, (15, y), (x + 2, y - 5), STEEL, 8)
    for off in range(tier):
        pg.draw.line(s, GOLD, (14 + off, y - off), (19 + off, y + 4 - off), 2)
    for r, paint in ((6, INK), (5, LIGHT), (4, DARK), (3, INK), (2, color if recoil else "#803744")):
        pg.draw.circle(s, paint, (x + 2, y - 5), r)
    pg.draw.circle(s, INK, (12, y + 3), 4)
    pg.draw.circle(s, GOLD, (12, y + 3), 3)
    pg.draw.circle(s, DARK, (12, y + 3), 1)
    if tier >= 2:
        strut(s, (9, y + 2), (9, y - 6), STEEL, 2)
        pg.draw.rect(s, color, (8, y - 7, 3, 3))
    if recoil:
        jewel(s, (x + 5, y - 10), 4, 5, GOLD)


def spire(s, y, tier, frame, color, kind, flash):
    bob = (0, 1, 0, -1)[frame]
    if kind == 2:
        for side in (-1, 1):
            x = 18 + side * 6
            jewel(s, (x, y - 1 + bob), 3, 4 + tier, mix(color, "#4876db", 0.34))
        jewel(s, (18, y - 4 - bob), 5 + tier, 8 + tier, PAPER if flash else color)
        if tier >= 2:
            pg.draw.ellipse(s, PAPER, (7, y - 7, 23, 6), 1)
    elif kind == 3:
        for offset in (2, -1, -4):
            plinth(s, 18, y + offset, 5, 1, color if offset == -1 else STEEL)
        for side in (-1, 1):
            x = 18 + side * (6 + tier)
            strut(s, (x, y + 2), (x, y - 5 - tier), GOLD, 2)
            if tier >= 1 or flash:
                pg.draw.lines(s, PAPER, False, [(x, y - 6 - tier), (x - side * 4, y - 9), (18, y - 7)])
        jewel(s, (18, y - 8 + bob), 4 + tier, 5 + tier, color)
    else:
        for side in (-1, 1):
            x = 18 + side * (7 + tier)
            strut(s, (18 + side * 4, y + 4), (x, y - 6), GOLD, 2)
            jewel(s, (x, y - 6), 2, 3, color)
        pg.draw.circle(s, INK, (18, y - 4), 8 + tier, 3)
        pg.draw.circle(s, GOLD, (18, y - 4), 7 + tier, 1)
        jewel(s, (18, y - 4 + bob), 4, 6, PAPER if flash else color)
        if tier >= 2:
            pg.draw.line(s, PAPER, (15, y - 4), (21, y - 4))
            pg.draw.line(s, PAPER, (18, y - 7), (18, y - 1))
    if tier == 3:
        for x in (7, 29):
            jewel(s, (x, y - 11 + bob), 2, 3, GOLD)


@lru_cache(maxsize=512)
def turret(kind, tier=0, frame=0, flash=False, left=False):
    s = pg.Surface((40, 38), pg.SRCALPHA)
    color = TOWERS[kind].color
    plinth(s, 18, 31, 10, 2, DARK)
    plinth(s, 18, 29, 10, 2, LIGHT if tier < 3 else GOLD)
    plinth(s, 18, 24 - tier, 7, 5 + tier, STEEL)
    for x in (13, 20):
        pg.draw.rect(s, DARK, (x, 27 - tier, 3, 5 + tier))
        pg.draw.rect(s, color, (x, 27 - tier, 2, 3 + tier))
    for n in range(tier):
        pg.draw.rect(s, GOLD, (15 + 3 * n, 33, 2, 2))
    plinth(s, 18, 23 - tier, 8, 2, color)
    y = 20 - tier
    if kind in (0, 4):
        gun(s, y, tier, int(flash), color, kind == 4)
    elif kind == 1:
        mortar(s, y, tier, int(flash), color)
    else:
        spire(s, y, tier, frame, color, kind, flash)
    if tier:
        for x in (9, 27):
            pg.draw.rect(s, INK, (x - 1, 26, 3, 6))
            pg.draw.rect(s, GOLD if tier == 3 else LIGHT, (x - 1, 26, 2, 4))
    if left:
        s = pg.transform.flip(s, True, False)
    return pg.transform.scale_by(s, 2)


@lru_cache(maxsize=16)
def gate(core, frame):
    s = pg.Surface((42, 46), pg.SRCALPHA)
    color = CYAN if core else "#ff635d"
    plinth(s, 21, 39, 13, 3, DARK)
    plinth(s, 21, 37, 12, 2, LIGHT)
    for off in (-1, 1):
        x = 21 + off * 10
        plinth(s, x, 22, 4, 14, STEEL)
        plinth(s, x, 20, 5, 2, GOLD if core else DARK)
        jewel(s, (x, 16), 3, 6, color)
        pg.draw.rect(s, color, (x - 1, 25, 2, 8))
    y = 23 + (0, 1, 0, -1)[frame]
    if core:
        jewel(s, (21, y), 8, 14, color)
        jewel(s, (21, y), 3, 6, PAPER)
        pg.draw.ellipse(s, PAPER, (7, 24, 29, 7), 1)
    else:
        for r, paint in ((12, INK), (11, DARK), (10, color), (8, "#802e50"), (6, INK)):
            pg.draw.ellipse(s, paint, (21 - r, y - r, 2 * r + 1, 2 * r + 7))
        for i in range(2):
            xx = 16 + i * 5 + (frame % 2)
            pg.draw.lines(s, PAPER, False, [(xx, y - 1), (xx + 3, y + 3), (xx, y + 7)], 2)
    return pg.transform.scale_by(s, 2)
