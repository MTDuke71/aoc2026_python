"""Day 10: Icy Expanse.

Parse blank-line-separated region maps containing paths (.), crystals (#),
robots (@), and shelters (S). Find the minimum instructions needed to put
every robot in its own shelter, then multiply the results across regions.

Part 1 moves one robot per instruction. Breadth-first search finds each
robot's shortest distance to a shelter; sum these distances per region.
This relies on the robots' separate maze sections preventing interference
or competition for shelters.

Part 2 broadcasts each direction to every robot in a region. Blocked robots
stay put, and sheltered robots can move out again. Precompute tile transitions
and use A* over tuples of robot positions until all robots occupy shelters.
A multi-source BFS from shelters supplies nearest-shelter distances; their
maximum over the robots is a lower bound on the remaining broadcasts.
"""
import sys
from time import time
from collections import deque
from heapq import heappush, heappop
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day10.txt"

directions = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
]

def parse_input(raw: str) -> list[list[str]]:
    regions = []
    region = []

    for line in raw.splitlines():
        if line.strip():
            region.append(line)
        elif region:
            regions.append(region)
            region = []

    if region:
        regions.append(region)

    return regions

def bfs(grid, start):
    queue = deque([(start, 0)])
    visited = {start}

    height = len(grid)
    width = len(grid[0])

    while queue:
        (r, c), distance = queue.popleft()

        if grid[r][c] == 'S':
            return distance

        for dr, dc in directions:
            nr, nc = r + dr, c + dc

            if not (0 <= nr < height and 0 <= nc < width):
                continue

            if grid[nr][nc] == '#' or (nr, nc) in visited:
                continue

            visited.add((nr, nc))
            queue.append(((nr, nc), distance + 1))

def solve_region(region: list[str]) -> int:
    grid = region

    robots = [
        (r, c)
        for r, row in enumerate(grid)
        for c, tile in enumerate(row)
        if tile == '@'
    ]
    #print(robots)
    return sum(bfs(grid, robot) for robot in robots)

def solvep2(region):
    grid = region.splitlines()

    positions = {
        (r, c): i
        for i, (r, c) in enumerate(
            (r, c)
            for r, row in enumerate(grid)
            for c, tile in enumerate(row)
            if tile != '#'
        )
    }

    start = tuple(
        i for (r, c), i in positions.items()
        if grid[r][c] == '@'
    )

    shelters = {
        i for (r, c), i in positions.items()
        if grid[r][c] == 'S'
    }

    # Precompute transitions for every direction.
    moves = tuple(
        tuple(
            positions.get((r + dr, c + dc), i)
            for (r, c), i in positions.items()
        )
        for dr, dc in directions
    )

    # Multi-source BFS from all shelters.
    distance = [-1] * len(positions)
    queue = deque(shelters)
    for s in shelters:
        distance[s] = 0
    while queue:
        p = queue.popleft()
        for move in moves:
            q = move[p]
            if distance[q] == -1:
                distance[q] = distance[p] + 1
                queue.append(q)

    def heuristic(state):
        return max(distance[p] for p in state)

    # A* search.
    h = heuristic(start)
    queue = [(h, h, 0, start)]
    best = {start: 0}

    while queue:
        f, h, g, state = heappop(queue)
        if g != best[state]:
            continue
        if h == 0:
            return g
        ng = g + 1
        for move in moves:
            successor = tuple(move[p] for p in state)
            if successor == state:
                continue
            if ng >= best.get(successor, float('inf')):
                continue
            best[successor] = ng
            nh = heuristic(successor)
            heappush(
                queue,
                (ng + nh, nh, ng, successor)
            )

def part1(parsed: list[list[str]]) -> int:
    regions = parsed
    #print(len(regions))       # 5
    #print(regions[0])         # First region's rows
    #print(regions[0][1][1])   # '@' at row 1, column 1
    return prod(solve_region(region) for region in regions)

def part2(parsed: list[list[str]]) -> int:
    results = []

    for i, region in enumerate(parsed, 1):
        result = solvep2("\n".join(region))
        results.append(result)

    return (prod(results))

def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)

def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")

if __name__ == "__main__":
    raise SystemExit(main())
