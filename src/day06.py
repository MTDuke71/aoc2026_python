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

Part 2: create_all_rows gives every light a (row, col) on our own map, then
part2 tries the 8 orientations (swap, mirror x, mirror y), takes the shift
from light 1, and keeps the one that also lands lights 2 and 3 on their
anchors.  create_all_rows, orient and part2 were written by Claude on
request; part2_explore is the exploration that found the real answer by
hand, kept as written.
"""

import math
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day06.txt"
ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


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


# def walk_straight_part2(graph: dict[str, list[str]], previous: str, current: str, steps: int) -> tuple[str, str]:
#     """Take `steps` straight steps; return the last two lights, (previous, current)."""
#     coords = {}
#     coords[previous] = (0, 0)
#     for i in range(steps):
#         coords[current] = (0, i+1)
#         #print(f"Step {i}: previous={previous}, current={current}")
#         #print(f"Current graph state: {graph[current]}")
#         previous, current = current, step_straight(graph, previous, current)
#     coords[current] = (0, steps+1)
#     print(f"Coordinates after step {i}: {coords}")
#     return previous, current,coords


def create_all_rows(graph: dict[str, list[str]]) -> dict[str, tuple[int, int]]:
    """Light ID -> (row, col) for every light, on my own map.

    Row 0 is the side starting at a corner, walked straight with
    step_straight.  Every later row is filled from the row above it: the
    light at (row - 1, col) has up to four neighbours, and all of them are
    already placed except the one directly below it, at (row, col).
    """
    size = math.isqrt(len(graph))
    corner = find_corner_nodes(graph)[0]

    # grid[row][col] is the light ID there, so the row above is easy to read.
    grid = []
    coords = {}

    # Row 0: corner, its first neighbour, then straight on to the far corner.
    row0 = [corner, graph[corner][0]]
    previous, current = corner, graph[corner][0]
    for _ in range(size - 2):
        previous, current = current, step_straight(graph, previous, current)
        row0.append(current)
    grid.append(row0)
    for col in range(size):
        coords[row0[col]] = (0, col)

    # Rows 1 .. size-1: each light is the one unplaced neighbour of the light above.
    for row in range(1, size):
        this_row = []
        for col in range(size):
            above = grid[row - 1][col]
            below = [n for n in graph[above] if n not in coords]
            if len(below) != 1:
                raise ValueError(f"expected one unplaced light below {above}, found {below}")
            coords[below[0]] = (row, col)
            this_row.append(below[0])
        grid.append(this_row)

    return coords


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


def mirrorx_coords(coords: tuple[int, int], dx: int) -> tuple[int, int]:
    x, y = coords
    return (dx - x, y)


def mirrory_coords(coords: tuple[int, int], dy: int) -> tuple[int, int]:
    x, y = coords
    return (x, dy - y)


def swap_coords(coords: tuple[int, int]) -> tuple[int, int]:
    x, y = coords
    return (y, x)


def orient(point: tuple[int, int], swap: bool, flip_x: bool, flip_y: bool, bound: int) -> tuple[int, int]:
    """Apply one of the 8 orientations to a (row, col) point: swap, then mirror each axis."""
    if swap:
        point = swap_coords(point)
    if flip_x:
        point = mirrorx_coords(point, bound)
    if flip_y:
        point = mirrory_coords(point, bound)
    return point


def part2(parsed: list[str], anchors: dict[int, tuple[int, int]] = ANCHORS, target: int = 2026) -> str:
    graph = build_graph(parsed)
    coords = create_all_rows(graph)
    bound = math.isqrt(len(graph)) - 1

    # Try all 8 orientations.  For each one, the shift is whatever moves light 1
    # onto its anchor; the orientation is right if that same shift also puts
    # lights 2 and 3 on theirs.
    for swap in (False, True):
        for flip_x in (False, True):
            for flip_y in (False, True):
                x1, y1 = orient(coords["1"], swap, flip_x, flip_y, bound)
                shift_x = anchors[1][0] - x1
                shift_y = anchors[1][1] - y1

                fits = True
                for light in (2, 3):
                    x, y = orient(coords[str(light)], swap, flip_x, flip_y, bound)
                    if (x + shift_x, y + shift_y) != anchors[light]:
                        fits = False
                if fits:
                    x, y = orient(coords[str(target)], swap, flip_x, flip_y, bound)
                    return f"{x + shift_x},{y + shift_y}"

    raise ValueError("no orientation puts lights 1, 2 and 3 on their anchors")


def part2_explore(
    parsed: list[str], anchors: dict[int, tuple[int, int]] = ANCHORS, target: int = 2026
) -> str:
    """Matt's exploration that found x = 60 - row, y = col + 26; kept as written."""
    graph = build_graph(parsed)
    # print (graph['1'])
    # print(graph['2'])
    # print(graph['3'])
    # print(graph['2026'])
    # print(graph['999'])
    # print(graph['400'])
    coords = create_all_rows(graph)
    # print(coords)
    # print(len(coords))
    print(coords["1"], ANCHORS[1])
    x1, y1 = coords["1"]
    x1_1, y1_1 = ANCHORS[1]
    x2, y2 = coords["2"]
    x2_2, y2_2 = ANCHORS[2]
    print(coords["2"], ANCHORS[2])
    x3, y3 = coords["3"]
    x3_3, y3_3 = ANCHORS[3]
    print(coords["3"], ANCHORS[3])
    x2026, y2026 = coords["2026"]
    print(x1_1 - x1, y1_1 - y1)
    print(x2_2 - x2, y2_2 - y2)
    print(x3_3 - x3, y3_3 - y3)
    print(coords["2026"])
    x1r, y1r = mirrorx_coords(coords["1"], 40)
    x2r, y2r = mirrorx_coords(coords["2"], 40)
    x3r, y3r = mirrorx_coords(coords["3"], 40)
    x2026r, y2026r = mirrorx_coords(coords["2026"], 40)
    print(x1r, y1r)
    print(x2r, y2r)
    print(x3r, y3r)
    print(x2026r, y2026r)
    x1s, y1s = swap_coords(coords["1"])
    x2s, y2s = swap_coords(coords["2"])
    x3s, y3s = swap_coords(coords["3"])
    x2026s, y2026s = swap_coords(coords["2026"])
    print(x1s, y1s)
    print(x2s, y2s)
    print(x3s, y3s)
    print(x2026s, y2026s)
    x1rr, y1rr = mirrorx_coords((x1r, y1r), 40)
    x2rr, y2rr = mirrorx_coords((x2r, y2r), 40)
    x3rr, y3rr = mirrorx_coords((x3r, y3r), 40)
    x2026rr, y2026rr = mirrorx_coords((x2026r, y2026r), 40)
    print(x1rr, y1rr)
    print(x2rr, y2rr)
    print(x3rr, y3rr)
    print(x2026rr, y2026rr)
    x1rrr, y1rrr = mirrorx_coords((x1rr, y1rr), 40)
    x2rrr, y2rrr = mirrorx_coords((x2rr, y2rr), 40)
    x3rrr, y3rrr = mirrorx_coords((x3rr, y3rr), 40)
    x2026rrr, y2026rrr = mirrorx_coords((x2026rr, y2026rr), 40)
    print(x1rrr, y1rrr)
    print(x2rrr, y2rrr)
    print(x3rrr, y3rrr)
    print(x2026rrr, y2026rrr)
    x1rrrr, y1rrrr = mirrorx_coords((x1rrr, y1rrr), 40)
    x2rrrr, y2rrrr = mirrorx_coords((x2rrr, y2rrr), 40)
    x3rrrr, y3rrrr = mirrorx_coords((x3rrr, y3rrr), 40)
    x2026rrrr, y2026rrrr = mirrorx_coords((x2026rrr, y2026rrr), 40)
    print(x1rrrr, y1rrrr)
    print(x2rrrr, y2rrrr)
    print(x3rrrr, y3rrrr)
    print(x2026rrrr, y2026rrrr)
    coords_final = (60 - x2026, 26 + y2026)
    return str(coords_final)


def solve(raw: str) -> tuple[int, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed, anchors=ANCHORS, target=2026)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed, anchors=ANCHORS, target=2026)}")


if __name__ == "__main__":
    raise SystemExit(main())
