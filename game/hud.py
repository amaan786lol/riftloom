"""In-match instrument panel and contextual tower inspector."""

from functools import lru_cache
from math import ceil

import pygame as pg

from assets_gen.creatures import creature
from assets_gen.ink import (
    CYAN,
    GOLD,
    INK,
    LINE,
    MUTED,
    PANEL,
    PAPER,
    RED,
    jewel,
    mix,
    text,
)
from assets_gen.terrain import BOARD_W
from assets_gen.turrets import turret
from data.balance import BUFF_POWER, BUFF_RATE, ENEMIES, FINAL_WAVE, TARGETS, TOWERS
from game.board import project, unproject
from game.towers import Tower
from game.waves import lineup
from game.widgets import DIM, RAISED, panel


@lru_cache(maxsize=48)
def thumb(kind, frame):
    return pg.transform.scale(turret(kind, 0, frame), (64, 61))


@lru_cache(maxsize=24)
def mini_enemy(kind):
    return pg.transform.scale(creature(kind), (49, 49))


def top(ui):
    s, app = ui.s, ui.app
    m = app.match
    w = m.waves
    pg.draw.rect(s, INK, (0, 0, BOARD_W, 61))
    pg.draw.line(s, LINE, (0, 60), (BOARD_W, 60), 2)
    jewel(s, (32, 30), 12, 18, GOLD)
    text(s, m.cash, 57, 31, GOLD, 3, limit=95)
    pg.draw.polygon(
        s,
        RED,
        [
            (171, 22),
            (177, 16),
            (185, 16),
            (190, 22),
            (195, 16),
            (203, 16),
            (209, 22),
            (209, 30),
            (190, 47),
            (171, 30),
        ],
    )
    pg.draw.rect(s, "#ffd5ba", (177, 21, 6, 5))
    text(s, m.lives, 220, 31, PAPER, 3)
    pg.draw.line(s, LINE, (284, 12), (284, 48), 2)
    text(s, "Wave", 309, 31, MUTED)
    label = f"{w.number:02}" if w.endless else f"{w.number:02} / 10"
    text(s, label, 379, 31, PAPER, 3, limit=128)
    text(s, ("Endless" if w.endless else m.board.land.name), 527, 31, CYAN, 2, limit=115)
    ui.button("speed", (658, 10, 71, 39), str(app.speed) + "x")
    ui.button("guide", (740, 10, 39, 39), "?")
    ui.button("pause", (790, 10, 43, 39), "II")


def blueprint(ui):
    s, app = ui.s, ui.app
    m = app.match
    pg.draw.rect(s, INK, (BOARD_W, 0, 308, 648))
    pg.draw.line(s, LINE, (BOARD_W + 1, 0), (BOARD_W + 1, 648), 3)
    for i, rule in enumerate(m.rules):
        x = 860 + 143 * i
        color = CYAN if not i else RED
        panel(s, (x, 11, 135, 36), PANEL, LINE)
        jewel(s, (x + 19, 29), 7, 11, color)
        text(s, rule.name, x + 34, 29, color, 2, limit=92)
        if pg.Rect(x, 11, 135, 36).collidepoint(app.mouse):
            panel(s, (472, 99, 359, 42), INK, color)
            text(s, rule.text, 651, 120, PAPER, 2, "center", 333)
    text(s, "Build", 862, 71, PAPER)
    text(s, "Keys 1 - 6", 1134, 71, MUTED, 2, "right")
    hover_kind = None
    for i, spec in enumerate(TOWERS):
        x, y = 860 + (i % 2) * 143, 91 + (i // 2) * 72
        r = pg.Rect(x, y, 135, 65)
        hover = ui.zone("build" + str(i), r)
        active = app.building == i
        afford = m.cash >= spec.costs[0]
        if hover:
            hover_kind = i
        bg = mix(PANEL, spec.color, 0.17) if active else RAISED if hover else PANEL
        panel(s, r, bg, spec.color if active or hover else LINE)
        s.blit(thumb(i, int(app.time * 5) % 4), (x - 4, y - 1))
        text(s, i + 1, x + 5, y + 12, MUTED, 2)
        text(s, spec.name, x + 54, y + 20, spec.color, 2, limit=74)
        jewel(s, (x + 60, y + 44), 5, 8, GOLD if afford else DIM)
        text(s, spec.costs[0], x + 73, y + 45, GOLD if afford else RED, 2)
    return hover_kind


def inspect_creature(ui):
    """Offer live counters where the build instructions would normally go."""
    s, app = ui.s, ui.app
    x, y = app.mouse
    for unit in reversed(app.match.enemies):
        if not unit.alive:
            continue
        u, v = project(unit.pos)
        v -= 24 if unit.air else 0
        if not (abs(x - u) < 21 and v - 37 < y < v + 5):
            continue
        text(s, unit.spec.name, 875, 337, GOLD)
        text(s, unit.spec.trait, 875, 370, PAPER, 2, limit=246)
        text(s, f"HP  {ceil(unit.hp)} / {ceil(unit.maximum)}", 875, 405, PAPER, 2, limit=246)
        pg.draw.rect(s, INK, (875, 423, 246, 6))
        pg.draw.rect(s, RED, (875, 423, round(246 * unit.hp / unit.maximum), 6))
        armour = max(0, unit.spec.armour - unit.shred)
        text(s, f"Armour {armour}  /  +{unit.spec.reward} shards", 875, 452, MUTED, 2, limit=246)
        threat = "Core destroyed" if unit.kind == "boss" else f"Core hit  -{unit.spec.leak}"
        text(s, threat, 875, 486, RED)
        return True
    return False


def inspector(ui, hover_kind):
    s, app = ui.s, ui.app
    m = app.match
    panel(s, (859, 311, 279, 199), PANEL, LINE)
    current = app.selected
    kind = app.building if hover_kind is None else hover_kind
    t = Tower(kind, (0, 0)) if kind is not None else current
    if not t:
        if not app.weaving and inspect_creature(ui):
            return
        text(s, "Field notes", 876, 338, GOLD)
        if app.weaving:
            lines = (
                "Choose the tower",
                "that will sleep.",
                "Then pick a road tile.",
                "Sky units fly past.",
            )
        elif m.fighting:
            lines = ("Hover over a foe", "to see its stats.", "Press W to weave.", "Right click cancels.")
        else:
            lines = (
                "Pick a tower above.",
                "Build on open ground.",
                "Cover the dotted line",
                "to stop flying Kites.",
            )
        for i, line in enumerate(lines):
            text(s, line, 876, 378 + i * 33, PAPER if i < 2 else MUTED, 2, limit=246)
        return
    spec = t.spec
    owned = t is current
    text(s, spec.name, 873, 335, spec.color, 2)
    text(s, "Tier " + str(t.tier) if owned else "Base", 1123, 335, PAPER, 2, "right")
    if t.kind == 5:
        stat = f"+{round(BUFF_RATE[t.tier] * 100)}% rate  +{round(BUFF_POWER[t.tier] * 100)}% power"
    else:
        stat = f"{t.damage:.0f} hit   {1 / t.interval:.1f}/s   R {t.radius(m.lens):.1f}"
    text(s, stat, 872, 365, CYAN if t.aura >= 0 else PAPER, 2, limit=251)
    if not owned:
        text(s, spec.role, 872, 398, MUTED, 2, limit=250)
        text(s, "First upgrade", 872, 434, GOLD)
        text(s, spec.upgrades[0], 872, 464, PAPER, 2, limit=252)
        if t.kind == 5:
            text(s, f"Aura range {t.radius(m.lens):.1f}", 872, 491, CYAN)
        return
    if t.kind == 5:
        text(s, f"Aura range {t.radius(m.lens):.1f} / no stack", 872, 395, CYAN, 2, limit=251)
    else:
        ui.button("target", (872, 382, 252, 30), "T   Target / " + TARGETS[t.priority])
    note = spec.upgrades[t.tier] if t.tier < 3 else "Max tier reached"
    if t.sleeping:
        note = "Weaving / locked"
    text(s, note, 872, 438, MUTED, 2, limit=252)
    price = t.upgrade_price
    ui.button(
        "upgrade",
        (871, 457, 127, 39),
        f"Up {price}" if price else "Max",
        GOLD,
        enabled=bool(price and m.cash >= price and not t.sleeping),
    )
    ui.button("sell", (1007, 457, 118, 39), f"Sell {t.refund}", enabled=not t.sleeping)


def weave_panel(ui):
    s, app = ui.s, ui.app
    m = app.match
    w = m.weave
    name = "W  /  Roadweave"
    info = ("Sleep one tower for 8s.", "Pull a road into a loop.")
    if w.anchor:
        name = f"Loop open  {w.remaining:.1f}s"
        info = ("Tower offline", f"Ready in {ceil(w.recharge)}s")
    elif w.recharge:
        name = f"Recharge  {ceil(w.recharge)}s"
        info = ("Recharges in battle.", "Fliers ignore loops.")
    elif app.weaving:
        name = "Cancel weave"
        info = ("Pick a road tile" if app.selected else "Pick a tower", "Time slowed to 25%")
    elif m.fighting:
        name += "  Ready"
    ready = bool(m.fighting and not w.recharge and m.towers)
    ui.button("weave", (859, 525, 279, 44), name, CYAN, enabled=ready)
    pg.draw.rect(s, LINE, (861, 578, 274, 4))
    pg.draw.rect(s, CYAN, (861, 578, int(274 * (1 - w.recharge / w.cooldown)), 4))
    for i, line in enumerate(info):
        text(s, line, 998, 602 + 26 * i, PAPER if not i else MUTED, 2, "center", 278)


def bottom(ui):
    s, app = ui.s, ui.app
    m = app.match
    w = m.waves
    pg.draw.rect(s, INK, (0, 587, BOARD_W, 61))
    pg.draw.line(s, LINE, (0, 587), (BOARD_W, 587), 2)
    if w.can_send:
        number = w.number + 1
        incoming = lineup(number)
        label = "Overlap" if m.fighting else "Send wave"
        btn = f"{label} {number}  >"
    else:
        number = w.number
        incoming = tuple(w.pending) or tuple(e.kind for e in m.enemies)
        btn = "Final wave" if not w.endless and number == FINAL_WAVE else "In progress"
    text(s, "Next" if w.can_send else "Queue" if w.pending else "Live", 14, 619, MUTED)
    kinds = tuple(dict.fromkeys(incoming))
    tip = None
    for j, kind in enumerate(kinds):
        x = 78 + j * 49
        s.blit(mini_enemy(kind), (x, 584))
        text(s, incoming.count(kind), x + 25, 636, GOLD if kind == "boss" else PAPER, 2, "center")
        if pg.Rect(x, 589, 49, 56).collidepoint(app.mouse):
            spec = ENEMIES[kind]
            tip = spec.name + "  /  " + spec.trait
    text(s, "Space" if w.can_send else f"{len(m.enemies)} out", 530, 619, MUTED, 2, "center", 86)
    ui.button("wave", (594, 597, 235, 41), btn, GOLD, w.can_send)
    if tip:
        message = tip
    elif app.notice_left > 0:
        message = app.notice
    elif app.weaving:
        message = "Choose a road tile" if app.selected else "Choose a tower to silence"
    elif app.building is not None:
        cell = unproject(app.mouse)
        message = m.build_error(app.building, cell) if cell in m.board.tiles else ""
    else:
        message = ""
    if message:
        panel(s, (182, 536, 491, 39), INK, LINE)
        text(s, message, 428, 555, PAPER, 2, "center", 465)
    boss = next((e for e in m.enemies if e.kind == "boss" and e.alive), None)
    if boss:
        panel(s, (198, 63, 454, 31), INK, RED)
        text(s, "Regent", 212, 79, RED)
        pg.draw.rect(s, LINE, (299, 74, 255, 9))
        pg.draw.rect(s, GOLD if boss.shield else RED, (299, 74, int(255 * boss.hp / boss.maximum), 9))
        text(s, f"{ceil(100 * boss.hp / boss.maximum)}%", 634, 79, PAPER, 2, "right")


def hud(ui):
    top(ui)
    hover = blueprint(ui)
    inspector(ui, hover)
    weave_panel(ui)
    bottom(ui)
