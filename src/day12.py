"""Day 12: Unfathomable Workshop.

Adapted from a Reddit solution.  Expand room T's grid of room names eight
times, deploy every room in mundane mode, and find the fewest steps from the
leftmost column to the rightmost.  The map is 19**10 cells wide, so it is
never built.  Each room becomes a 4x4 table of door-to-door distances: BFS
for the mundane level, then Dijkstra over (grid cell, door) states for each
level above.  Expanded rooms meet only through their middle doors, which the
real input makes safe (see tests/test_day12.py).

There is no part 2 puzzle: the last star is for delivering the supplies.
"""

import heapq
import math
from collections import defaultdict, deque
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day12.txt"

MOVES = [-1j, 1, 1j, -1]


def parse_input(raw: str) -> dict:
    rooms = {}
    raw = raw.replace("\r\n", "\n")  # CRLF input: blank lines are "\r\n\r\n", not "\n\n"
    blocks = [block.strip() for block in raw.split("\n\n")]

    # Each room is represented by a header, a recursive grid, and a mundane grid.
    for i in range(0, len(blocks), 3):
        header, recursive, mundane = blocks[i : i + 3]
        name = header.split('"')[1]
        rooms[name] = ({}, set())

        # Pair both grids so each recursive cell gets the same mundane coordinate.
        for r, (names, cells) in enumerate(zip(recursive.splitlines(), mundane.splitlines())):
            for c, (ch, cell) in enumerate(zip(names, cells)):
                rooms[name][0][c + r * 1j] = ch
                if cell == ".":
                        rooms[name][1].add(c + r * 1j)
    return rooms

def part1(data: dict) -> int:
    # Find the four door coordinates at the midpoints of each room's edges.
    size = math.isqrt(len(data["T"][0]))
    half = size // 2
    doors = [half * (1 + 1j) + half * move for move in MOVES]

    # Precompute BFS distances from every door to every other door in each room.
    tables = defaultdict(list)
    for name, (_, floor) in data.items():
        for door in doors:
            seen = defaultdict(lambda: math.inf, {door: 0})
            queue = deque([door])
            while queue:
                pos = queue.popleft()
                for move in MOVES:
                    nxt = pos + move
                    if nxt in floor and nxt not in seen:
                        seen[nxt] = seen[pos] + 1
                        queue.append(nxt)
            tables[name].append([seen[other] for other in doors])

    # Set up doorway traversals plus all possible entries from the left edge.
    starts = [[(door, side)] for side, door in enumerate(doors)]
    starts.append([(r * 1j, 3) for r in range(size)])

    # Rebuild doorway distances after each of the eight recursive expansions.
    for _ in range(9):
        expanded = defaultdict(list)
        crossing = {}
        for name, (layout, _) in data.items():
            for sources in starts:
                dist = defaultdict(lambda: math.inf)
                heap = [(0, pos.imag, pos.real, side) for pos, side in sources]

                # Dijkstra states track a recursive-grid cell and its entrance side.
                while heap:
                    d, r, c, side = heapq.heappop(heap)
                    pos = c + r * 1j
                    if (pos, side) in dist:
                        continue
                    dist[(pos, side)] = d

                    # Traverse the subroom and leave through any reachable door.
                    for other, step in enumerate(tables[layout[pos]][side]):
                        if step < math.inf:
                            heapq.heappush(heap, (d + step, r, c, other))

                    # Or cross directly into the adjacent recursive room.
                    nxt = pos + MOVES[side]
                    if nxt in layout:
                        heapq.heappush(heap, (d + 1, nxt.imag, nxt.real, (side + 2) % 4))
                expanded[name].append([dist[key] for key in zip(doors, range(4))])

            # Track the cheapest complete crossing of this room from left to right.
            crossing[name] = min(dist[(size - 1 + r * 1j, 1)] for r in range(size))
        tables = expanded
    return crossing["T"]


def part2(rooms: dict) -> str:
    return "Merry Christmas"


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    # Printed one part at a time so part 1's answer is on screen to submit
    # while part 2 is still raising NotImplementedError.
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
