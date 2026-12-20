"""Title, expedition setup, reference guide and end cards."""

from functools import lru_cache

import pygame as pg

from assets_gen.cover import draw_cover
from assets_gen.creatures import creature
from assets_gen.ink import CYAN, GOLD, LINE, MUTED, PANEL, PAPER, RED, jewel, text
from assets_gen.terrain import BOARD_W, island, particles, sky
from assets_gen.turrets import gate, turret
from data.balance import ENEMIES, TOWERS, roll_rules
from data.lands import LANDS
from game.board import Board, project
from game.widgets import RAISED, panel, veil


@lru_cache(maxsize=6)
def miniature(index, width):
    m = Board(index)
    s = sky(index).copy()
    s.blit(island(index), (0, 0))
    for core, cell in ((True, m.end), (False, m.start)):
        x, y = project(cell)
        s.blit(gate(core, 0), (x - 42, y - 76))
    return pg.transform.scale(s.subsurface((0, 53, BOARD_W, 536)), (width, round(width * 0.635)))


def title(ui):
    s, app = ui.s, ui.app
    draw_cover(s, app.time)
    text(s, "T O W E R    D E F E N S E", 62, 97, CYAN)
    text(s, "Bend the road. Guard the sky.", 63, 284, PAPER, 2)
    ui.button("play", (62, 341, 342, 66), "Play  >", GOLD, scale=3)
    ui.button("guide", (62, 423, 342, 54), "Field guide")
    ui.button("mute", (62, 494, 200, 49), app.sound_label(), enabled=bool(app.audio.sounds))
    ui.button("quit", (276, 494, 128, 49), "Quit")
    text(s, "Enter to play    /    H for help", 63, 602, MUTED)


def maps(ui):
    s = ui.s
    ui.header("Choose an island", "Each fork splits the march. Kites fly directly to the core.")
    for i, land in enumerate(LANDS):
        x = 33 + 368 * i
        bounds = (x, 160, 350, 413)
        hover = ui.zone("land" + str(i), bounds)
        color = (CYAN, GOLD, "#b8bbff")[i]
        panel(s, bounds, RAISED if hover else PANEL, color if hover else LINE, 12)
        text(s, "0" + str(i + 1), x + 20, 197, color, 3)
        text(s, land.name, x + 74, 197, PAPER, 3)
        s.blit(miniature(i, 320), (x + 15, 230))
        text(s, land.subtitle, x + 175, 465, color, 2, "center")
        text(s, ("Twin branches", "Unequal lanes", "Four crossings")[i], x + 175, 500, MUTED, 2, "center")
        text(
            s,
            ("Gentle", "Tactical", "Expert")[i] + "  >",
            x + 175,
            542,
            PAPER if hover else color,
            2,
            "center",
        )
    text(s, "1 - 3  /  Select island", 576, 610, MUTED, 2, "center")


def modes(ui):
    s, app = ui.s, ui.app
    land = LANDS[app.land]
    ui.header("Set your run", land.name + "   /   " + land.subtitle)
    panel(s, (64, 150, 506, 436))
    s.blit(miniature(app.land, 474), (80, 166))
    text(s, land.name, 90, 506, PAPER, 3)
    text(s, land.hint, 90, 551, MUTED, 2, limit=460)
    panel(s, (591, 150, 497, 436))
    text(s, "Run modifiers", 617, 185, PAPER, 3)
    ui.button("roll", (933, 166, 132, 40), "Reroll")
    for i, rule in enumerate(roll_rules(app.seed)):
        y = 239 + i * 52
        color = CYAN if i == 0 else RED
        jewel(s, (623, y), 8, 13, color)
        text(s, rule.name, 642, y, color, 2)
        text(s, rule.text, 735, y, PAPER, 2, limit=327)
    pg.draw.line(s, LINE, (613, 327), (1068, 327), 2)
    ui.button("standard", (615, 353, 449, 57), "Standard   /   10 waves", GOLD, scale=3)
    text(s, "Defeat the Regent on wave 10", 839, 439, MUTED, 2, "center")
    ui.button("endless", (615, 473, 449, 53), "Endless   /   Survive", CYAN, scale=3)
    text(s, "Scaling waves beyond the boss", 839, 555, MUTED, 2, "center")


TIPS = (
    ("Build", "Pick a tower or press 1-6. Click open ground to build."),
    ("Defend", "Space sends a wave. Call early to overlap waves."),
    ("Improve", "Select a tower. U upgrades, T targets, S sells for 75%."),
    ("Read the road", "Dotted line shows flights. Always cover the sky."),
    ("Speed", "F changes speed. P pauses. Right click cancels."),
    ("Roadweave", "During combat press W. Pick a tower, then a road tile."),
    ("The trade", "The tower sleeps for 8s. Ground foes entering that tile"),
    ("", "loop once around it, then resume their original path."),
    ("Timing", "Kites bypass it. Target near allies. 22s base recharge."),
)


def guide(ui):
    s, app = ui.s, ui.app
    page = app.page
    ui.header(
        ("Field guide", "Tower works", "The march")[page],
        (
            "Controls and roadweave",
            "Each machine can be upgraded three times",
            "If the Regent reaches the core, the run ends",
        )[page],
    )
    panel(s, (87, 148, 978, 390), PANEL, LINE, 12)
    if page == 0:
        for i, (key, tip) in enumerate(TIPS):
            y = 186 + i * 39
            text(s, key, 118, y, GOLD if i < 5 else CYAN, 2)
            text(s, tip, 336, y, PAPER, 2, limit=700)
    elif page == 1:
        for i, spec in enumerate(TOWERS):
            y = 187 + i * 62
            s.blit(turret(i, 1, int(app.time * 6) % 4), (110, y - 48))
            text(s, spec.name, 193, y, spec.color, 2)
            text(s, spec.role, 316, y, PAPER, 2, limit=313)
            text(s, spec.upgrades[-1], 660, y, MUTED, 2, limit=376)
    else:
        for i, (kind, spec) in enumerate(ENEMIES.items()):
            x, y = 107 + (i // 4) * 478, 200 + (i % 4) * 91
            s.blit(creature(kind, int(app.time * 7) % 4), (x, y - 43))
            text(s, spec.name, x + 86, y - 14, RED if kind == "boss" else GOLD)
            text(s, spec.trait, x + 86, y + 15, PAPER, 2, limit=351)
    ui.button("prev", (313, 566, 141, 48), "< Prev")
    text(s, f"{page + 1}  /  3", 576, 591, PAPER, 2, "center")
    ui.button("next", (696, 566, 141, 48), "Next >")


def overlay(ui):
    app = ui.app
    m = app.match
    if app.screen == "pause":
        ui.dialog("Paused", m.board.land.name + "   /   Wave " + str(m.waves.number), CYAN)
        ui.button("resume", (394, 258, 364, 52), "Resume", CYAN)
        ui.button("guide", (394, 330, 177, 48), "Guide")
        ui.button("mute", (581, 330, 177, 48), app.sound_label(), enabled=bool(app.audio.sounds))
        ui.button("restart", (394, 398, 364, 48), "Restart run")
        ui.button("title", (394, 465, 364, 48), "Title menu")
    else:
        win = m.result == "victory"
        ui.dialog(
            "Sky secured" if win else "Core fallen",
            ("Victory" if win else "Defeat") + "   /   " + m.board.land.name,
            GOLD if win else RED,
        )
        for i, (key, num) in enumerate(
            (
                ("Waves cleared", m.waves.cleared),
                ("Foes defeated", m.kills),
                ("Foes woven", m.weave.caught),
                ("Lives left", m.lives),
            )
        ):
            y = 265 + i * 34
            text(ui.s, key, 390, y, MUTED)
            text(ui.s, num, 758, y, PAPER, 2, "right")
        ui.button("restart", (390, 416, 372, 53), "Replay run", GOLD)
        ui.button("maps", (390, 485, 180, 45), "New run")
        ui.button("title", (582, 485, 180, 45), "Title menu")


def menu(ui):
    scene = ui.app.screen
    if scene == "title":
        title(ui)
    else:
        ui.s.blit(sky(ui.app.land), (0, 0))
        ui.s.blit(veil(212), (0, 0))
        particles(ui.s, ui.app.time, 1152, 25)
        {"maps": maps, "modes": modes, "guide": guide}[scene](ui)
