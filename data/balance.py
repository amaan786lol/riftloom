"""Numbers are in tiles, seconds and shards. Tier zero is the purchase."""

from dataclasses import dataclass
from random import Random

START_CASH = 325
START_LIVES = 18
SELL_PERCENT = 75
TICK = 1 / 60
WEAVE_TIME = 8.0
WEAVE_COOLDOWN = 22.0
LAP_RADIUS = 1.15
FINAL_WAVE = 10
JUMP_RADIUS = 2.12
HEAL_RADIUS = 2.35
HEAL_PERIOD = 2.4
HEAL_FRACTION = 0.10
FROST_SLOW = (0.35, 0.45, 0.48, 0.55)
FROST_TIME = 1.65
PROJECTILE_SPEED = (15.0, 7.0, 11.0)
BUFF_RATE = (0.23, 0.31, 0.38, 0.49)
BUFF_REACH = (0, 0.38, 0.50, 0.65)
BUFF_POWER = (0, 0, 0.16, 0.28)
BLAST_RADIUS = (1.16, 1.54, 1.62, 1.77)
JUMPS = (3, 5, 5, 7)
TARGETS = ("First", "Strong", "Air")


@dataclass(frozen=True)
class TowerSpec:
    name: str
    color: str
    role: str
    costs: tuple[int, ...]
    damage: tuple[int, ...]
    radius: tuple[float, ...]
    delay: tuple[float, ...]
    upgrades: tuple[str, ...]


TOWERS = (
    TowerSpec(
        "Kestrel",
        "#ffbd53",
        "Rapid fire / weak vs plate",
        (70, 65, 120, 215),
        (7, 9, 12, 16),
        (2.55, 2.83, 3.02, 3.25),
        (0.23, 0.20, 0.17, 0.14),
        ("Longer barrel / faster fire", "Twin shot every third volley", "Twin fire / half armour"),
    ),
    TowerSpec(
        "Kiln",
        "#ff7956",
        "Ground splash / no air",
        (115, 85, 145, 245),
        (42, 55, 72, 100),
        (2.9, 3.10, 3.26, 3.58),
        (1.48, 1.36, 1.26, 1.12),
        ("Blast radius +33%", "Strip 5 armour on impact", "Ignite ground for 2s"),
    ),
    TowerSpec(
        "Rime",
        "#66e6ff",
        "Chill / low damage",
        (85, 70, 130, 205),
        (10, 15, 21, 29),
        (2.56, 2.89, 3.10, 3.3),
        (0.79, 0.73, 0.64, 0.55),
        ("45% chill / wider reach", "Chill nearby targets too", "Freeze every third bolt"),
    ),
    TowerSpec(
        "Volta",
        "#c5a1ff",
        "Chain / needs a crowd",
        (130, 100, 160, 270),
        (22, 29, 42, 57),
        (2.82, 3.04, 3.32, 3.54),
        (0.92, 0.84, 0.74, 0.65),
        ("Arc to 5 targets", "Arcs ignore all armour", "7 targets / longer jumps"),
    ),
    TowerSpec(
        "Lance",
        "#ff98b6",
        "Pierces plate / slow",
        (145, 110, 170, 295),
        (95, 134, 201, 276),
        (5.1, 5.85, 6.28, 6.63),
        (2.38, 2.15, 1.96, 1.76),
        ("Long sight / +50% vs air", "Mark for +25% damage", "Cull non-boss below 25%"),
    ),
    TowerSpec(
        "Choir",
        "#73efaf",
        "Aura / strongest wins",
        (105, 90, 145, 225),
        (0, 0, 0, 0),
        (2.32, 2.66, 3.07, 3.46),
        (1.0, 1.0, 1.0, 1.0),
        ("Add range to allies", "Also boost power by 16%", "49% speed / 28% power"),
    ),
)


@dataclass(frozen=True)
class EnemySpec:
    name: str
    health: float
    speed: float
    reward: int
    leak: int
    armour: int
    trait: str


ENEMIES = {
    "dash": EnemySpec("Skitter", 46, 1.94, 6, 1, 0, "Sprints through gaps"),
    "tank": EnemySpec("Bastion", 332, 0.78, 15, 3, 2, "Heavy shell / high HP"),
    "wing": EnemySpec("Kite", 69, 1.53, 9, 2, 0, "Flies straight to core"),
    "guard": EnemySpec("Bulwark", 157, 1.01, 12, 2, 7, "Blocks 7 per hit"),
    "pod": EnemySpec("Bloom", 114, 1.22, 10, 2, 1, "Splits into 2 motes"),
    "heal": EnemySpec("Cantor", 121, 1.05, 13, 2, 0, "Heals nearby allies"),
    "boss": EnemySpec("The Regent", 3040, 0.68, 160, 99, 5, "Shields / calls Kites"),
    "bit": EnemySpec("Mote", 38, 1.83, 2, 1, 0, "Small and quick"),
}


@dataclass(frozen=True)
class Rule:
    name: str
    text: str


BOONS = (
    Rule("Cache", "Start with 60 extra shards"),
    Rule("Silk", "Weave recharges in 16s"),
    Rule("Lens", "All tower ranges +10%"),
    Rule("Mint", "Earn 15 more per wave"),
)
HAZARDS = (
    Rule("Gale", "Ground units move 9% faster"),
    Rule("Shell", "Enemies gain 10% health"),
    Rule("Storm", "Flying units gain 30% HP"),
    Rule("Cracks", "Start with 4 fewer lives"),
)


def roll_rules(seed: int) -> tuple[Rule, Rule]:
    rng = Random(seed)
    return rng.choice(BOONS), rng.choice(HAZARDS)


# Each group is emitted in order. Repeated groups put medics inside a pack.
WAVES = (
    (("dash", 10),),
    (("dash", 5), ("tank", 1), ("dash", 7)),
    (("dash", 4), ("wing", 4), ("dash", 4), ("tank", 2)),
    (("guard", 3), ("dash", 6), ("guard", 4), ("wing", 3)),
    (("pod", 3), ("tank", 2), ("pod", 3), ("dash", 5), ("wing", 3)),
    (("guard", 3), ("heal", 1), ("tank", 2), ("dash", 4), ("wing", 3)) * 2,
    (("pod", 3), ("heal", 1), ("guard", 3), ("wing", 4), ("tank", 2)) * 2,
    (("tank", 3), ("heal", 2), ("dash", 5), ("pod", 3), ("wing", 4)) * 2,
    (("guard", 4), ("tank", 2), ("heal", 1), ("wing", 4), ("pod", 2)) * 3,
    (
        ("tank", 3),
        ("guard", 3),
        ("boss", 1),
        ("heal", 2),
        ("pod", 5),
        ("wing", 5),
        ("guard", 4),
        ("tank", 2),
        ("heal", 1),
        ("dash", 8),
    ),
)


def health_scale(wave: int) -> float:
    early = min(10, wave) - 1
    late = max(0, wave - 10)
    return (1 + 0.10 * early + 0.016 * early**2 + 0.060 * max(0, early - 5) ** 2) * (
        1 + 0.18 * late + 0.016 * late**2
    )


def wave_bonus(wave: int) -> int:
    return 39 + 5 * min(wave, 15)
