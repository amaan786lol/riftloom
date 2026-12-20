"""Authoritative, display-independent rules. Only living enemies can resolve."""

from copy import copy
from dataclasses import dataclass
from random import SystemRandom

from data.balance import (
    ENEMIES,
    FINAL_WAVE,
    HEAL_FRACTION,
    HEAL_PERIOD,
    HEAL_RADIUS,
    START_CASH,
    START_LIVES,
    TICK,
    TOWERS,
    WEAVE_COOLDOWN,
    health_scale,
    roll_rules,
    wave_bonus,
)
from data.lands import Cell
from game import combat
from game.board import Board, Point
from game.enemies import Enemy
from game.towers import Tower, refresh_auras
from game.waves import Waves
from game.weave import Weave


@dataclass(frozen=True)
class Event:
    name: str
    pos: Point
    end: Point | None
    value: float


class Match:
    def __init__(self, land=0, endless=False, seed=None):
        self.board = Board(land)
        self.seed = SystemRandom().randrange(10**9) if seed is None else seed
        self.rules = roll_rules(self.seed)
        boon, hazard = (r.name for r in self.rules)
        self.lens = 1.1 if boon == "Lens" else 1.0
        self.cash = START_CASH + 60 * (boon == "Cache")
        self.lives = START_LIVES - 4 * (hazard == "Cracks")
        self.towers: dict[Cell, Tower] = {}
        self.enemies: list[Enemy] = []
        self.shots: list[combat.Shot] = []
        self.fires: list[combat.Fire] = []
        self.waves = Waves(endless)
        self.weave = Weave(16.0 if boon == "Silk" else WEAVE_COOLDOWN)
        self.result = ""
        self.events: list[Event] = []
        self.kills = 0
        self.leaks = 0
        self.time = 0.0
        self.uid = 0

    @property
    def fighting(self) -> bool:
        return bool(self.waves.active) and not self.result

    def emit(self, name: str, pos: Point, end: Point | None = None, value=0.0) -> None:
        self.events.append(Event(name, pos, end, value))

    def refresh(self) -> None:
        refresh_auras(self.towers, self.lens)

    def build_error(self, kind: int, cell: Cell) -> str:
        if self.result or not 0 <= kind < len(TOWERS):
            return "Unavailable"
        if cell in self.towers:
            return "Tile occupied"
        if cell not in self.board.buildable:
            return "Build on open ground"
        if self.cash < TOWERS[kind].costs[0]:
            return "Need more shards"
        return ""

    def build(self, kind: int, cell: Cell) -> Tower | None:
        if self.build_error(kind, cell):
            return None
        self.cash -= TOWERS[kind].costs[0]
        tower = Tower(kind, cell, priority=1 if kind == 4 else 0)
        self.towers[cell] = tower
        self.refresh()
        self.emit("build", cell, value=kind)
        return tower

    def upgrade(self, tower: Tower) -> bool:
        if self.result or self.towers.get(tower.cell) is not tower or tower.sleeping:
            return False
        cost = tower.upgrade_price
        if cost is None or self.cash < cost:
            return False
        self.cash -= cost
        tower.tier += 1
        self.refresh()
        self.emit("build", tower.cell, value=tower.kind)
        return True

    def sell(self, tower: Tower) -> bool:
        if self.result or self.towers.get(tower.cell) is not tower or tower.sleeping:
            return False
        del self.towers[tower.cell]
        self.cash += tower.refund
        self.refresh()
        self.emit("sell", tower.cell, value=tower.refund)
        return True

    def stitch(self, tower: Tower, gate: Cell) -> bool:
        if not self.fighting or self.towers.get(tower.cell) is not tower:
            return False
        if not self.weave.start(tower, gate, self.board):
            return False
        self.refresh()
        self.emit("weave", tower.cell, gate)
        return True

    def launch(self) -> bool:
        if self.result or not self.waves.launch():
            return False
        self.emit("wave", self.board.start, value=self.waves.number)
        return True

    def spawn(self, kind: str, wave: int, lane=0, progress=0.0) -> Enemy:
        self.uid += 1
        spec = ENEMIES[kind]
        hazard = self.rules[1].name
        if kind == "wing":
            lane = -1
        length = self.board.air_length if lane == -1 else len(self.board.routes[lane]) - 1
        hp = spec.health * health_scale(wave)
        hp *= 1.1 if hazard == "Shell" else 1.3 if hazard == "Storm" and lane == -1 else 1.0
        speed = spec.speed * (1.09 if hazard == "Gale" and lane != -1 else 1)
        speed *= 1 + 0.012 * min(wave - 1, 30)
        pos = self.board.position(lane, progress)
        enemy = Enemy(self.uid, kind, wave, lane, pos, progress, length, hp, hp, speed)
        self.enemies.append(enemy)
        self.waves.active[wave] += 1
        if kind == "boss":
            self.emit("regent", pos)
        return enemy

    def remove(self, enemy: Enemy, killed: bool) -> None:
        if not enemy.alive:
            return
        enemy.alive = False
        self.waves.active[enemy.wave] -= 1
        if not killed:
            self.leaks += 1
            self.lives = max(0, self.lives - enemy.spec.leak)
            self.emit("leak", self.board.end, value=enemy.spec.leak)
            return
        self.kills += 1
        self.cash += enemy.spec.reward
        self.emit("kill", enemy.pos, value=enemy.spec.reward)
        if enemy.kind == "pod":
            for offset in (0.0, -0.43):
                child = self.spawn("bit", enemy.wave, enemy.lane, max(0.0, enemy.progress + offset))
                child.last_weave = enemy.last_weave
                if enemy.lap:
                    child.pos = enemy.pos
                    child.lap = copy(enemy.lap)
                    child.lap.done = max(0.0, child.lap.done + offset)

    def ability(self, enemy: Enemy) -> None:
        if enemy.kind == "heal" and enemy.pulse <= 0:
            enemy.pulse = HEAL_PERIOD
            for ally in combat.nearby(self, enemy.pos, HEAL_RADIUS):
                if ally is enemy or ally.hp >= ally.maximum:
                    continue
                fraction = 0.025 if ally.kind == "boss" else HEAL_FRACTION
                ally.hp = min(ally.maximum, ally.hp + ally.maximum * fraction)
                self.emit("heal", ally.pos)
        elif enemy.kind == "boss" and enemy.phase < 2:
            if enemy.hp <= enemy.maximum * (0.70 - 0.35 * enemy.phase):
                enemy.phase += 1
                enemy.shield = 3.3
                self.emit("shield", enemy.pos)
                for j in range(3):
                    start = max(0.0, enemy.progress / enemy.length * self.board.air_length - j * 0.8)
                    self.spawn("wing", enemy.wave, progress=start)

    def step(self, dt=TICK) -> None:
        if not self.fighting:
            return
        self.time += dt
        if self.weave.tick(dt):
            self.refresh()
        due = self.waves.poll(dt, len(self.board.routes))
        if due:
            self.spawn(due[0], self.waves.number, due[1])
        # Resolve every crossing this tick before checking for victory.
        for enemy in tuple(self.enemies):
            if not enemy.alive:
                continue
            previous = enemy.pos
            event = self.weave.move(enemy, enemy.stride(dt), self.board)
            if event:
                self.emit("warp", previous, enemy.pos)
            if enemy.progress >= enemy.length:
                self.remove(enemy, killed=False)
            else:
                self.ability(enemy)
        if self.lives <= 0:
            self.result = "defeat"
            return
        combat.projectiles(self, dt)
        combat.fire_towers(self, dt)
        self.enemies = [e for e in self.enemies if e.alive]
        for number in self.waves.finish():
            bonus = wave_bonus(number) + 15 * (self.rules[0].name == "Mint")
            self.cash += bonus
            self.emit("clear", self.board.end, value=bonus)
        if not self.waves.active:
            for tower in self.towers.values():
                tower.flash = 0.0
            self.shots.clear()
            self.fires.clear()
            self.waves.waiting = 0.0
            if self.weave.anchor:
                self.weave.remaining = 0.0
                self.weave.tick(0.0)
                self.refresh()
            if not self.waves.endless and self.waves.cleared == FINAL_WAVE:
                self.result = "victory"
