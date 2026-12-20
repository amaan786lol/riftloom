"""Grid validation and projection, shared by the simulation and the view."""

from itertools import pairwise
from math import floor, hypot

from data.lands import COLS, LANDS, ROWS, Cell

Point = tuple[float, float]
DX, DY, SKEW = 47, 39, 5
X0, Y0 = 91, 119


def project(pos: Point) -> Cell:
    x, y = pos
    return round(X0 + x * DX - y * SKEW), round(Y0 + y * DY)


def unproject(pixel: Cell) -> Cell:
    x, y = pixel
    row = (y - Y0) / DY
    col = (x - X0 + row * SKEW) / DX
    return floor(col + 0.5), floor(row + 0.5)


def dist(a: Point, b: Point) -> float:
    return hypot(a[0] - b[0], a[1] - b[1])


def expand(bends: tuple[Cell, ...]) -> tuple[Cell, ...]:
    path = [bends[0]]
    for u, v in bends[1:]:
        x, y = path[-1]
        if (u == x) == (v == y):
            raise ValueError("Each road must have straight, nonempty segments")
        dx = (u > x) - (u < x)
        dy = (v > y) - (v < y)
        while (x, y) != (u, v):
            x, y = x + dx, y + dy
            path.append((x, y))
    if len(set(path)) != len(path):
        raise ValueError("Road crosses itself")
    return tuple(path)


class Board:
    def __init__(self, index: int):
        self.index = index
        self.land = LANDS[index]
        self.routes = tuple(expand(route) for route in self.land.routes)
        self.start, self.end = self.routes[0][0], self.routes[0][-1]
        self.roads = set().union(*self.routes)
        self.gates = self.roads - {self.start, self.end}
        all_cells = {(x, y) for x in range(COLS) for y in range(ROWS)}
        self.tiles = all_cells.difference(self.land.holes)
        self.buildable = self.tiles.difference(self.roads, self.land.rocks)
        if not self.roads <= self.tiles.difference(self.land.rocks):
            raise ValueError("Obstructed route")
        if any(r[0] != self.start or r[-1] != self.end for r in self.routes):
            raise ValueError("All lanes must join the same gates")
        self.air_length = dist(self.start, self.end)
        self.next_cells: dict[Cell, set[Cell]] = {}
        for route in self.routes:
            for a, b in pairwise(route):
                self.next_cells.setdefault(a, set()).add(b)

    def position(self, lane: int, distance: float) -> Point:
        if lane == -1:
            a, b = self.start, self.end
            t = min(1.0, distance / self.air_length)
        else:
            route = self.routes[lane]
            i = min(int(distance), len(route) - 2)
            a, b = route[i : i + 2]
            t = min(1.0, distance - i)
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
