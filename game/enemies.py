from dataclasses import dataclass

from data.balance import ENEMIES, HEAL_PERIOD
from game.board import Point


@dataclass
class Lap:
    center: Point
    angle: float
    length: float
    done: float = 0.0


@dataclass(eq=False)
class Enemy:
    uid: int
    kind: str
    wave: int
    lane: int
    pos: Point
    progress: float
    length: float
    maximum: float
    hp: float
    speed: float
    alive: bool = True
    slow: float = 0.0
    chilled: float = 0.0
    frozen: float = 0.0
    marked: float = 0.0
    shred: int = 0
    flash: float = 0.0
    pulse: float = HEAL_PERIOD / 2
    phase: int = 0
    shield: float = 0.0
    lap: Lap | None = None
    last_weave: int = 0

    @property
    def spec(self):
        return ENEMIES[self.kind]

    @property
    def air(self) -> bool:
        return self.lane == -1

    @property
    def remaining(self) -> float:
        extra = self.lap.length - self.lap.done if self.lap else 0
        return self.length - self.progress + extra

    def stride(self, dt: float) -> float:
        self.pulse -= dt
        self.flash = max(0.0, self.flash - dt)
        self.marked = max(0.0, self.marked - dt)
        self.shield = max(0.0, self.shield - dt)
        self.frozen = max(0.0, self.frozen - dt)
        self.chilled = max(0.0, self.chilled - dt)
        if not self.chilled:
            self.slow = 0.0
        return 0.0 if self.frozen else dt * self.speed * (1 - self.slow)
