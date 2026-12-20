"""Run with python main.py --smoke-test. No clocks, saves or external fixtures."""

from collections import deque
from random import Random
from unittest.mock import patch

import pygame as pg

from assets_gen.audio import Audio
from assets_gen.terrain import HEIGHT, WIDTH
from data.balance import FINAL_WAVE, roll_rules
from game.app import App
from game.board import project
from game.checks import (
    check_combat,
    check_maps_and_money,
    check_waves_and_loss,
    check_weave,
    require,
)
from game.match import Match
from game.waves import lineup
from game.window import handle, logical, present, viewport

# Affordable player builds. The second run opens with a mortar instead of Volta.
PADS = (
    ((8, 4), (9, 4), (8, 6), (9, 6), (11, 5), (12, 5), (11, 4), (12, 4), (12, 6), (11, 6), (6, 5)),
    ((9, 6), (10, 6), (9, 4), (10, 4), (12, 5), (12, 6), (12, 4), (12, 3), (10, 3), (10, 2), (12, 7)),
    ((7, 4), (8, 6), (5, 5), (5, 4), (10, 6), (10, 4), (10, 5), (8, 2), (11, 4), (5, 6), (12, 6)),
)
BUILDS = (
    (3, 4, 0, 5, 2, 5, 1, 3, 0, 4, 3),
    (1, 3, 4, 5, 2, 5, 1, 3, 0, 4, 3),
    (0, 1, 4, 5, 3, 5, 2, 2, 0, 4, 3),
)


def shopping_order():
    steps = deque()
    for group in (range(4), range(4, 7), range(7, 11)):
        for tier in range(4):
            steps.extend((j, tier) for j in group)
    return steps


def prepare(m, steps, build):
    while steps:
        index, tier = steps[0]
        cell = PADS[m.board.index][index]
        if tier == 0:
            success = m.build(build[index], cell)
        else:
            success = m.upgrade(m.towers[cell])
        if not success:
            break
        steps.popleft()


def use_weave(m):
    if m.weave.recharge or not m.enemies:
        return
    boss = next((e for e in m.enemies if e.kind == "boss"), None)
    if m.waves.number >= 10 and (not boss or boss.progress <= 5):
        return
    target = boss or next((e for e in m.enemies if not e.air and e.progress >= 2), None)
    if target:
        towers = list(m.towers.values())
        anchor = towers[2] if len(towers) > 2 else towers[0]
        gate = m.board.routes[target.lane][int(target.progress + 0.5)]
        m.stitch(anchor, gate)


def campaign(land, build, endless=False):
    m = Match(land, endless, seed=1)
    steps = shopping_order()
    goal = 16 if endless else FINAL_WAVE
    shields = 0
    for number in range(1, goal + 1):
        prepare(m, steps, build)
        require(m.launch() and not m.launch(), "wave launch")
        cash = m.cash
        rewards = 0
        for _ in range(60 * 180):
            use_weave(m)
            m.step()
            for event in m.events:
                if event.name in ("kill", "clear"):
                    rewards += event.value
                elif event.name == "shield":
                    shields += 1
            m.events.clear()
            if not m.fighting:
                break
        require(m.cash == cash + rewards and m.cash >= 0, "economic ledger")
        require(m.lives > 0 and m.waves.cleared == number, "wave failed or timed out")
        require(not m.enemies and not m.shots and not m.waves.active, "uncleared wave")
    require(m.result == ("" if endless else "victory"), "wrong final outcome")
    require(m.weave.caught > 0 and shields >= 2, "missing weave or boss phase")
    require(m.waves.can_send == endless, "next wave availability")
    print(
        f"PASS  {m.board.land.name} / {'endless' if endless else 'standard'} "
        f"/ wave {m.waves.cleared} / {m.kills} kills / {m.lives} lives / {m.weave.caught} woven"
    )
    return m


def check_interface(winner):

    canvas = pg.Surface((WIDTH, HEIGHT))
    app = App(Random(18))
    window = pg.display.get_surface()
    view = viewport(window.get_size())

    def draw():
        app.update(0.017)
        app.draw(canvas)

    def click(point):
        px = round(point[0] * view.w / WIDTH) + view.x
        py = round(point[1] * view.h / HEIGHT) + view.y
        handle(app, pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(px, py), button=1), view)

    def press(key):
        draw()
        rect = dict(app.zones).get(key)
        require(rect is not None, f"missing button {key} in {app.screen}")
        click(rect.center)

    def keyboard(key):
        handle(app, pg.event.Event(pg.KEYDOWN, key=key), view)

    press("mute")
    require(app.audio.muted, "mute")
    press("mute")
    press("guide")
    press("next")
    press("next")
    press("prev")
    press("back")
    press("play")
    for i in (2, 1, 0):
        press("land" + str(i))
        before = roll_rules(app.seed)
        press("roll")
        require(roll_rules(app.seed) != before, "reroll")
        if i:
            press("back")
    press("standard")
    m = app.match
    for size in ((741, 901), (1666, 510), (1152, 648)):
        window = pg.display.set_mode(size, pg.RESIZABLE)
        view = viewport(window.get_size())
        draw()
        present(window, canvas, view)
        require(logical((-1, -1), view) == (-1, -1), "outside viewport")
        cell = (8, 4)
        press("build0")
        click(project(m.board.start))
        require(not m.towers, "invalid mouse placement")
        click(project(cell))
        click(project(cell))
        require(len(m.towers) == 1 and app.selected is m.towers[cell], "scaled click")
        press("target")
        require(app.selected.priority == 1, "target")
        press("upgrade")
        require(app.selected.tier == 1, "upgrade button")
        before = m.cash
        refund = app.selected.refund
        press("sell")
        keyboard(pg.K_s)
        require(m.cash == before + refund and not m.towers and not app.selected, "repeated sell")
    for i in range(6):
        press("build" + str(i))
        require(app.building == i, "tower shortcut")
    app.click((10, 10), 3)
    require(app.building is None, "cancel")
    keyboard(pg.K_1)
    click(project((8, 4)))
    press("wave")
    press("speed")
    press("weave")
    click(project(m.board.start))
    require(app.weaving and m.weave.serial == 0, "invalid road click")
    click(project((3, 5)))
    require(m.weave.serial == 1 and app.speed == 2, "weave button")
    press("pause")
    frozen = m.time
    app.update(1.0)
    require(frozen == m.time, "pause advanced combat")
    press("guide")
    press("back")
    press("resume")
    draw()
    require(m.time > frozen, "resume")
    keyboard(pg.K_p)
    press("restart")
    require(
        app.match is not m
        and not app.match.towers
        and app.match.waves.number == 0
        and not app.match.weave.serial
        and app.speed == 1,
        "restart state",
    )
    for _ in range(2):
        keyboard(pg.K_SPACE)
        for _ in range(400):
            app.update(0.1)
            if not app.match.fighting:
                break
    require(app.screen == "defeat", "natural defeat")
    press("restart")
    require(not app.match.result and not app.match.leaks, "restart after loss")
    app.match = winner
    draw()
    require(app.screen == "victory", "victory screen")
    press("maps")
    press("land2")
    press("endless")
    require(app.match.waves.endless and app.match.board.index == 2, "endless selection")
    press("pause")
    press("title")
    press("quit")
    require(not app.running, "quit")
    pg.mixer.quit()
    with patch.object(pg.mixer, "init", side_effect=pg.error("device unavailable")):
        audio = Audio()
        audio.play("wave")
        require(not audio.sounds, "audio failure fallback")


def verify():
    for check in (check_maps_and_money, check_combat, check_weave, check_waves_and_loss):
        check()
        print("PASS ", check.__name__)
    require("boss" in lineup(15) and len(lineup(30)) > len(lineup(11)), "endless scaling")
    winner = campaign(0, BUILDS[0])
    campaign(1, BUILDS[1])
    campaign(2, BUILDS[2])
    campaign(0, BUILDS[1], endless=True)
    check_interface(winner)
    print("PASS  controls, resize, pause, results, restart and silent audio")
    print("Riftloom smoke test passed.")
