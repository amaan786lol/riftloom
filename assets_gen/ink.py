"""A tiny proportional bitmap typeface and shared pixel drawing tools."""

from functools import lru_cache

import pygame as pg

INK = "#10172b"
PAPER = "#fff2cf"
GOLD = "#ffcc67"
CYAN = "#62f3df"
RED = "#ff847d"
MUTED = "#a1bad1"
LINE = "#38516a"
PANEL = "#18263e"

# Five bits across each row, seven rows per character. Trim unused columns.
_ROWS = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (15, 16, 16, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (15, 16, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (7, 2, 2, 2, 2, 2, 7),
    "J": (7, 1, 1, 1, 1, 17, 14),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (2, 6, 2, 2, 2, 2, 7),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 16, 30, 1, 1, 30),
    "6": (14, 16, 16, 30, 17, 17, 14),
    "7": (31, 1, 1, 2, 4, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 1, 14),
    ".": (0, 0, 0, 0, 0, 3, 3),
    ",": (0, 0, 0, 0, 3, 1, 2),
    ":": (0, 3, 3, 0, 3, 3, 0),
    "-": (0, 0, 0, 15, 0, 0, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    "/": (1, 1, 2, 4, 8, 16, 16),
    "%": (17, 2, 2, 4, 8, 8, 17),
    "!": (1, 1, 1, 1, 1, 0, 1),
    "'": (1, 1, 0, 0, 0, 0, 0),
    "?": (14, 17, 1, 2, 4, 0, 4),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "<": (1, 2, 4, 8, 4, 2, 1),
    "(": (1, 2, 4, 4, 4, 2, 1),
    ")": (4, 2, 1, 1, 1, 2, 4),
    " ": (0,) * 7,
}


def mix(a, b, t):
    return pg.Color(a).lerp(pg.Color(b), max(0.0, min(1.0, t)))


@lru_cache(maxsize=64)
def glyph(char):
    rows = _ROWS.get(char, _ROWS["?"])
    coords = [(x, y) for y, row in enumerate(rows) for x in range(5) if row & (16 >> x)]
    if not coords:
        return (), 3
    left = min(x for x, y in coords)
    right = max(x for x, y in coords)
    return [(x - left, y) for x, y in coords], right - left + 1


@lru_cache(maxsize=1024)
def lettering(value, color=PAPER, scale=2, spacing=1):
    letters = [glyph(ch) for ch in value.upper()]
    width = sum(w + spacing for _, w in letters) - spacing
    s = pg.Surface((max(1, width), 7), pg.SRCALPHA)
    x = 0
    for pixels, w in letters:
        for dx, dy in pixels:
            s.set_at((x + dx, dy), color)
        x += w + spacing
    return pg.transform.scale_by(s, scale)


@lru_cache(maxsize=512)
def _squeeze(value, color, scale, width):
    return pg.transform.scale(lettering(value, color, scale), (width, 7 * scale))


def text(s, value, x, y, color=PAPER, scale=2, align="left", limit=0):
    """Text is aligned vertically at its centre."""
    value = str(value)
    img = lettering(value, color, scale)
    if limit and img.get_width() > limit:
        img = _squeeze(value, color, scale, limit)
    if align == "center":
        x -= img.get_width() // 2
    elif align == "right":
        x -= img.get_width()
    s.blit(img, (round(x), round(y) - img.get_height() // 2))


def jewel(surface, center, w, h, color):
    x, y = center
    top, left, right, low = (x, y - h), (x - w, y), (x + w, y), (x, y + h)
    middle = (x - w // 4, y - h // 6)
    pg.draw.polygon(surface, mix(color, INK, 0.4), [top, right, low, left])
    pg.draw.polygon(surface, color, [top, right, middle])
    pg.draw.polygon(surface, mix(color, "white", 0.64), [top, left, middle])
    pg.draw.polygon(surface, mix(color, "white", 0.18), [left, middle, low])
    pg.draw.lines(surface, INK, True, [top, right, low, left])


def stamp(surface, pattern, palette, x, y):
    for row, line in enumerate(pattern):
        for col, key in enumerate(line):
            if key in palette:
                surface.set_at((x + col, y + row), palette[key])
