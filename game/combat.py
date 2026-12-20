"""Attacks snapshot their launch stats so a sale cannot alter a shot in flight."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from data.balance import (
    BLAST_RADIUS,
    FROST_SLOW,
    FROST_TIME,
    JUMP_RADIUS,
    JUMPS,
    PROJECTILE_SPEED,
)
from game.board import Point, dist
from game.enemies import Enemy
from game.towers import Tower

if TYPE_CHECKING:
    from game.match import Match


@dataclass
class Shot:
    kind: int
    tier: int
    power: float
    pos: Point
    target: Enemy
    goal: Point
    freeze: bool
    age: float = 0.0
    duration: float = 0.0


@dataclass
class Fire:
    pos: Point
    power: float
    time: float = 2.0
    pulse: float = 0.4


def hit(game: "Match", unit: Enemy, power: float, pierce: float = 0.0) -> None:
    if not unit.alive:
        return
    armour = max(0, unit.spec.armour - unit.shred) * (1 - pierce)
    amount = max(1, power - armour)
    if unit.marked:
        amount *= 1.25
    if unit.shield:
        amount *= 0.32
    unit.hp -= amount
    unit.flash = 0.082
    game.emit("damage", unit.pos, value=round(amount))
    if unit.hp <= 0:
        game.remove(unit, killed=True)


def nearby(game: "Match", point: Point, radius: float, ground=False) -> list[Enemy]:
    return [
        e for e in game.enemies if e.alive and (not ground or not e.air) and dist(e.pos, point) <= radius
    ]


def impact(game: "Match", shot: Shot) -> None:
    tier, victim = shot.tier, shot.target
    game.emit("burst", shot.goal, value=shot.kind)
    if shot.kind == 1:
        for enemy in nearby(game, shot.goal, BLAST_RADIUS[tier], ground=True):
            if tier >= 2:
                enemy.shred = 5
            hit(game, enemy, shot.power)
        if tier == 3:
            game.fires.append(Fire(shot.goal, shot.power * 0.16))
    elif shot.kind == 2:
        for enemy in nearby(game, shot.goal, 1.28) if tier >= 2 else [victim]:
            if not enemy.alive:
                continue
            boss = enemy.kind == "boss"
            enemy.slow = max(enemy.slow, FROST_SLOW[tier] * (0.45 if boss else 1))
            enemy.chilled = FROST_TIME
            if shot.freeze and not boss:
                enemy.frozen = 0.60
            hit(game, enemy, shot.power * (1 if enemy is victim else 0.5), 1.0)
    else:
        hit(game, victim, shot.power, 0.5 if tier == 3 else 0.0)


def projectiles(game: "Match", dt: float) -> None:
    survivors = []
    for shot in game.shots:
        shot.age += dt
        # Shells still detonate at the last known position. Other shots fizzle.
        if shot.target.alive:
            shot.goal = shot.target.pos
        elif shot.kind != 1:
            continue
        delta = dist(shot.pos, shot.goal)
        step = PROJECTILE_SPEED[shot.kind] * dt
        if delta <= step or shot.age >= 3:
            impact(game, shot)
        else:
            x, y = shot.pos
            shot.pos = (x + (shot.goal[0] - x) * step / delta, y + (shot.goal[1] - y) * step / delta)
            survivors.append(shot)
    game.shots = survivors
    for fire in game.fires:
        fire.time -= dt
        fire.pulse -= dt
        if fire.pulse <= 1e-8:
            fire.pulse += 0.4
            for enemy in nearby(game, fire.pos, 1.44, ground=True):
                hit(game, enemy, fire.power, 1)
    game.fires = [f for f in game.fires if f.time > 1e-8]


def lightning(game: "Match", tower: Tower, enemy: Enemy) -> None:
    tier = tower.tier
    point = tower.cell
    visited = set()
    for index in range(JUMPS[tier]):
        visited.add(enemy)
        game.emit("arc", point, enemy.pos, int(enemy.air))
        point = enemy.pos
        hit(game, enemy, tower.damage * 0.88**index, 1 if tier >= 2 else 0.35)
        options = [
            other
            for other in nearby(game, point, JUMP_RADIUS + 0.6 * (tier == 3))
            if other not in visited
        ]
        if not options:
            break
        enemy = min(options, key=lambda e: dist(e.pos, point))


def fire_towers(game: "Match", dt: float) -> None:
    for t in game.towers.values():
        t.flash = max(0.0, t.flash - dt)
        t.ready_in = max(0.0, t.ready_in - dt)
        if t.sleeping or t.ready_in > 1e-8:
            continue
        if t.kind == 5:
            t.ready_in = t.interval
            if any(
                a.aura >= 0 and dist(t.cell, a.cell) <= t.radius(game.lens) for a in game.towers.values()
            ):
                t.flash = 0.21
                game.emit("aura", t.cell, value=t.radius(game.lens))
            continue
        enemy = t.target(game.enemies, game.lens)
        if enemy is None:
            continue
        t.ready_in = t.interval
        t.aim = enemy.pos
        t.shots += 1
        t.flash = 0.125
        tier = t.tier
        game.emit("shoot", t.cell, value=t.kind)
        if t.kind == 3:
            lightning(game, t, enemy)
        elif t.kind == 4:
            game.emit("ray", t.cell, enemy.pos, int(enemy.air))
            power = t.damage * (1.5 if tier and enemy.air else 1.0)
            if tier == 3 and enemy.hp <= 0.25 * enemy.maximum and enemy.kind != "boss":
                power = enemy.hp + 1
            hit(game, enemy, power, 1.0)
            if tier >= 2:
                enemy.marked = 2.5
        else:
            freeze = t.kind == 2 and tier == 3 and t.shots % 3 == 0
            twin = t.kind == 0 and (tier == 3 or tier == 2 and t.shots % 3 == 0)
            for n in range(1 + int(twin)):
                source = (t.cell[0] + (n - 0.5) * 0.25, t.cell[1]) if twin else t.cell
                speed = PROJECTILE_SPEED[t.kind]
                game.shots.append(
                    Shot(
                        t.kind,
                        tier,
                        t.damage,
                        source,
                        enemy,
                        enemy.pos,
                        freeze,
                        duration=max(0.05, dist(source, enemy.pos) / speed),
                    )
                )
