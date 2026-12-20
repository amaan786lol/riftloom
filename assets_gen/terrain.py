"""Baked floating islands, carved roads, clouds and layered mountain skies."""

from functools import lru_cache
from math import cos, sin
from random import Random

import pygame as pg

from assets_gen.ink import CYAN, INK, PAPER, jewel, mix
from data.lands import LANDS
from game.board import DX, DY, SKEW, Board, project

WIDTH, HEIGHT = 1152, 648
BOARD_W = 844


def cloud(s, x, y, size, color, shadow, rng):
    for _ in range(10):
        cx = x + rng.randint(-size, size)
        r = rng.randint(max(1, size // 6), size // 2)
        pg.draw.circle(s, color, (cx, y), r, draw_top_right=True, draw_top_left=True)
        pg.draw.rect(s, color, (cx - r * 2, y - 1, 4 * r, 2))
    for _ in range(7):
        pg.draw.rect(
            s, shadow, (x + rng.randint(-size, size), y + rng.randint(1, 5), rng.randint(4, size), 2)
        )


@lru_cache(maxsize=6)
def sky(index, title=False):
    rng = Random(20 + index)
    top, haze, sun, far, near = LANDS[index].palette[:5]
    s = pg.Surface((576, 324))
    for y in range(324):
        color = mix(top, haze, (y // 3 * 3) / (174 if title else 129))
        pg.draw.line(s, color, (0, y), (575, y))
    if index == 2 or title:
        for _ in range(95):
            x, y = rng.randrange(576), rng.randrange(160)
            s.set_at((x, y), PAPER)
            if rng.random() < 0.15:
                pg.draw.line(s, PAPER, (x - 1, y), (x + 1, y))
                pg.draw.line(s, PAPER, (x, y - 1), (x, y + 1))
    sun_x, sun_y, r = (434, 123, 84) if title else (331, 76, 37)
    for k in (4, 3, 2, 1, 0):
        tint = mix(sun, haze, 0.08) if k == 0 else mix(mix(top, haze, 0.55), sun, 0.65 - k * 0.12)
        pg.draw.circle(s, tint, (sun_x, sun_y), r + k * (6 if title else 3))
    for _ in range(22):
        y = rng.randrange(45, 193)
        cloud(
            s, rng.randrange(576), y, rng.randint(12, 40), mix(haze, sun, 0.37), mix(haze, far, 0.24), rng
        )
    for level, paint in enumerate((mix(haze, far, 0.65), far, near, mix(near, INK, 0.48))):
        base = 151 + level * 34
        for x in range(-80, 650, 35):
            h = rng.randint(24, 75)
            tx = x + rng.randint(-16, 16)
            y = base - h
            points = [(x - 61, base), (tx - 10, y + 15), (tx, y), (tx + 14, y + 9), (x + 69, base)]
            pg.draw.polygon(s, paint, points)
            pg.draw.polygon(
                s,
                mix(paint, haze, 0.16),
                [
                    points[0],
                    points[1],
                    points[2],
                    (tx + 3, y + 18),
                    (tx - 7, y + 14),
                    (tx - 18, base - 13),
                ],
            )
            if level < 2:
                pg.draw.polygon(
                    s,
                    mix(paint, sun, 0.38),
                    [
                        points[2],
                        (tx + 11, y + 7),
                        (tx + 1, y + 5),
                        (tx - 2, y + 11),
                        (tx - 3, y + 7),
                        (tx - 9, y + 12),
                    ],
                )
            if level > 1:
                for n in range(9):
                    px, py = tx + n * 3, y + int(n * 2.3)
                    pg.draw.polygon(
                        s, paint, [(px - 4, py + 5), (px, py - rng.randint(3, 14)), (px + 4, py + 6)]
                    )
        pg.draw.rect(s, paint, (0, base, 576, 324 - base))
    for _ in range(9):
        x, y = rng.randrange(576), rng.randrange(95, 271)
        w = rng.randint(7, 24)
        pg.draw.polygon(
            s, near, [(x - w, y), (x + w, y), (x + 4, y + w), (x, y + w + 8), (x - 9, y + w // 2)]
        )
        pg.draw.ellipse(s, far, (x - w, y - 4, 2 * w, 7))
        for _ in range(3):
            xx = x + rng.randint(-w // 2, w // 2)
            pg.draw.rect(s, near, (xx, y - rng.randint(4, 16), 4, 14))
    if title:
        for x in range(375):
            alpha = max(0.0, min(0.90, 1.5 - x / 247))
            if alpha:
                for y in range(324):
                    s.set_at((x, y), mix(s.get_at((x, y)), "#10213d", alpha))
    return pg.transform.scale_by(s, 2)


def corners(cell, margin=0):
    x, y = project(cell)
    hw, hh = DX / 2 - margin, DY / 2 - margin
    slant = SKEW * hh / DY
    return [
        (round(x - hw + slant), round(y - hh)),
        (round(x + hw + slant), round(y - hh)),
        (round(x + hw - slant), round(y + hh)),
        (round(x - hw - slant), round(y + hh)),
    ]


def cliff(s, points, depth, stone, grass, light, rng):
    _, b, c, d = points
    for left, right, side in ((d, c, 0), (c, b, 1)):
        x, y = left
        u, v = right
        paint = mix(stone, INK, 0.12 + 0.28 * side)
        pg.draw.polygon(
            s,
            paint,
            [
                left,
                right,
                (u, v + depth - 8),
                (u - 6, v + depth),
                (x + 6, y + depth),
                (x, y + depth - 10),
            ],
        )
        pg.draw.line(s, INK, (u, v), (u, v + depth - 8), 2)
    x, y = d
    for dx in range(0, DX - 3, 5):
        paint = mix(stone, INK, rng.uniform(0, 0.48))
        h = rng.randint(depth // 2, depth - 3)
        pg.draw.rect(s, paint, (x + dx, y, 5, h))
        pg.draw.rect(s, mix(stone, light, 0.20), (x + dx, y, 2, h // 2))
    for dx in range(0, DX - 2, 4):
        h = rng.randint(4, 14)
        pg.draw.rect(s, grass, (x + dx, y, 4, h))
        pg.draw.rect(s, light, (x + dx, y, 4, h // 3))
    if rng.random() < 0.45:
        for dx in (7, 11, 15):
            h = rng.randint(17, depth)
            pg.draw.line(s, grass, (x + dx, y), (x + dx, y + h), 2)
            for dy in range(9, h, 6):
                pg.draw.rect(s, light, (x + dx - 2, y + dy, 4, 3))


def pine(s, x, y, h, index, rng):
    deep, green, lime = (
        ("#154458", "#208477", "#87cf65"),
        ("#7a3444", "#d44c32", "#ffbc4f"),
        ("#243873", "#426698", "#ceffff"),
    )[index]
    pg.draw.rect(s, INK, (x - 3, y - h // 2, 7, h // 2))
    pg.draw.rect(s, "#bb7653", (x - 2, y - h // 2, 2, h // 2))
    for i in range(3):
        w = int(h * (0.33 - i * 0.055))
        bottom = y - 6 - i * h // 5
        tip = bottom - int(h * 0.52)
        pg.draw.polygon(
            s,
            deep,
            [
                (x - w, bottom - 3),
                (x, tip),
                (x + w, bottom - 1),
                (x + 6, bottom + 3),
                (x - 1, bottom + 1),
                (x - 5, bottom + 4),
            ],
        )
        pg.draw.polygon(
            s,
            green,
            [
                (x - w + 1, bottom - 5),
                (x, tip),
                (x + w - 4, bottom - 7),
                (x + 3, bottom - 8),
                (x, bottom - 3),
                (x - 4, bottom - 7),
            ],
        )
        pg.draw.polygon(
            s,
            lime,
            [(x - w + 3, bottom - 8), (x, tip), (x + 1, tip + 9), (x - 3, tip + 7), (x - 4, bottom - 11)],
        )
        for _ in range(4):
            pg.draw.rect(s, deep, (x + rng.randint(0, w // 2), bottom - rng.randint(0, 8), 3, 3))


def obstacle(s, cell, index, rng):
    x, y = project(cell)
    h = rng.randrange(31, 56)
    pg.draw.ellipse(s, "#1e284850", (x - 16, y - 5, 39, 16))
    if index != 1 and rng.random() < 0.73:
        pine(s, x + 1, y + 6, h, index, rng)
        pine(s, x - 11, y + 10, 26, index, rng)
    else:
        stone = ("#797e93", "#933e51", "#6274ac")[index]
        for dx, dy, w, height in ((5, 2, 10, h - 10), (-9, 7, 8, h // 2), (12, 10, 6, h // 3)):
            a, b = x + dx, y + dy
            pg.draw.polygon(
                s,
                stone,
                [
                    (a - w, b),
                    (a - w, b - height + 7),
                    (a + 1, b - height),
                    (a + w, b - height + 4),
                    (a + w, b - 2),
                    (a, b + 2),
                ],
            )
            pg.draw.polygon(
                s,
                mix(stone, INK, 0.48),
                [(a + 1, b - height), (a + w, b - height + 4), (a + w, b - 2), (a + 1, b + 2)],
            )
            pg.draw.polygon(
                s,
                mix(stone, PAPER, 0.48),
                [
                    (a - w, b - height + 7),
                    (a, b - height - 1),
                    (a + w, b - height + 4),
                    (a, b - height + 8),
                ],
            )
            pg.draw.line(s, mix(stone, PAPER, 0.24), (a - w + 1, b - height + 7), (a - w + 1, b - 5), 2)
        if index != 0:
            jewel(s, (x - 3, y + 2), 4, 10, ("#89eee6", "#ff9545", CYAN)[index])


def road(s, board, rng):
    road_color = board.land.palette[8]
    shadow = mix(road_color, INK, 0.56)
    highlight = mix(road_color, PAPER, 0.42)
    edges = [(project(a), project(b)) for a, bs in board.next_cells.items() for b in sorted(bs)]
    for width, paint, offset in ((39, shadow, 3), (37, highlight, 0), (33, road_color, 1)):
        for (x, y), (u, v) in edges:
            pg.draw.line(s, paint, (x, y + offset), (u, v + offset), width)
            pg.draw.circle(s, paint, (x, y + offset), width // 2)
            pg.draw.circle(s, paint, (u, v + offset), width // 2)
    for cell in sorted(board.roads):
        x, y = project(cell)
        for _ in range(11):
            xx, yy = x + rng.randint(-13, 10), y + rng.randint(-11, 11)
            paint = rng.choice((highlight, mix(road_color, INK, 0.12)))
            pg.draw.rect(s, paint, (xx, yy, rng.choice((2, 3, 6)), 2))
        if cell not in board.next_cells:
            continue
        for dest in sorted(board.next_cells[cell]):
            dx, dy = dest[0] - cell[0], dest[1] - cell[1]
            a, b = x + dx * 17 - dy * 2, y + dy * 15
            pg.draw.line(
                s, mix(road_color, INK, 0.16), (a - 14 * dy, b + 14 * dx), (a + 14 * dy, b - 14 * dx), 2
            )
            if len(board.next_cells[cell]) > 1 or sum(cell) % 4 == 0:
                paint = mix(road_color, INK, 0.35)
                pg.draw.lines(
                    s,
                    paint,
                    False,
                    [
                        (a - dx * 4 - dy * 5, b - dy * 4 + dx * 5),
                        (a + dx * 2, b + dy * 2),
                        (a - dx * 4 + dy * 5, b - dy * 4 - dx * 5),
                    ],
                    3,
                )


@lru_cache(maxsize=3)
def island(index):
    board = Board(index)
    rng = Random(53 + index)
    s = pg.Surface((BOARD_W, HEIGHT), pg.SRCALPHA)
    grass, light, deep, _, stone = board.land.palette[5:]
    tiles = sorted(board.tiles, key=lambda c: (c[1], c[0]))
    for cell in tiles:
        x, y = project(cell)
        corners_here = corners(cell)
        cliff(s, corners_here, rng.randint(37, 55), stone, deep, grass, rng)
        base = mix(grass, light, rng.uniform(0.04, 0.24))
        pg.draw.polygon(s, base, corners_here)
        pg.draw.lines(s, mix(grass, deep, 0.34), True, corners_here, 1)
        pg.draw.line(s, mix(grass, light, 0.65), *corners_here[:2], 2)
        for _ in range(12):
            xx, yy = x + rng.randint(-19, 16), y + rng.randint(-16, 16)
            tint = mix(base, rng.choice((deep, light)), rng.uniform(0.18, 0.58))
            pg.draw.rect(s, tint, (xx, yy, rng.choice((2, 4, 5)), 2))
        if cell not in board.roads:
            for _ in range(rng.randint(0, 3)):
                xx, yy = x + rng.randint(-17, 17), y + rng.randint(-13, 13)
                pg.draw.line(s, deep, (xx - 2, yy - 2), (xx + 1, yy + 1), 2)
                pg.draw.line(s, deep, (xx + 1, yy + 1), (xx + 3, yy - 3), 2)
                if rng.random() < 0.24:
                    pg.draw.rect(s, rng.choice((PAPER, "#ffca58", "#f48287")), (xx - 1, yy - 5, 4, 3))
    road(s, board, rng)
    for cell in sorted(board.land.rocks, key=lambda c: c[1]):
        obstacle(s, cell, index, rng)
    return s


def particles(s, time, width, count=35):
    for i in range(count):
        x = int((i * 79 + time * (6 + i % 9) + sin(time + i) * 5) % width)
        y = int((i * 117 - time * (7 + i % 6)) % HEIGHT)
        r = 2 + (sin(time * 3 + i) > 0.88) * 2
        if cos(time + i) > -0.3:
            pg.draw.rect(s, PAPER if i % 2 else CYAN, (x, y, r, r))


def falls(s, index, time):
    """Small waterfalls on the exposed edge, below the playable rows."""
    palettes = (
        ("#126887", "#53cfcb", "#bdfff1"),
        ("#9b3745", "#ff8138", "#ffe893"),
        ("#3a55ad", "#6ccefc", "#e2fcff"),
    )
    dark, mid, light = palettes[index]
    slots = ((4, 10), (3, 7), (5, 11))[index]
    for col in slots:
        x, y = project((col, 10))
        y += 20
        pg.draw.rect(s, dark, (x - 9, y, 19, 62))
        for n in range(4):
            u = x - 7 + 4 * n
            pg.draw.rect(s, mid, (u, y, 3, 61))
            for j in range(3):
                v = y + (int(time * (48 + n * 6)) + j * 19 + n * 17) % 58
                pg.draw.rect(s, light, (u, v, 2, 6))
        pg.draw.ellipse(s, mid, (x - 10, y - 2, 21, 4))
        pg.draw.line(s, light, (x - 6, y - 1), (x + 6, y - 1), 2)
