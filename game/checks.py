"""Deterministic regression exercises using the same public transactions as play."""

from itertools import pairwise
from math import isclose

import pygame as pg

from assets_gen.creatures import creature
from assets_gen.turrets import turret
from data.balance import ENEMIES, SELL_PERCENT, TICK, TOWERS, wave_bonus
from game.board import Board, dist, project, unproject
from game.combat import Shot, fire_towers, hit, impact, projectiles
from game.match import Match


def require(condition, label):
    if not condition:
        raise AssertionError(label)


def check_maps_and_money():
    for index in range(3):
        board = Board(index)
        for cell in board.tiles:
            require(unproject(project(cell)) == cell, "grid projection")
        for lane, route in enumerate(board.routes):
            require(board.position(lane, 999) == board.end, "lane termination")
            require(all(dist(a, b) == 1 for a, b in pairwise(route)), "adjacent steps")
            for j, cell in enumerate(route):
                require(board.position(lane, j) == cell, "interpolation")
        require(board.position(-1, board.air_length) == board.end, "air endpoint")
    m = Match(seed=1)
    for cell in (m.board.end, (-1, 1), (0, 0), m.board.land.rocks[0], (3, 5)):
        require(not m.build(2, cell), "invalid site accepted")
    cell = (8, 4)
    m.cash = 0
    require(not m.build(0, cell) and m.cash == 0, "insufficient balance")
    for kind, spec in enumerate(TOWERS):
        m.cash = sum(spec.costs)
        tower = m.build(kind, cell)
        require(tower and not m.build(kind, cell), "occupied tile")
        require(m.cash == sum(spec.costs[1:]), "purchase charged more than once")
        sprites = set()
        for tier in range(4):
            if tier:
                require(m.upgrade(tower), "upgrade failed")
            require(tower.tier == tier and m.cash == sum(spec.costs[tier + 1 :]), "tier price")
            sprites.add(pg.image.tobytes(turret(kind, tier), "RGBA"))
        require(len(sprites) == 4, "cosmetic progression")
        require(not m.upgrade(tower) and m.cash == 0, "max upgrade")
        require(m.sell(tower) and not m.sell(tower) and not m.upgrade(tower), "stale tower")
        require(m.cash == sum(spec.costs) * SELL_PERCENT // 100, "sale value")
    m.cash = TOWERS[0].costs[0]
    tower = m.build(0, cell)
    require(not m.upgrade(tower) and not m.cash, "unaffordable upgrade")
    for kind in ENEMIES:
        for frame in range(4):
            require(creature(kind, frame).get_bounding_rect().width > 0, "enemy image")


def check_combat():
    m = Match(seed=1)
    enemy = m.spawn("guard", 1)
    hit(m, enemy, 10)
    require(isclose(enemy.maximum - enemy.hp, 3), "armour reduction")
    healer = m.spawn("heal", 1)
    healer.pulse = 0
    m.ability(healer)
    require(enemy.hp == enemy.maximum, "healer pulse")
    target = m.spawn("pod", 1)
    reward = m.cash + target.spec.reward
    m.shots.append(Shot(0, 0, 11, (0, 4), target, target.pos, False))
    hit(m, target, 999)
    hit(m, target, 999)
    m.remove(target, True)
    projectiles(m, TICK)
    bits = [e for e in m.enemies if e.kind == "bit"]
    require(len(bits) == 2 and m.cash == reward and not m.shots, "split, duplicate kill or stale bullet")
    air = m.spawn("wing", 1)
    shell = Shot(1, 3, 999, target.pos, target, target.pos, False)
    m.shots.append(shell)
    projectiles(m, TICK)
    require(not any(e.alive for e in bits) and air.hp == air.maximum and m.fires, "area resolution")
    require(m.kills == 5 and m.waves.active[1] == 1, "splash kill ledger")
    impact(m, Shot(2, 3, 8, air.pos, air, air.pos, True))
    require(air.frozen and air.chilled and air.stride(TICK) == 0, "freeze")
    boss = m.spawn("boss", 1)
    for phase, hp in ((1, 0.68), (2, 0.30)):
        boss.hp = boss.maximum * hp
        m.ability(boss)
        m.ability(boss)
        require(boss.phase == phase and boss.shield > 0, "boss shield")
        require(sum(e.air for e in m.enemies) == 1 + 3 * phase, "boss summons")
    hp = boss.hp
    hit(m, boss, 100, 1.0)
    require(isclose(hp - boss.hp, 32), "shield mitigation")
    m = Match(seed=1)
    m.cash = 5000
    bolt = m.build(3, (1, 4))
    for _ in range(3):
        m.upgrade(bolt)
    for i in range(9):
        e = m.spawn("dash", 1, progress=i * 0.11)
        e.hp = 1
    m.remove(m.enemies[3], True)
    fire_towers(m, TICK)
    require(m.kills == 8 and m.waves.active[1] == 1, "chain must ignore dead units")
    a = m.build(5, (2, 4))
    b = m.build(5, (1, 3))
    require(bolt.aura == 0 and bolt.interval < bolt.spec.delay[3], "Choir rate")
    m.upgrade(b)
    m.upgrade(b)
    require(bolt.aura == 2 and bolt.damage > bolt.spec.damage[3], "strongest aura")
    m.sell(b)
    require(bolt.aura == 0 and a.aura == -1, "support cleanup")
    m = Match(seed=1)
    m.cash = 5000
    gun = m.build(0, (1, 4))
    for _ in range(3):
        m.upgrade(gun)
    m.spawn("dash", 1)
    fire_towers(m, TICK)
    require(len(m.shots) == 2, "twin fire")
    lance = m.build(4, (2, 4))
    for _ in range(3):
        m.upgrade(lance)
    unit = m.spawn("tank", 10)
    unit.hp = unit.maximum * 0.24
    fire_towers(m, TICK)
    require(not unit.alive, "Lance execution")


def check_weave():
    m = Match(seed=1)
    t = m.build(5, (6, 4))
    gun = m.build(0, (6, 5))
    require(gun.aura == 0 and not m.stitch(t, (3, 5)), "pre-wave weave")
    # Isolate a single lane with a slow traveller, an air unit and a split.
    tank = m.spawn("tank", 1, progress=2.8)
    air = m.spawn("wing", 1, progress=2.8)
    pod = m.spawn("pod", 1, progress=2.8)
    for invalid in (t.cell, m.board.start, m.board.end, (-4, 3)):
        require(not m.stitch(t, invalid) and not m.weave.recharge, "bad gate consumed charge")
    require(m.stitch(t, (3, 5)) and not m.stitch(gun, (3, 5)), "repeated weave")
    require(t.sleeping and gun.aura < 0 and not m.sell(t) and not m.upgrade(t), "anchor lock")
    m.step()
    require(tank.lap and pod.lap and not air.lap and air.progress > 2.8, "lane entry")
    hit(m, pod, 999)
    children = [e for e in m.enemies if e.kind == "bit"]
    require(len(children) == 2 and children[0].lap is not children[1].lap, "independent lap tickets")
    m.sell(gun)
    for _ in range(485):
        m.step()
    require(tank.lap and not t.sleeping and m.weave.recharge > 0, "gate closes before last lap")
    require(not m.stitch(t, (3, 5)), "cooldown enforcement")
    for _ in range(500):
        m.step()
    require(not tank.lap and tank.progress > 3 and m.weave.caught == 2, "returned without recapture")
    require(not m.weave.recharge and m.stitch(t, (7, 5)), "recharge")
    for _ in range(3900):
        m.step()
    require(not m.enemies and m.waves.cleared == 1 and not t.sleeping, "stranded enemy")


def check_waves_and_loss():
    m = Match(seed=1)
    initial = m.cash
    require(m.launch() and not m.launch(), "double launch")
    while m.waves.pending:
        m.step()
    require(m.launch() and len(m.waves.active) == 2, "overlapping waves")
    for _ in range(1800):
        m.step()
        for e in tuple(m.enemies):
            hit(m, e, 99999)
    expected = (
        initial + sum(e.value for e in m.events if e.name == "kill") + wave_bonus(1) + wave_bonus(2)
    )
    require(m.cash == expected and m.waves.cleared == 2 and not m.fighting, "overlap rewards")
    m = Match(seed=1)
    m.waves.number = 10
    m.waves.cleared = 9
    m.lives = 1
    for _ in range(3):
        m.spawn("dash", 10, progress=len(m.board.routes[0]) - 1.001)
    m.step()
    require(m.result == "defeat" and m.lives == 0 and m.leaks == 3, "simultaneous final leaks")
    require(m.waves.cleared == 9 and m.cash == initial and not m.launch(), "defeat precedence")
