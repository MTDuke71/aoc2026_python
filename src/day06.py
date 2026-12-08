"""Day 6: Obscured Airfield.

The manual lists which lights are wired together.  The lights form a square
grid, wired to their up/down/left/right neighbours, so a corner light has 2
neighbours, a light on a side has 3, and an interior light has 4.

Part 1: start at a corner, walk half a side, turn inward, and walk the same
distance again.  The light you end on is the middle of the grid.

"Straight ahead" needs no coordinates.  Coming from `previous` to `current`,
the neighbours of `current` to the left and right each form a square with
`previous` (they share a second neighbour with it).  The one straight ahead
shares only `current`.  That rule holds along a side too, so one step
function does the whole walk.

part1_orig is the first working version, kept as written.  part1 is the same
walk, rewritten with helper functions.
"""

import math
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day06.txt"


def parse_input(raw: str) -> list[str]:
    return [line for line in raw.splitlines() if line.strip()]


def add_undirected_edge(graph, u, v):
    graph.setdefault(u, []).append(v)
    graph.setdefault(v, []).append(u)
    return graph


def find_corner_nodes(graph):
    """Return nodes that have exactly two neighbor."""
    return [node for node, neighbors in graph.items() if len(neighbors) == 2]


def find_edge_neighbor_nodes(graph, starting_node):
    neighbors = graph.get(starting_node, [])
    return [n for n in neighbors if len(graph.get(n, [])) == 3]


def find_inner_nodes(graph, starting_node):
    neighbors = graph.get(starting_node, [])
    return [n for n in neighbors if len(graph.get(n, [])) == 4]


def build_graph(parsed: list[str]) -> dict[str, list[str]]:
    """Light ID -> the IDs it is wired to.  Each wire is recorded both ways."""
    graph = {}
    for line in parsed:
        start, others = line.split("-")
        for other in others.split(","):
            add_undirected_edge(graph, start, other)
    return graph


def step_straight(graph: dict[str, list[str]], previous: str, current: str) -> str:
    """The neighbour of `current` directly in line with `previous` -> `current`.

    A neighbour to the left or right shares a second light with `previous`
    (the far corner of a small square); the one straight ahead shares only
    `current`.
    """
    for light in graph[current]:
        if light != previous and len(set(graph[light]) & set(graph[previous])) == 1:
            return light
    raise ValueError(f"nothing straight ahead of {previous} -> {current}")


def walk_straight(graph: dict[str, list[str]], previous: str, current: str, steps: int) -> tuple[str, str]:
    """Take `steps` straight steps; return the last two lights, (previous, current)."""
    for _ in range(steps):
        previous, current = current, step_straight(graph, previous, current)
    return previous, current


def part1(parsed: list[str]) -> int:
    graph = build_graph(parsed)
    half = math.isqrt(len(graph)) // 2
    corner = find_corner_nodes(graph)[0]

    # Along a side: the corner's first step is one of its two neighbours,
    # then half - 1 more steps reach the middle of that side.
    previous, current = walk_straight(graph, corner, graph[corner][0], half - 1)

    # Turn inward (a side light has one interior neighbour), then the same
    # number of steps again reaches the centre.
    previous, current = current, find_inner_nodes(graph, current)[0]
    _, current = walk_straight(graph, previous, current, half - 1)
    return int(current)


def part1_orig(parsed: list[str]) -> int:
    graph = {}
    for item in parsed:
        # print(item.split("-"))
        # print(item.split("-")[1].split(","))
        Start = item.split("-")[0]
        Others = item.split("-")[1].split(",")
        for other in Others:
            # print(f"{Start} is connected to {other}")
            add_undirected_edge(graph, Start, other)
    size = math.isqrt(len(graph))
    # print(size)
    # print(find_corner_nodes(graph))
    previous = find_corner_nodes(graph)[0]
    current = find_edge_neighbor_nodes(graph, previous)[0]
    # print(f"Starting at corner node: {previous}, first edge neighbor: {current}")
    for i in range(size // 2 - 1):
        next_node = None
        edges = find_edge_neighbor_nodes(graph, current)
        # print(edges, i)
        for edge in edges:
            if edge != previous:
                next_node = edge
        previous = current
        current = next_node
        # print(f"Next Edge of {previous}: {current}",i)
    print(f"Final Edge of {previous}: {current}")
    first_inner = find_inner_nodes(graph, current)
    print(f"Inner nodes of {current}: {first_inner}")
    previous = current
    current = first_inner[0]
    print(previous, current)
    for i in range(size // 2 - 1):
        next_node = None
        edges = find_inner_nodes(graph, current)
        previous_edges = graph[previous]
        print(edges, previous_edges, previous, i)
        for edge in edges:
            neighbors = graph[edge]
            print(f"Neighbors of {edge}: {neighbors}")
            if len(set(neighbors) & set(previous_edges)) == 1:
                next_node = edge
        previous = current
        current = next_node
        print(f"Next Edge of {previous}: {current}", i)

    return int(current)


def part2(parsed: list[str]) -> int:
    raise NotImplementedError("day06 part2")


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
