"""One live stitch. Each traveller owns a return ticket to its original lane."""

from dataclasses import dataclass, field
from math import atan2, cos, sin, tau

from data.balance import LAP_RADIUS, WEAVE_COOLDOWN, WEAVE_TIME
from data.lands import Cell
from game.board import Board
from game.enemies import Enemy, Lap
from game.towers import Tower


@dataclass
class Weave:
    cooldown: float = WEAVE_COOLDOWN
    remaining: float = 0.0
    recharge: float = 0.0
    serial: int = 0
    anchor: Tower | None = None
    gate: Cell | None = None
    entries: dict[int, int] = field(default_factory=dict)
    caught: int = 0

    def start(self, anchor: Tower, gate: Cell, board: Board) -> bool:
        if self.recharge or self.anchor or gate not in board.gates:
            return False
        self.serial += 1
        self.anchor, self.gate = anchor, gate
        self.entries = {i: r.index(gate) for i, r in enumerate(board.routes) if gate in r}
        self.remaining, self.recharge = WEAVE_TIME, self.cooldown
        anchor.sleeping = True
        return True

    def tick(self, dt: float) -> bool:
        self.recharge = max(0.0, self.recharge - dt)
        self.remaining = max(0.0, self.remaining - dt)
        if self.anchor and not self.remaining:
            self.anchor.sleeping = False
            self.anchor, self.gate = None, None
            self.entries.clear()
            return True
        return False

    def move(self, enemy: Enemy, stride: float, board: Board) -> str:
        """Keep route progress while circling. Expiry only closes the entrance."""
        event = ""
        entry = self.entries.get(enemy.lane)
        if (
            self.anchor
            and self.gate
            and entry is not None
            and enemy.lap is None
            and enemy.last_weave != self.serial
            and enemy.progress <= entry + 0.46
            and enemy.progress + stride >= entry - 0.46
        ):
            x, y = self.anchor.cell
            angle = atan2(self.gate[1] - y, self.gate[0] - x)
            enemy.lap = Lap((x, y), angle, tau * LAP_RADIUS)
            enemy.last_weave = self.serial
            self.caught += 1
            event = "enter"
        lap = enemy.lap
        if lap:
            lap.done += stride
            if lap.done < lap.length:
                angle = lap.angle + tau * lap.done / lap.length
                enemy.pos = (
                    lap.center[0] + LAP_RADIUS * cos(angle),
                    lap.center[1] + LAP_RADIUS * sin(angle),
                )
                return event
            stride = lap.done - lap.length
            enemy.lap = None
            event = "return"
        enemy.progress += stride
        enemy.pos = board.position(enemy.lane, enemy.progress)
        return event
