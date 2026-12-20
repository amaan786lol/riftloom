"""Silhouettes, animation cels and palette ramps for the eight road creatures."""

from functools import lru_cache

import pygame as pg

from assets_gen.ink import GOLD, INK, PAPER, jewel, mix, stamp

SKINS = {
    "dash": (
        "#ff864e",
        (
            "...##....##.....",
            "##.#l#..#l#.....",
            "#l##lm##lm####..",
            ".#lmmlmmlllmmd#.",
            "..#mmllmm####dd#",
            "##dmmmd##ew#e###",
            "#mmddmd#eww#ew#.",
            ".##ddddd######..",
            "...##########...",
        ),
    ),
    "tank": (
        "#899fca",
        (
            "......########........",
            "...###lllllllm###.....",
            "..#lllmm##mmmmlmm#....",
            ".#lmmm##ll##mmm#md#...",
            ".#mmm#lmmmmd##m#dd####",
            "#lmm#lmmmmmmmd##d#llm#",
            "#mm#mm##mmm##md#d#ddd#",
            "#md###dd###dd###d#ee##",
            "#d#lm#ddddddd#lm#dddm#",
            ".#lmmm#ddddd#lmmm####.",
            ".#mmmm#######mmmm#....",
            "..#dd#.......#dd#.....",
            "...##.........##......",
        ),
    ),
    "guard": (
        "#ff5069",
        (
            ".....#####.......",
            "....#llmmm##.....",
            "...#lmm##mm#.....",
            "...#lm#..#m#.....",
            "....#########....",
            "...#llllmlmmd#...",
            "...#lmmmmlmmm#...",
            "..#md#######d#...",
            ".####deeeeedd##..",
            "#lllm##ddldd#lm#.",
            "#lmmlm#mdldm#mm#.",
            "#lmell#mmmmm#dd#.",
            "#mmmmm#dddd####..",
            ".#mdm########....",
            "..###............",
        ),
    ),
    "wing": (
        "#b47aff",
        (
            "......##........",
            ".....#ll##......",
            "####.#lmml###...",
            "#llm##lmmlll##..",
            ".#mmmmlmm###dm#.",
            "..##mdmd#wee###.",
            ".#lm##ddd#####..",
            ".###..###mm#....",
            ".........##.....",
        ),
    ),
    "pod": (
        "#6fdd54",
        (
            "..###.....###...",
            "..#lm#####mm#...",
            "...#mmmdmmm#....",
            "..##lllllmm##...",
            ".#lwwllmmmmlm#..",
            ".#llmmmmlmmmm#..",
            "#lmmmmmm#####m#.",
            "#lmmmmd#ew#ew##.",
            "#mmddmm#ew#ew##.",
            ".#dmddd######d#.",
            "..##dddmmddd##..",
            "....########....",
        ),
    ),
    "bit": (
        "#b3f661",
        (
            "...###...",
            "..#llm#..",
            ".#lwmmm#.",
            "#lmm###m#",
            "#mm#we#d#",
            ".#dd###d#",
            "..######.",
        ),
    ),
    "heal": (
        "#4ddbb6",
        (
            "......###......",
            ".....#lll#.....",
            "....#lmlmm#....",
            "...#lmmlmmm#...",
            "...#lm###md#...",
            "..#lm#eee#md#..",
            "..#ld#w#w#md#..",
            "...#dd###dd#...",
            "..#llmd#dmll#..",
            ".#lmmmlwlmmmd#.",
            ".#lmdmlwlmdmd#.",
            "#lmd#mlwlmd#dd#",
            "###.#mdwdm#.###",
            "...#mdmmmdd#...",
            "...#########...",
        ),
    ),
    "boss": (
        "#db5268",
        (
            "...##.................##...",
            "..#lg#...#...#...#...#gl#..",
            "..#lm#..#g#.#g#.#g#..#ml#..",
            "#.#mm#..#ggggggggg#..#mm#.#",
            "#g#dm##.#ggggegggg#.##md#g#",
            "#lg#dmm#############mmd#gl#",
            ".#lg##mmmlllllllmmmdd##gl#.",
            "..#gg#lmmlmmgmmmmlmm#ggg#..",
            "...###lmm###g###mmml####...",
            "..#ll#lm#eeeeeee#dmm#llm#..",
            ".#lmmd#l#ww###ww#lm#dmmmd#.",
            "#gmmmmd##ee###ee###dmmmmmg#",
            "#lgmmd#md###g###mdmd#mmggm#",
            "#mmggg#lmmmgwgmmmmlm#ggmmd#",
            ".#ddd#llmdmgwgmdmmll#dddd#.",
            ".#lmm#mdmdmgwgmdmmdm#mlmd#.",
            ".#gmd#dddmmgggmmmddd#dmmg#.",
            "..###.#ggggggggggggg#.###..",
            "......#mmmd#####dmmm#......",
            "......#ddd#.....#ddd#......",
            ".......###.......###.......",
        ),
    ),
}
HEIGHTS = {"dash": 26, "tank": 34, "wing": 34, "guard": 38, "pod": 30, "bit": 18, "heal": 46, "boss": 58}


@lru_cache(maxsize=128)
def creature(kind, frame=0, flash=False):
    color, rows = SKINS[kind]
    palette = {
        "#": INK,
        "l": mix(color, PAPER, 0.6),
        "m": color,
        "d": mix(color, "#331739", 0.55),
        "e": "#ffcd54",
        "w": "#ffffff",
        "g": GOLD,
    }
    if flash:
        palette = {k: mix(v, "white", 0.62) if k != "#" else v for k, v in palette.items()}
    s = pg.Surface((36, 36), pg.SRCALPHA)
    x = (36 - len(rows[0])) // 2
    bob = (0, 1, 0, -1)[frame]
    y = 31 - len(rows) + bob
    if kind == "wing":
        for side in (-1, 1):
            tip = 18 + 16 * side, y - 3 - 4 * bob
            joint = 18 + 9 * side, y - 5 - 2 * bob
            wing = [
                (18, y + 4),
                joint,
                tip,
                (18 + 11 * side, y + 6),
                (18 + 9 * side, y + 4),
                (18 + 6 * side, y + 9),
            ]
            pg.draw.polygon(s, palette["m"], wing)
            pg.draw.lines(s, INK, True, wing)
            pg.draw.line(s, palette["l"], joint, (18, y + 4), 2)
            pg.draw.line(s, palette["d"], joint, (18 + 11 * side, y + 5))
    elif kind == "heal":
        pg.draw.ellipse(s, GOLD, (12, y - 6, 13, 4), 1)
        pg.draw.line(s, INK, (27, y + 2), (27, y + 14), 2)
        jewel(s, (27, y + 3), 3, 4, GOLD)
        pg.draw.line(s, "white", (25, y + 3), (29, y + 3))
        pg.draw.line(s, "white", (27, y + 1), (27, y + 5))
    elif kind in ("guard", "dash", "tank", "boss"):
        for i in (-1, 1):
            leg = 18 + i * (len(rows[0]) // 4)
            pg.draw.line(s, INK, (leg, 27), (leg + i * bob * 2, 32), 4)
            pg.draw.line(s, palette["d"], (leg, 28), (leg + i * bob * 2, 31), 2)
    stamp(s, rows, palette, x, y)
    if kind == "boss":
        for xx in (5, 30):
            jewel(s, (xx, y - 2 + bob), 2, 4, GOLD)
    return pg.transform.scale_by(s, 2)
