"""Day 6: Obscured Airfield.

Every test takes the `solution` fixture, so it runs against src/day06.py and,
once it exists, AI_src/day06.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1/part2 the right answers.

Besides the statement's example, the manuals below are built from a known
grid by `make_manual`, so the middle light is known by construction.  The
builder writes each connection from either end and in any order, which the
statement allows.  It writes each connection only once: the statement does
not promise that, but the example and the real input both do it (a 41 x 41
grid, 3,280 connections each listed once, IDs from 1 to 2026 with gaps;
checked 2026-12-07).

Part 2's answer is a coordinate pair, so part2 returns the text AoC accepts,
"x,y", not an int.  The statement's example uses its own anchor coordinates
and asks about light 7, so part2 takes two optional keyword arguments:

    part2(parsed, anchors={1: (x, y), 2: (x, y), 3: (x, y)}, target=2026)

Their defaults are the real puzzle's: lights 1, 2, 3 at 47,30 / 29,59 /
56,35, and target 2026.  The real input's lights 1, 2 and 3 are not in a
line, so exactly one orientation fits (checked 2026-12-07).
"""

import random

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (1298, "44,57")


EXAMPLE = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3\n"

# The statement's picture of the example.
EXAMPLE_GRID = [
    [4, 9, 2],
    [1, 6, 5],
    [3, 8, 7],
]


def make_manual(grid: list[list[int]], rng: random.Random) -> str:
    """An instruction manual for `grid`, in the statement's format.

    Each wire between orthogonal neighbours is written exactly once, under a
    randomly chosen end.  Lines and the IDs within a line are shuffled.
    """
    n = len(grid)
    wires = []
    for r in range(n):
        for c in range(n):
            if c + 1 < n:
                wires.append((grid[r][c], grid[r][c + 1]))
            if r + 1 < n:
                wires.append((grid[r][c], grid[r + 1][c]))
    lines: dict[int, list[int]] = {}
    for a, b in wires:
        if rng.random() < 0.5:
            a, b = b, a
        lines.setdefault(a, []).append(b)
    out = []
    for head, others in lines.items():
        rng.shuffle(others)
        out.append(f"{head}-{','.join(map(str, others))}")
    rng.shuffle(out)
    return "\n".join(out) + "\n"


def random_grid(n: int, rng: random.Random, max_id: int = 9999) -> list[list[int]]:
    ids = rng.sample(range(1, max_id + 1), n * n)
    return [ids[r * n : (r + 1) * n] for r in range(n)]


def middle(grid: list[list[int]]) -> int:
    return grid[len(grid) // 2][len(grid) // 2]


# ---- Part 1 -----------------------------------------------------------------


def test_part1_statement_example(solution):
    assert solution.part1(solution.parse_input(EXAMPLE)) == 6


def test_part1_example_lines_in_another_order(solution):
    lines = EXAMPLE.splitlines()
    raw = "\n".join(reversed(lines)) + "\n"
    assert solution.part1(solution.parse_input(raw)) == 6


@pytest.mark.parametrize("seed", range(10))
def test_part1_example_grid_any_manual(solution, seed):
    """However the example's wires are written down, the middle is still 6."""
    raw = make_manual(EXAMPLE_GRID, random.Random(seed))
    assert solution.part1(solution.parse_input(raw)) == 6


def test_part1_five_by_five_hand_grid(solution):
    grid = [
        [11, 12, 13, 14, 15],
        [21, 22, 23, 24, 25],
        [31, 32, 33, 34, 35],
        [41, 42, 43, 44, 45],
        [51, 52, 53, 54, 55],
    ]
    raw = make_manual(grid, random.Random(5))
    assert solution.part1(solution.parse_input(raw)) == 33


def test_part1_ids_that_are_prefixes_of_each_other(solution):
    """1, 12, 123, ... must be read as whole numbers, not as digit strings."""
    grid = [
        [1, 12, 123],
        [2, 1234, 21],
        [3, 13, 31],
    ]
    raw = make_manual(grid, random.Random(1))
    assert solution.part1(solution.parse_input(raw)) == 1234


@pytest.mark.parametrize(("n", "seed"), [(3, 1), (5, 2), (7, 3), (9, 4), (15, 5), (21, 6), (41, 7)])
def test_part1_random_grid(solution, n, seed):
    rng = random.Random(seed)
    grid = random_grid(n, rng)
    raw = make_manual(grid, rng)
    assert solution.part1(solution.parse_input(raw)) == middle(grid)


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(EXAMPLE.rstrip("\n"))) == 6


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up in the last ID of a line."""
    assert solution.part1(solution.parse_input(EXAMPLE.replace("\n", "\r\n"))) == 6


# ---- Part 2: place the grid by lights 1, 2, 3 ------------------------------

EXAMPLE_ANCHORS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

# The statement's placement puts the picture's rows along x and its columns
# along y: x = 10 + row, y = 20 + col.  Every light's position follows.
EXAMPLE_COORDS = {
    light: f"{10 + r},{20 + c}" for r, row in enumerate(EXAMPLE_GRID) for c, light in enumerate(row)
}


def test_part2_statement_example(solution):
    parsed = solution.parse_input(EXAMPLE)
    assert solution.part2(parsed, anchors=EXAMPLE_ANCHORS, target=7) == "12,22"


@pytest.mark.parametrize("light", sorted(EXAMPLE_COORDS))
def test_part2_example_every_light(solution, light):
    parsed = solution.parse_input(EXAMPLE)
    assert solution.part2(parsed, anchors=EXAMPLE_ANCHORS, target=light) == EXAMPLE_COORDS[light]


# The eight ways to rotate and flip a grid, as (row, col) -> (x, y) before the shift.
ORIENTATIONS = [
    lambda r, c: (r, c),
    lambda r, c: (c, -r),
    lambda r, c: (-r, -c),
    lambda r, c: (-c, r),
    lambda r, c: (r, -c),
    lambda r, c: (-c, -r),
    lambda r, c: (-r, c),
    lambda r, c: (c, r),
]


def placed_grid(n: int, rng: random.Random, orientation: int):
    """A random n x n grid holding lights 1, 2, 3 (not in a line) and a target.

    Returns (manual, anchors, target, expected "x,y").
    """
    cells = [(r, c) for r in range(n) for c in range(n)]
    while True:
        a1, a2, a3, t = rng.sample(cells, 4)
        if (a2[0] - a1[0]) * (a3[1] - a1[1]) != (a3[0] - a1[0]) * (a2[1] - a1[1]):
            break
    ids = iter(rng.sample(range(4, 10000), n * n))
    grid = [[next(ids) for _ in range(n)] for _ in range(n)]
    for light, (r, c) in zip((1, 2, 3), (a1, a2, a3), strict=True):
        grid[r][c] = light
    turn = ORIENTATIONS[orientation]
    dx, dy = rng.randint(-50, 50), rng.randint(-50, 50)

    def where(cell):
        x, y = turn(*cell)
        return x + dx, y + dy

    anchors = {1: where(a1), 2: where(a2), 3: where(a3)}
    x, y = where(t)
    return make_manual(grid, rng), anchors, grid[t[0]][t[1]], f"{x},{y}"


@pytest.mark.parametrize("orientation", range(8))
@pytest.mark.parametrize("n", [3, 5, 9, 41])
def test_part2_random_grid_any_orientation(solution, n, orientation):
    rng = random.Random(100 * n + orientation)
    manual, anchors, target, expected = placed_grid(n, rng, orientation)
    parsed = solution.parse_input(manual)
    assert solution.part2(parsed, anchors=anchors, target=target) == expected


def test_part2_target_is_an_anchor(solution):
    parsed = solution.parse_input(EXAMPLE)
    for light, (x, y) in EXAMPLE_ANCHORS.items():
        assert solution.part2(parsed, anchors=EXAMPLE_ANCHORS, target=light) == f"{x},{y}"


def test_part2_no_trailing_newline(solution):
    parsed = solution.parse_input(EXAMPLE.rstrip("\n"))
    assert solution.part2(parsed, anchors=EXAMPLE_ANCHORS, target=7) == "12,22"


def test_part2_crlf_input(solution):
    parsed = solution.parse_input(EXAMPLE.replace("\n", "\r\n"))
    assert solution.part2(parsed, anchors=EXAMPLE_ANCHORS, target=7) == "12,22"


@pytest.mark.parametrize(("n", "seed"), [(2, 1), (3, 2), (4, 3), (7, 4), (41, 5)])
def test_ai_positions_from_two_corner_distances(n, seed):
    """AI_src reads (row, col) off BFS distances from two corners on one side:
    r = (d_a + d_b - (n-1)) / 2,  c = (d_a - d_b + (n-1)) / 2.

    Pinned: on random grids, the positions are a valid placement -- n*n
    distinct cells inside the grid, and every wire joins two cells exactly
    one step apart -- which is only true if the identity holds.  Includes
    even n, where d_a + d_b - (n-1) must still come out even.
    """
    from conftest import implementations

    ai = dict(implementations(6))["ai"]  # loaded as ai_day06
    rng = random.Random(seed)
    grid = random_grid(n, rng)
    graph = ai.parse_input(make_manual(grid, rng))
    pos = ai.positions(graph)
    assert len(set(pos.values())) == n * n
    assert all(0 <= r < n and 0 <= c < n for r, c in pos.values())
    for light, wires in graph.items():
        for other in wires:
            (r1, c1), (r2, c2) = pos[light], pos[other]
            assert abs(r1 - r2) + abs(c1 - c2) == 1


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
