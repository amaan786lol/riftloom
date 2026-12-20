"""Independent wave ledgers include pending spawns, summons and split children."""

from collections import Counter, deque
from dataclasses import dataclass, field
from functools import lru_cache
from random import Random

from data.balance import FINAL_WAVE, WAVES


@lru_cache(maxsize=48)
def lineup(number: int) -> tuple[str, ...]:
    if number <= FINAL_WAVE:
        return tuple(kind for kind, count in WAVES[number - 1] for _ in range(count))
    rng = Random(717 * number)
    pack = rng.choices(
        ("dash", "tank", "guard", "pod", "wing", "heal"),
        weights=(4, 4, 3, 3, 3, 1),
        k=min(90, 30 + number),
    )
    if number % 5 == 0:
        pack.insert(len(pack) // 3, "boss")
    return tuple(pack)


@dataclass
class Waves:
    endless: bool
    number: int = 0
    cleared: int = 0
    pending: deque[str] = field(default_factory=deque)
    active: Counter = field(default_factory=Counter)
    delay: float = 0.0
    waiting: float = 0.0
    sent: int = 0

    @property
    def can_send(self) -> bool:
        return (self.endless or self.number < FINAL_WAVE) and not self.pending and self.waiting <= 0

    def launch(self) -> bool:
        if not self.can_send:
            return False
        self.number += 1
        self.pending.extend(lineup(self.number))
        self.active[self.number] = 0
        self.delay = 0.0
        self.waiting = 4.0
        return True

    def poll(self, dt: float, lanes: int) -> tuple[str, int] | None:
        self.waiting = max(0.0, self.waiting - dt)
        if not self.pending:
            return None
        self.delay -= dt
        if self.delay > 0:
            return None
        self.delay += max(0.34, 0.92 - 0.045 * self.number)
        self.sent += 1
        # On four-lane boards alternate the first branch on successive spawns.
        lane = (self.sent - 1) % lanes
        if lanes == 4:
            lane = (0, 3, 1, 2)[lane]
        return self.pending.popleft(), lane

    def finish(self) -> list[int]:
        done = [
            n for n, count in self.active.items() if not count and (n != self.number or not self.pending)
        ]
        for n in done:
            del self.active[n]
        self.cleared += len(done)
        return done
