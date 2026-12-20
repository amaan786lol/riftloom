from dataclasses import dataclass

from data.balance import (
    BUFF_POWER,
    BUFF_RATE,
    BUFF_REACH,
    SELL_PERCENT,
    TARGETS,
    TOWERS,
)
from data.lands import Cell
from game.board import Point, dist
from game.enemies import Enemy


@dataclass(eq=False)
class Tower:
    kind: int
    cell: Cell
    tier: int = 0
    ready_in: float = 0.0
    flash: float = 0.0
    shots: int = 0
    priority: int = 0
    aim: Point | None = None
    aura: int = -1
    sleeping: bool = False

    @property
    def spec(self):
        return TOWERS[self.kind]

    @property
    def upgrade_price(self) -> int | None:
        if self.tier < 3:
            return self.spec.costs[self.tier + 1]
        return None

    @property
    def refund(self) -> int:
        return sum(self.spec.costs[: self.tier + 1]) * SELL_PERCENT // 100

    def radius(self, lens: float) -> float:
        extra = BUFF_REACH[self.aura] if self.aura >= 0 else 0
        return self.spec.radius[self.tier] * lens + extra

    @property
    def damage(self) -> float:
        bonus = BUFF_POWER[self.aura] if self.aura >= 0 else 0
        return self.spec.damage[self.tier] * (1 + bonus)

    @property
    def interval(self) -> float:
        bonus = BUFF_RATE[self.aura] if self.aura >= 0 else 0
        return self.spec.delay[self.tier] / (1 + bonus)

    def target(self, enemies: list[Enemy], lens: float) -> Enemy | None:
        radius = self.radius(lens)
        options = [
            e
            for e in enemies
            if e.alive and (self.kind != 1 or not e.air) and dist(self.cell, e.pos) <= radius
        ]
        if TARGETS[self.priority] == "Strong":
            return max(options, key=lambda e: (e.hp, -e.remaining), default=None)
        if TARGETS[self.priority] == "Air":
            return min(options, key=lambda e: (not e.air, e.remaining), default=None)
        return min(options, key=lambda e: e.remaining, default=None)


def refresh_auras(towers: dict[Cell, Tower], lens: float) -> None:
    """Recompute only when the layout, tier or weave changes."""
    sources = [t for t in towers.values() if t.kind == 5 and not t.sleeping]
    for tower in towers.values():
        tower.aura = -1
        if tower.kind != 5:
            tower.aura = max(
                (s.tier for s in sources if dist(s.cell, tower.cell) <= s.radius(lens)), default=-1
            )
