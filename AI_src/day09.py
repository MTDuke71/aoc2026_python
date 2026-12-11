"""Day 9: Peaceful Parlor -- Claude's version.

Comparison solution for src/day09.py.  Same five names, same answers.

Part 1 is the same tile-by-tile deduction as src, driven by a work queue:
when a tile gets a shape, only its damaged neighbours are looked at again,
instead of sweeping the whole board until a sweep changes nothing.

Part 2 changes what is being decided.  src decides *tiles* (which of six
shapes goes here?).  This version decides *edges*: for every pair of adjacent
non-obstruction tiles, is there a connection between them or not?  A tile's
shape is just which two of its four edges are on.  Three rules propagate:

- a tile with 2 edges on has its other edges off;
- a tile with exactly 2 edges not yet off has both of them on;
- an edge that would join the two ends of one path is off, unless it is the
  edge that closes the loop through every tile.

The third rule is what src's `has_closed_subloop` checks after the fact.
Here every path keeps a pointer to its other end, so it is checked in O(1)
the moment an edge goes on.  When the rules stall, guess at a path end with
the fewest choices and backtrack on a contradiction, as src does.
"""

from collections import deque
from dataclasses import dataclass
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day09.txt"

PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
STEP = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}
REACHES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
SHAPE_OF = {frozenset(dirs): shape for shape, dirs in REACHES.items()}

Grid = list[list[str]]


def parse_input(raw: str) -> Grid:
    return [list(line.rstrip()) for line in raw.splitlines() if line.strip()]


def tile(grid: Grid, x: int, y: int) -> str:
    """The tile at (x, y); off the board counts as an obstruction."""
    return grid[y][x] if 0 <= y < len(grid) and 0 <= x < len(grid[0]) else "#"


def print_time(grid: Grid) -> int:
    return sum(
        PRINT_TIMES[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in PRINT_TIMES
    )


# ---- Part 1: tile deduction with a work queue ------------------------------------


def fits(grid: Grid, x: int, y: int, shape: str) -> bool:
    """Shape agrees with every neighbour: reaches exactly the sides that reach back,
    treating a damaged neighbour as able to go either way."""
    for d, (dx, dy) in STEP.items():
        neighbour = tile(grid, x + dx, y + dy)
        reaches_back = OPPOSITE[d] in REACHES.get(neighbour, "")
        if d in REACHES[shape]:
            if neighbour != "." and not reaches_back:
                return False
        elif reaches_back:
            return False
    return True


def deduce(grid: Grid) -> Grid:
    grid = [row[:] for row in grid]
    queue = deque((x, y) for y, row in enumerate(grid) for x, ch in enumerate(row) if ch == ".")
    while queue:
        x, y = queue.popleft()
        if grid[y][x] != ".":
            continue
        shapes = [s for s in REACHES if fits(grid, x, y, s)]
        if len(shapes) == 1:
            grid[y][x] = shapes[0]
            queue.extend((x + dx, y + dy) for dx, dy in STEP.values() if tile(grid, x + dx, y + dy) == ".")
    return grid


# ---- Part 2: edge propagation and search ------------------------------------------

UNKNOWN, OFF, ON = -1, 0, 1


@dataclass
class Graph:
    """The fixed structure: tiles, the edges between them, who touches what."""

    cells: list[tuple[int, int]]  # cell id -> (x, y)
    edges: list[tuple[int, int]]  # edge id -> (cell a, cell b)
    incident: list[list[tuple[int, str]]]  # cell id -> [(edge id, direction from this cell)]
    between: dict[tuple[int, int], int]  # (cell a, cell b) either order -> edge id


@dataclass
class State:
    """Everything a guess can change; copied whole before each guess."""

    edge: list[int]  # edge id -> UNKNOWN / OFF / ON
    on: list[int]  # cell id -> edges on
    open: list[int]  # cell id -> edges still UNKNOWN
    end: list[int]  # cell id -> other end of its path (itself if bare, -1 if interior)
    edges_on: int

    def copy(self) -> "State":
        return State(self.edge[:], self.on[:], self.open[:], self.end[:], self.edges_on)


class Contradiction(Exception):
    pass


def build(grid: Grid) -> tuple[Graph, State]:
    cells = [(x, y) for y, row in enumerate(grid) for x, ch in enumerate(row) if ch != "#"]
    cell_id = {pos: i for i, pos in enumerate(cells)}
    edges, between = [], {}
    incident = [[] for _ in cells]
    for a, (x, y) in enumerate(cells):
        for d in "RD":  # each edge once: from its left or upper tile
            dx, dy = STEP[d]
            b = cell_id.get((x + dx, y + dy))
            if b is not None:
                e = len(edges)
                edges.append((a, b))
                between[a, b] = between[b, a] = e
                incident[a].append((e, d))
                incident[b].append((e, OPPOSITE[d]))
    graph = Graph(cells, edges, incident, between)
    n = len(cells)
    state = State([UNKNOWN] * len(edges), [0] * n, [len(es) for es in incident], list(range(n)), 0)
    return graph, state


def set_edge(g: Graph, s: State, e: int, value: int, todo: list[int]) -> None:
    if s.edge[e] != UNKNOWN:
        if s.edge[e] != value:
            raise Contradiction
        return
    s.edge[e] = value
    a, b = g.edges[e]
    s.open[a] -= 1
    s.open[b] -= 1
    todo += (a, b)
    if value == OFF:
        return
    if s.on[a] == 2 or s.on[b] == 2:
        raise Contradiction  # a third connection
    s.on[a] += 1
    s.on[b] += 1
    s.edges_on += 1
    end_a, end_b = s.end[a], s.end[b]
    if end_a == b:  # joins the two ends of one path: a loop closes
        if s.edges_on != len(g.cells):
            raise Contradiction  # ...but it leaves tiles out
        s.end[a] = s.end[b] = -1
        return
    s.end[end_a], s.end[end_b] = end_b, end_a
    for c in (a, b):
        if s.on[c] == 2:
            s.end[c] = -1
    # The merged path's two ends must not be joined directly -- unless that closes the full loop.
    closing = g.between.get((end_a, end_b))
    if closing is not None and s.edge[closing] == UNKNOWN and s.edges_on + 1 != len(g.cells):
        set_edge(g, s, closing, OFF, todo)


def propagate(g: Graph, s: State, todo: list[int]) -> None:
    while todo:
        c = todo.pop()
        if s.on[c] + s.open[c] < 2:
            raise Contradiction  # can no longer reach two neighbours
        if s.open[c] and s.on[c] == 2:
            value = OFF
        elif s.open[c] and s.on[c] + s.open[c] == 2:
            value = ON
        else:
            continue
        for e, _ in g.incident[c]:
            if s.edge[e] == UNKNOWN:
                set_edge(g, s, e, value, todo)


def search(g: Graph, s: State, stats: dict) -> State | None:
    stats["calls"] = stats.get("calls", 0) + 1
    # Branch at a path end (one edge on, needs exactly one more) with the fewest choices.
    ends = [c for c in range(len(g.cells)) if s.on[c] == 1]
    if not ends:
        return s if s.edges_on == len(g.cells) else None
    c = min(ends, key=lambda c: s.open[c])
    for e, _ in g.incident[c]:
        if s.edge[e] != UNKNOWN:
            continue
        trial = s.copy()
        try:
            todo: list[int] = []
            set_edge(g, trial, e, ON, todo)
            propagate(g, trial, todo)
        except Contradiction:
            continue
        result = search(g, trial, stats)
        if result is not None:
            return result
    return None


def repair(grid: Grid, stats: dict | None = None) -> Grid:
    """Every damaged tile filled in so all traces form one loop."""
    stats = {} if stats is None else stats
    g, s = build(grid)
    cell_id = {pos: i for i, pos in enumerate(g.cells)}
    todo = list(range(len(g.cells)))
    for (x, y), c in cell_id.items():
        shape = grid[y][x]
        if shape in REACHES:
            for e, d in g.incident[c]:
                set_edge(g, s, e, ON if d in REACHES[shape] else OFF, todo)
            if s.on[c] != 2:
                raise ValueError(f"{shape} at {(x, y)} points at an obstruction or the edge")
    propagate(g, s, todo)
    solved = search(g, s, stats)
    if solved is None:
        raise ValueError("no single loop covers every tile")
    out = [row[:] for row in grid]
    for c, (x, y) in enumerate(g.cells):
        out[y][x] = SHAPE_OF[frozenset(d for e, d in g.incident[c] if solved.edge[e] == ON)]
    return out


def part1(parsed: Grid) -> int:
    return print_time(deduce(parsed))


def part2(parsed: Grid) -> int:
    return print_time(repair(parsed))


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
