"""Day 12: Unfathomable Workshop -- Claude's version.

Comparison solution for src/day12.py.  Same five names, same answer.

The full map is 19**10 cells on a side, so nothing is ever drawn.  A room at
any level is summed up by one 4x4 table: the fewest steps from each of its
four doors to each other door, or None when there is no route.  Level 0 is
the mundane room, searched cell by cell.  The table for level L+1 comes from
the room's grid of names, each standing for a level-L room, searched door to
door with Dijkstra.  Nine levels (T's own grid plus eight expansions) and one
more search from T's left edge to its right edge give the answer.

Like src, this lets expanded rooms meet only through the doors in the middle
of their edges.  The statement doesn't promise that is enough, and on random
schematics it isn't.  The real input makes it enough: every room placed
off-centre on the edge of a grid has its outward door sealed off from its
other three, at every level.  `edges_sealed` checks that, and
tests/test_day12.py runs it on the real input.  (The statement's example
isn't sealed but happens to give the right answer anyway.)
"""

import heapq
import re
from collections import deque
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day12.txt"

TOP = "T"
EXPANSIONS = 8
STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))  # sides 0..3: up, right, down, left
ROOM = re.compile(r'Room "(.)":\n\n(.+?)\n\n(.+?)(?:\n\n|\Z)', re.DOTALL)

Table = tuple[tuple[int | None, ...], ...]  # Table[a][b]: door a to door b


def parse_input(raw: str) -> dict[str, tuple[list[str], list[str]]]:
    """Room name -> (grid of room names, mundane layout)."""
    text = raw.replace("\r\n", "\n").strip() + "\n\n"
    return {name: (grid.splitlines(), mundane.splitlines()) for name, grid, mundane in ROOM.findall(text)}


def door_cells(size: int) -> list[tuple[int, int]]:
    """The middle cell of each edge, in side order."""
    h = size // 2
    return [(0, h), (h, size - 1), (size - 1, h), (h, 0)]


def mundane_table(layout: list[str]) -> Table:
    """Breadth-first search from each door over the room's open cells."""
    size = len(layout)
    doors = door_cells(size)
    rows = []
    for start in doors:
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in STEPS:
                nxt = (r + dr, c + dc)
                if (
                    nxt not in dist
                    and 0 <= nxt[0] < size
                    and 0 <= nxt[1] < size
                    and layout[nxt[0]][nxt[1]] == "."
                ):
                    dist[nxt] = dist[(r, c)] + 1
                    queue.append(nxt)
        rows.append(tuple(dist.get(door) for door in doors))
    return tuple(rows)


State = tuple[int, int, int]  # (row, col, door) in a grid of rooms


def search(
    grid: list[str], tables: dict[str, Table], sources: list[State], targets: set[State], need: int
) -> dict:
    """Dijkstra from every source at 0; returns the targets reached, stopping at `need` of them."""
    size = len(grid)
    best = {}
    found = {}
    heap = [(0, *state) for state in sources]
    while heap:
        d, r, c, side = heapq.heappop(heap)
        if (r, c, side) in best:
            continue
        best[(r, c, side)] = d
        if (r, c, side) in targets:
            found[(r, c, side)] = d
            if len(found) == need:
                break
        for other, step in enumerate(tables[grid[r][c]][side]):  # across this room
            if step is not None and other != side:
                heapq.heappush(heap, (d + step, r, c, other))
        dr, dc = STEPS[side]  # through the door into the neighbour
        if 0 <= r + dr < size and 0 <= c + dc < size:
            heapq.heappush(heap, (d + 1, r + dr, c + dc, (side + 2) % 4))
    return found


def expand(rooms, tables: dict[str, Table]) -> dict[str, Table]:
    """Each room's door table one level up, from its grid of level-below rooms."""
    out = {}
    for name, (grid, _) in rooms.items():
        doors = [(*cell, side) for side, cell in enumerate(door_cells(len(grid)))]
        rows = [search(grid, tables, [door], set(doors), len(doors)) for door in doors]
        out[name] = tuple(tuple(row.get(target) for target in doors) for row in rows)
    return out


def edges_sealed(rooms, tables: dict[str, Table]) -> bool:
    """True when every off-centre room on a grid's edge has a dead-end outward door."""
    for grid, _ in rooms.values():
        size, h = len(grid), len(grid) // 2
        edges = (
            [(0, i) for i in range(size)],
            [(i, size - 1) for i in range(size)],
            [(size - 1, i) for i in range(size)],
            [(i, 0) for i in range(size)],
        )
        for side, cells in enumerate(edges):
            for r, c in cells[:h] + cells[h + 1 :]:
                row = tables[grid[r][c]][side]
                if any(step is not None for other, step in enumerate(row) if other != side):
                    return False
    return True


def levels(parsed) -> list[dict[str, Table]]:
    """Door tables for every room at levels 0 (mundane) to EXPANSIONS."""
    tables = [{name: mundane_table(mundane) for name, (_, mundane) in parsed.items()}]
    for _ in range(EXPANSIONS):
        tables.append(expand(parsed, tables[-1]))
    return tables


def part1(parsed) -> int:
    # T's grid is made of rooms expanded EXPANSIONS times; cross it from left to right.
    top = parsed[TOP][0]
    size = len(top)
    right_edge = {(r, size - 1, 1) for r in range(size)}
    (found,) = search(top, levels(parsed)[-1], [(r, 0, 3) for r in range(size)], right_edge, 1).values()
    return found


def part2(parsed) -> str:
    """Day 12 has no part 2 puzzle: the last star is for delivering the supplies."""
    return "Merry Christmas"


def solve(raw: str) -> tuple[int, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    main()
