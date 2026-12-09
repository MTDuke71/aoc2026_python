"""Day 6: Obscured Airfield -- Claude's version.

Comparison solution for src/day06.py.  Same five names, same answers.

Instead of walking the grid, it reads every light's (row, col) off two
breadth-first searches from two corners on the same side:

- from corner A at (0, 0), a light's distance is   d_a = r + c
- from corner B at (0, n-1), its distance is       d_b = r + (n - 1 - c)

so r = (d_a + d_b - (n - 1)) / 2 and c = (d_a - d_b + (n - 1)) / 2.  On a
grid graph the BFS distance between two lights is their Manhattan distance,
which is what makes those two formulas hold.

Part 1 is then the light at the centre position.  Part 2 tries the 8
orientations (swap or not, times a sign on each axis), takes the shift from
light 1, and keeps the orientation that also lands lights 2 and 3.
"""

import math
from collections import defaultdict, deque
from collections.abc import Callable
from itertools import product
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day06.txt"

ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
TARGET = 2026

Graph = dict[int, set[int]]
Point = tuple[int, int]


def parse_input(raw: str) -> Graph:
    """Light ID -> the IDs it is wired to, each wire recorded both ways.

    raw.split() splits on any whitespace, so a trailing \\r never reaches an ID.
    """
    graph: defaultdict[int, set[int]] = defaultdict(set)
    for line in raw.split():
        head, _, rest = line.partition("-")
        for other in map(int, rest.split(",")):
            graph[int(head)].add(other)
            graph[other].add(int(head))
    return dict(graph)


def distances(graph: Graph, start: int) -> dict[int, int]:
    """BFS hop count from `start` to every light."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for nxt in graph[light]:
            if nxt not in dist:
                dist[nxt] = dist[light] + 1
                queue.append(nxt)
    return dist


def positions(graph: Graph) -> dict[int, Point]:
    """Light ID -> (row, col) on our own map, from two corner BFS passes."""
    side = math.isqrt(len(graph)) - 1  # n - 1, the largest index
    corners = [light for light, wires in graph.items() if len(wires) == 2]
    d_a = distances(graph, corners[0])
    # The corner `side` hops away shares a side with A; the diagonal one is 2*side away.
    corner_b = next(c for c in corners if d_a[c] == side)
    d_b = distances(graph, corner_b)
    return {
        light: ((d_a[light] + d_b[light] - side) // 2, (d_a[light] - d_b[light] + side) // 2)
        for light in graph
    }


def part1(graph: Graph) -> int:
    mid = math.isqrt(len(graph)) // 2
    return next(light for light, pos in positions(graph).items() if pos == (mid, mid))


def orientations() -> list[Callable[[Point], Point]]:
    """The 8 ways to turn and flip a grid, as maps on (row, col), before any shift."""
    return [
        lambda p, swap=swap, sr=sr, sc=sc: (sr * p[swap], sc * p[not swap])
        for swap, sr, sc in product((False, True), (1, -1), (1, -1))
    ]


def part2(graph: Graph, anchors: dict[int, Point] = ANCHORS, target: int = TARGET) -> str:
    pos = positions(graph)
    for turn in orientations():
        x1, y1 = turn(pos[1])
        dx, dy = anchors[1][0] - x1, anchors[1][1] - y1

        def place(light: int, turn=turn, dx=dx, dy=dy) -> Point:
            x, y = turn(pos[light])
            return x + dx, y + dy

        if all(place(light) == anchors[light] for light in (2, 3)):
            x, y = place(target)
            return f"{x},{y}"
    raise ValueError("no orientation puts lights 1, 2 and 3 on their anchors")


def solve(raw: str) -> tuple[int, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
