"""Day 10: Icy Expanse -- Claude's version.

Comparison solution for src/day10.py.  Same five names, same answers.

Each robot is walled into its own area with one shelter (the input's layout,
pinned by tests/test_day10.py).  So a robot is a tiny state machine: its
states are the tiles of its area, each instruction maps a tile to a tile,
and the shelter is the accepting state.  parse_input builds those machines
once; both parts read them.

- Part 1: robots never interact, so the answer per region is the sum of each
  robot's own shortest distance to its shelter.
- Part 2: a broadcast moves every machine at once, so the state is the tuple
  of all their tiles.  A* over that tuple, as in src, with a stronger lower
  bound: besides "the robot farthest from its shelter", it also uses exact
  distances for *pairs* of robots (precomputed by searching backwards from
  "both in shelter"), wherever the pair's combined state space is small.
"""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import combinations
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day10.txt"

STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
PAIR_LIMIT = 40_000  # largest pair state space worth tabulating


@dataclass(frozen=True)
class Robot:
    """One robot's area.  Tile 0 is the start; move[t][k] is where step k leads from t."""

    move: tuple[tuple[int, ...], ...]
    shelter: frozenset[int]
    to_shelter: tuple[int, ...]  # fewest steps from each tile to the shelter


def bfs_back(move: dict, goals: set) -> dict:
    """Fewest steps from each state to any goal, searching backwards.  move[state] lists the next states."""
    back: dict = {}
    for t, nexts in move.items():
        for nxt in nexts:
            back.setdefault(nxt, []).append(t)
    dist = dict.fromkeys(goals, 0)
    queue = deque(goals)
    while queue:
        t = queue.popleft()
        for prev in back.get(t, ()):
            if prev not in dist:
                dist[prev] = dist[t] + 1
                queue.append(prev)
    return dist


def robot_at(rows: list[str], start: tuple[int, int]) -> Robot:
    index = {start: 0}
    order = [start]
    move = []
    for r, c in order:  # grows while iterating: a BFS over the area
        row = []
        for dr, dc in STEPS:
            nxt = (r + dr, c + dc) if rows[r + dr][c + dc] != "#" else (r, c)
            if nxt not in index:
                index[nxt] = len(order)
                order.append(nxt)
            row.append(index[nxt])
        move.append(tuple(row))
    shelter = frozenset(i for i, (r, c) in enumerate(order) if rows[r][c] == "S")
    dist = bfs_back(dict(enumerate(move)), set(shelter))
    return Robot(tuple(move), shelter, tuple(dist[t] for t in range(len(order))))


def parse_input(raw: str) -> list[list[Robot]]:
    blocks = [block for block in raw.replace("\r", "").split("\n\n") if block.strip()]
    regions = []
    for block in blocks:
        rows = block.strip("\n").splitlines()
        starts = [(r, c) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "@"]
        regions.append([robot_at(rows, s) for s in starts])
    return regions


def pair_table(a: Robot, b: Robot) -> dict[tuple[int, int], int]:
    """Exact broadcast distance to "both sheltered" from every pair of tiles."""
    tiles = [(p, q) for p in range(len(a.move)) for q in range(len(b.move))]
    move = {(p, q): [(a.move[p][k], b.move[q][k]) for k in range(4)] for p, q in tiles}
    goals = {(p, q) for p in a.shelter for q in b.shelter}
    return bfs_back(move, goals)


def broadcast(robots: list[Robot]) -> int:
    """Fewest broadcast instructions until every robot is in its shelter (A*)."""
    pairs = [
        (i, j, pair_table(robots[i], robots[j]))
        for i, j in combinations(range(len(robots)), 2)
        if len(robots[i].move) * len(robots[j].move) <= PAIR_LIMIT
    ]
    unreachable = float("inf")
    to_shelter = [r.to_shelter for r in robots]
    # columns[k][i][t]: where instruction k takes robot i from tile t.
    columns = [[tuple(row[k] for row in r.move) for r in robots] for k in range(4)]

    def lower_bound(state: tuple[int, ...]) -> float:
        bound = max(d[t] for d, t in zip(to_shelter, state))
        for i, j, table in pairs:
            bound = max(bound, table.get((state[i], state[j]), unreachable))
        return bound

    start = (0,) * len(robots)
    best = {start: 0}
    heap = [(lower_bound(start), 0, start)]  # (f, -g, state): on equal f, deepest first
    while heap:
        f, neg_g, state = heappop(heap)
        g = -neg_g
        if g != best[state]:
            continue
        if f == g:  # bound 0: every robot is in its shelter
            return g
        for column in columns:
            nxt = tuple(m[t] for m, t in zip(column, state))
            if g + 1 < best.get(nxt, unreachable):
                bound = lower_bound(nxt)
                if bound < unreachable:
                    best[nxt] = g + 1
                    heappush(heap, (g + 1 + bound, -(g + 1), nxt))
    raise ValueError("no instruction sequence shelters every robot")


def part1(parsed: list[list[Robot]]) -> int:
    return prod(sum(r.to_shelter[0] for r in robots) for robots in parsed)


def part2(parsed: list[list[Robot]]) -> int:
    return prod(broadcast(robots) for robots in parsed)


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
