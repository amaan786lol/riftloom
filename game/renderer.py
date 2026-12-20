"""Board pass. Sprites are sorted by their feet, then health bars go on top."""

from functools import lru_cache
from math import cos, sin, tau

import pygame as pg

from assets_gen.creatures import HEIGHTS, creature
from assets_gen.ink import CYAN, GOLD, INK, PAPER, RED, jewel
from assets_gen.terrain import BOARD_W, HEIGHT, corners, falls, island, particles, sky
from assets_gen.turrets import gate, turret
from data.balance import LAP_RADIUS, TOWERS
from game.board import DX, DY, SKEW, dist, project, unproject
from game.effects import thread
from game.towers import Tower


@lru_cache(maxsize=96)
def range_image(radius, color):
    w, h = int(radius * DX) + 10, int(radius * DY) + 4
    s = pg.Surface((w * 2, h * 2), pg.SRCALPHA)
    points = [
        (
            w + round(radius * (DX * cos(i * tau / 96) - SKEW * sin(i * tau / 96))),
            h + round(radius * DY * sin(i * tau / 96)),
        )
        for i in range(96)
    ]
    tint = pg.Color(color)
    tint.a = 36
    pg.draw.polygon(s, tint, points)
    pg.draw.lines(s, color, True, points, 2)
    return s


@lru_cache(maxsize=8)
def shadow(size):
    s = pg.Surface((size, size // 2), pg.SRCALPHA)
    pg.draw.ellipse(s, (10, 18, 44, 88), s.get_rect())
    pg.draw.ellipse(s, (10, 18, 44, 79), s.get_rect().inflate(-9, -4))
    return s


def ring(s, center, radius, color):
    img = range_image(radius, color)
    s.blit(img, img.get_rect(center=project(center)))


def orbit(s, center, time):
    ring(s, center, LAP_RADIUS, CYAN)
    for n in range(12):
        angle = n * tau / 12 + time * 1.9
        p = project((center[0] + LAP_RADIUS * cos(angle), center[1] + LAP_RADIUS * sin(angle)))
        pg.draw.circle(s, INK, p, 4)
        pg.draw.circle(s, PAPER if n % 3 == 0 else CYAN, p, 3)


def draw_weave(s, m, time):
    weave = m.weave
    centers = {enemy.lap.center for enemy in m.enemies if enemy.lap}
    if weave.anchor:
        centers.add(weave.anchor.cell)
        x, y = project(weave.gate)
        pg.draw.ellipse(s, INK, (x - 20, y - 17, 40, 34))
        pg.draw.ellipse(s, CYAN, (x - 20, y - 17, 40, 34), 4)
        jewel(s, (x, y), 7, 12, CYAN)
        thread(s, weave.gate, weave.anchor.cell, time)
    for center in centers:
        orbit(s, center, time)


def tower_sprite(s, t, time):
    x, y = project(t.cell)
    facing_left = bool(t.aim and t.aim[0] < t.cell[0])
    img = turret(t.kind, t.tier, int(time * 6) % 4, t.flash > 0, facing_left)
    s.blit(img, (x - (44 if facing_left else 36), y - 63))
    if t.sleeping:
        jewel(s, (x, y - 43), 10, 16, CYAN)
        pg.draw.line(s, INK, (x - 5, y - 38), (x + 5, y - 48), 3)
    elif t.aura >= 0:
        jewel(s, (x + 14, y - 3), 4, 6, CYAN)


def unit_sprite(s, e, time):
    x, y = project(e.pos)
    frame = int(time * (11 if e.kind == "dash" else 7) + e.uid) % 4
    if e.air:
        y -= 24 + round(4 * sin(time * 5 + e.uid))
    if e.frozen or e.chilled:
        pg.draw.ellipse(s, "#bffcff", (x - 17, y - 6, 34, 12), 3)
    s.blit(creature(e.kind, frame, e.flash > 0), (x - 36, y - 62))
    if e.marked:
        jewel(s, (x, y - 27), 4, 6, "#ff84bb")
    if e.shield:
        pg.draw.ellipse(s, GOLD, (x - 32, y - 58, 64, 66), 3)
    if e.lap:
        pg.draw.circle(s, CYAN, (x, y + 3), 5, 2)
    return x, y - HEIGHTS[e.kind] - 5


def bars(s, batch):
    for e, (x, y) in batch:
        w = 54 if e.kind == "boss" else 27
        pg.draw.rect(s, INK, (x - w // 2 - 1, y - 1, w + 2, 6))
        col = CYAN if e.chilled else GOLD if e.shield else RED if e.hp < e.maximum * 0.35 else "#a7ef79"
        pg.draw.rect(s, col, (x - w // 2, y, max(1, round(w * e.hp / e.maximum)), 4))


def draw_shots(s, m):
    for shot in m.shots:
        x, y = project(shot.pos)
        u, v = project(shot.goal)
        t = min(1, shot.age / shot.duration)
        y -= round(34 - (4 if shot.target.air else 23) * t)
        if shot.kind == 1:
            y -= round(sin(t * 3.14159) * 43)
        color = TOWERS[shot.kind].color
        a, b = x + max(-12, min(12, (x - u) * 0.28)), y + max(-9, min(9, (y - v + 19) * 0.23))
        pg.draw.line(s, INK, (a, b), (x, y), 5)
        pg.draw.line(s, color, (a, b), (x, y), 3)
        pg.draw.circle(s, color, (x, y), 6 if shot.kind == 1 else 4)
        pg.draw.circle(s, PAPER, (x, y), 2)


def preview(s, app):
    m = app.match
    cell = unproject(app.mouse)
    selected = app.selected
    if app.weaving:
        if selected:
            orbit(s, selected.cell, app.time)
            for road in m.board.gates:
                pg.draw.circle(s, CYAN, project(road), 3)
            if cell in m.board.gates:
                thread(s, cell, selected.cell, app.time)
                pg.draw.lines(s, CYAN, True, corners(cell, 2), 3)
            elif cell in m.board.tiles:
                pg.draw.lines(s, RED, True, corners(cell, 2), 3)
        else:
            for c in m.towers:
                pg.draw.lines(s, CYAN, True, corners(c, 2), 2)
        return
    if selected:
        ring(s, selected.cell, selected.radius(m.lens), selected.spec.color)
        pg.draw.lines(s, PAPER, True, corners(selected.cell, 1), 3)
    if cell not in m.board.tiles:
        return
    if app.building is not None:
        k = app.building
        bad = m.build_error(k, cell)
        color = RED if bad else CYAN
        estimate = Tower(k, cell)
        if k != 5:
            estimate.aura = max(
                (
                    t.tier
                    for t in m.towers.values()
                    if t.kind == 5 and not t.sleeping and dist(cell, t.cell) <= t.radius(m.lens)
                ),
                default=-1,
            )
        ring(s, cell, estimate.radius(m.lens), color)
        pg.draw.lines(s, color, True, corners(cell, 2), 4)
        if not bad:
            tower_sprite(s, estimate, app.time)
    elif cell in m.towers or cell in m.board.buildable:
        pg.draw.lines(s, PAPER, True, corners(cell, 2), 2)


class Renderer:
    def __init__(self):
        self.layer = pg.Surface((BOARD_W, HEIGHT))

    def draw(self, screen, app):
        m = app.match
        time = app.battle_time
        s = self.layer
        i = m.board.index
        s.blit(sky(i), (-int(13 + 9 * sin(time * 0.06)), 0))
        particles(s, time, BOARD_W, 27)
        s.blit(island(i), (0, 0))
        falls(s, i, time)
        if not m.fighting or app.weaving or app.building is not None:
            for n in range(1, 37):
                p = m.board.position(-1, n * m.board.air_length / 37)
                pg.draw.circle(s, "#fff2ce", project(p), 2 if n % 4 else 3)
        for fire in m.fires:
            x, y = project(fire.pos)
            for k in range(16):
                xx, yy = x + round(cos(k * 12) * 45), y + round(sin(k * 11) * 29)
                pg.draw.polygon(
                    s, "#ff7a48", [(xx - 4, yy), (xx, yy - 10 - 4 * sin(time * 12 + k)), (xx + 4, yy)]
                )
                pg.draw.circle(s, GOLD, (xx, yy - 2), 2)
        if app.screen == "play":
            preview(s, app)
        draw_weave(s, m, time)
        batch = []
        for cell, core in ((m.board.start, False), (m.board.end, True)):
            x, y = project(cell)
            batch.append((y - 7, "gate", (x, y, core)))
        for t in m.towers.values():
            x, y = project(t.cell)
            s.blit(shadow(50), (x - 19, y - 9))
            batch.append((y - 1, "tower", t))
        for e in m.enemies:
            if not e.alive:
                continue
            x, y = project(e.pos)
            size = 48 if e.kind == "boss" else 26
            s.blit(shadow(size), (x - size // 2 + 4, y - size // 4 + 3))
            batch.append((y + (55 if e.air else 39 if e.lap else 0), "enemy", e))
        health = []
        for _, kind, obj in sorted(batch, key=lambda row: row[0]):
            if kind == "tower":
                tower_sprite(s, obj, time)
            elif kind == "gate":
                x, y, core = obj
                s.blit(gate(core, int(time * 5) % 4), (x - 42, y - 77))
            else:
                health.append((obj, unit_sprite(s, obj, time)))
        draw_shots(s, m)
        app.effects.draw(s)
        bars(s, health)
        screen.blit(s, app.effects.offset() if app.screen == "play" else (0, 0))
