"""Layered title illustration. The large island and the orbital rings move separately."""

from functools import lru_cache
from math import cos, sin, tau
from random import Random

import pygame as pg

from assets_gen.ink import CYAN, GOLD, INK, PAPER, jewel, lettering, mix
from assets_gen.terrain import particles, pine, sky
from assets_gen.turrets import plinth

BRASS = "#c6783f"


@lru_cache(maxsize=1)
def logo():
    mask = lettering("RIFTLOOM", "#ffffff", 1, 1)
    letters = pg.Surface((mask.get_width() * 13 + 6, 108), pg.SRCALPHA)
    shape = pg.transform.scale_by(mask, 13)
    for dx in (0, 3):
        letters.blit(shape, (dx, 0))
    dest = pg.Surface((letters.get_width() + 24, 134), pg.SRCALPHA)
    for dy, paint in ((23, INK), (18, "#1c4662"), (15, "#2c8290"), (10, PAPER)):
        art = letters.copy()
        for row in range(91):
            color = paint
            if dy == 10:
                if row <= 7:
                    color = "#ffffff"
                elif row > 81:
                    color = "#e8944f"
                elif row > 51:
                    color = GOLD
            art.fill(color, (0, row, art.get_width(), 1), pg.BLEND_RGBA_MULT)
        if dy == 23:
            for offset in ((0, -17), (-5, -17), (5, -17), (0, 5), (-5, 5), (5, 5), (-5, -5), (5, -5)):
                dest.blit(art, (11 + offset[0], dy + offset[1]))
        dest.blit(art, (11, dy))
    return dest


def pennant(s, x, y, side):
    pg.draw.line(s, INK, (x, y - 52), (x, y), 3)
    pg.draw.line(s, GOLD, (x - 1, y - 52), (x - 1, y))
    jewel(s, (x, y - 53), 3, 5, GOLD)
    pts = [
        (x, y - 49),
        (x + 17 * side, y - 53),
        (x + 30 * side, y - 47),
        (x + 20 * side, y - 43),
        (x + 28 * side, y - 34),
        (x + 14 * side, y - 37),
        (x, y - 33),
    ]
    pg.draw.polygon(s, "#bc3b51", pts)
    pg.draw.lines(s, INK, True, pts)
    pg.draw.lines(s, "#ff9271", False, pts[:3], 2)
    jewel(s, (x + 10 * side, y - 43), 3, 6, GOLD)


@lru_cache(maxsize=1)
def citadel():
    s = pg.Surface((254, 255), pg.SRCALPHA)
    rng = Random(19)
    # A tapered mass of basalt columns and hanging roots.
    for x in range(15, 235, 9):
        top = 74 + int(9 * cos(x * 0.055))
        h = int((123 - abs(x - 125) * 0.82) * rng.uniform(0.65, 1.3))
        tint = mix("#394265", INK, rng.random() * 0.85)
        pg.draw.polygon(
            s, tint, [(x, top), (x + 13, top), (x + 10, top + h), (x + 5, top + h + 9), (x, top + h)]
        )
        pg.draw.rect(s, mix(tint, "#737596", 0.42), (x, top, 4, h // 2))
        pg.draw.rect(s, "#28877c", (x, top, 10, rng.randint(12, 31)))
        pg.draw.line(s, "#65b374", (x, top), (x, top + rng.randint(12, 40)), 2)
    for x, y in ((56, 92), (62, 91), (184, 92)):
        for i, color in enumerate(("#185f84", "#2fbdbd", "#8debd6")):
            h = rng.randint(82, 145)
            pg.draw.rect(s, color, (x + i * 2, y, 2, h))
            for dy in range(0, h, 13):
                pg.draw.rect(s, PAPER, (x + i * 2, y + dy, 1, rng.randint(2, 6)))
    pg.draw.ellipse(s, "#1a565a", (10, 54, 232, 47))
    pg.draw.ellipse(s, "#60bb76", (10, 51, 232, 44))
    for _ in range(150):
        x = rng.randint(24, 226)
        y = rng.randint(63, 89)
        pg.draw.rect(s, rng.choice(("#b4e678", "#32756b", "#419975")), (x, y, 4, 2))
    for x, y, h in ((33, 74, 43), (50, 70, 62), (215, 69, 57), (226, 74, 39), (197, 77, 43)):
        pine(s, x, y, h, 0, rng)
    for side in (-1, 1):
        x = 127 + side * 54
        pennant(s, x, 65, side)
        for dx in (-11, 0, 11):
            a = x + dx
            height = 24 if dx == 0 else 14
            plinth(s, a, 76 - height, 7, height, "#a5c7d1")
            plinth(s, a, 74 - height, 8, 3, GOLD)
            if dx == 0:
                jewel(s, (a, 48), 4, 8, CYAN)
    for r, y in ((48, 79), (43, 74), (38, 69), (34, 64)):
        plinth(s, 127, y, r, 6, "#7b97b0")
    for dx in range(-25, 26, 10):
        plinth(s, 127 + dx, 37, 5, 25, "#47658c")
        pg.draw.rect(s, CYAN, (126 + dx, 41, 2, 19))
    for y, r, paint in (
        (59, 32, GOLD),
        (51, 29, "#385073"),
        (39, 31, BRASS),
        (35, 34, GOLD),
        (30, 36, "#7896ad"),
        (26, 34, GOLD),
        (22, 31, "#263754"),
        (19, 27, CYAN),
    ):
        plinth(s, 127, y, r, 4, paint)
    for side in (-1, 1):
        x = 127 + side * 28
        pg.draw.polygon(s, INK, [(x - 5, 25), (x, 0), (x + 5, 25)])
        pg.draw.polygon(s, GOLD, [(x - 3, 24), (x, 4), (x + 3, 24)])
        for i in range(2):
            pine(s, 127 + side * (36 + i * 44), 89 - i * 4, 29 + i * 7, 0, rng)
    jewel(s, (127, 48), 10, 14, BRASS)
    jewel(s, (127, 48), 6, 10, CYAN)
    for i in range(7):
        pg.draw.rect(s, "#4d607d", (107 - i, 79 + i * 3, 41 + i * 2, 4))
        pg.draw.line(s, "#9cbbcd", (107 - i, 79 + i * 3), (147 + i, 79 + i * 3))
    return pg.transform.scale_by(s, 2)


def draw_cover(s, time):
    s.blit(sky(2, True), (0, 0))
    x, y = 867, 218 + round(7 * sin(time * 1.8))
    s.blit(citadel(), (x - 254, 342 + round(4 * sin(time))))
    for side in (-1, 1):
        points = []
        for n in range(81):
            a = n * tau / 80
            points.append((x + round(134 * cos(a)), y + round(44 * sin(a) + side * 64 * cos(a))))
        pg.draw.lines(s, INK, True, points, 8)
        pg.draw.lines(s, BRASS, True, points, 5)
        pg.draw.lines(s, GOLD, True, points, 2)
        for n in range(4):
            center = points[(round(time * 12) * side + n * 20) % 80]
            jewel(s, center, 7, 11, PAPER if n % 2 else CYAN)
    pg.draw.line(s, CYAN, (x, y), (x, 384), 7)
    pg.draw.line(s, PAPER, (x, y), (x, 384), 3)
    for w, h, color in (
        (64, 120, INK),
        (59, 115, BRASS),
        (54, 110, GOLD),
        (48, 99, "#18baae"),
        (25, 55, "#166083"),
        (16, 36, CYAN),
        (6, 20, PAPER),
    ):
        jewel(s, (x, y), w, h, color)
    for side in (-1, 1):
        jewel(s, (x + side * 84, y - 84 + round(9 * sin(time * 2 + side))), 9, 21, CYAN)
    particles(s, time, 1152, 66)
    s.blit(logo(), (46, 128))
