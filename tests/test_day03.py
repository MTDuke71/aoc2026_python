"""Day 3: Foggy Forest.

Every test takes the `solution` fixture, so it runs against src/day03.py and,
once it exists, AI_src/day03.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1/part2 the right answers.

The example maps are the statement's own, copied from the puzzle page's
<pre> blocks (the pasted day03.md lost the blank lines between them).

Part 2 in src finds every square exactly twice and halves the count; AI_src
finds each square once.  Neither shortcut is in the statement, so both are
pinned against `_squares_by_corner_set`, which collects each square as the set
of its four corners and so cannot count one twice.
"""

import random

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (334, 1620)


ONE_SQUARE = [
    "#...#\n.....\n.....\n.....\n#...#\n",
    ".#..#\n.....\n.....\n.#..#\n.....\n",
    ".....\n.....\n.##..\n.##..\n.....\n",
    "#.###\n.##.#\n##.##\n.#.#.\n.##.#\n",
]

TWO_SQUARES = [
    "#..#\n.##.\n.##.\n#..#\n",
    "#...#\n.....\n..#.#\n.....\n#.#.#\n",
    "#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#\n",
    ".##..\n.##.#\n.....\n#.##.\n..##.\n",
]

FIVE_SQUARES = "#.#.#\n.....\n#.#.#\n.....\n#.#.#\n"

THIRTY_SQUARES = "#####\n#####\n#####\n#####\n#####\n"


@pytest.mark.parametrize("grid", ONE_SQUARE)
def test_part1_statement_one_square(solution, grid):
    assert solution.part1(solution.parse_input(grid)) == 1


@pytest.mark.parametrize("grid", TWO_SQUARES)
def test_part1_statement_two_squares(solution, grid):
    assert solution.part1(solution.parse_input(grid)) == 2


def test_part1_statement_five_squares(solution):
    """Four small squares and one large one."""
    assert solution.part1(solution.parse_input(FIVE_SQUARES)) == 5


def test_part1_statement_thirty_squares(solution):
    assert solution.part1(solution.parse_input(THIRTY_SQUARES)) == 30


@pytest.mark.parametrize(
    "grid",
    [
        "#..#\n....\n#..#\n",  # rectangle, 4 wide by 3 tall
        "#...#\n.....\n#...#\n",  # rectangle, 5 wide by 3 tall
    ],
)
def test_part1_rectangle_is_not_a_square(solution, grid):
    assert solution.part1(solution.parse_input(grid)) == 0


def test_part1_square_must_be_grid_aligned(solution):
    """Four trees at the corners of a tilted square don't count."""
    assert solution.part1(solution.parse_input(".#.\n#.#\n.#.\n")) == 0


@pytest.mark.parametrize("grid", ["...\n...\n...\n", "#\n"])
def test_part1_no_square_possible(solution, grid):
    assert solution.part1(solution.parse_input(grid)) == 0


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(FIVE_SQUARES.rstrip("\n"))) == 5


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not be read as a map cell."""
    assert solution.part1(solution.parse_input(FIVE_SQUARES.replace("\n", "\r\n"))) == 5


# ---- Part 2: squares at any rotation -------------------------------------

P2_ONE_SQUARE = [
    "#...#\n.....\n.....\n.....\n#...#\n",
    ".#...\n....#\n.....\n#....\n...#.\n",
    "..#..\n.....\n#...#\n.....\n..#..\n",
    "....#..\n.......\n#......\n.......\n......#\n.......\n..#....\n",
]

P2_SIX_SQUARES = [
    "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#\n",
    "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..\n",
]

P2_FIVE_SQUARES = "#.###\n.##.#\n##.##\n.#.#.\n.##.#\n"

P2_196_SQUARES = "#######\n" * 7


@pytest.mark.parametrize("grid", P2_ONE_SQUARE)
def test_part2_statement_one_square(solution, grid):
    assert solution.part2(solution.parse_input(grid)) == 1


@pytest.mark.parametrize("grid", P2_SIX_SQUARES)
def test_part2_statement_six_squares(solution, grid):
    """Four small squares, a medium square, and a large square."""
    assert solution.part2(solution.parse_input(grid)) == 6


def test_part2_statement_five_squares(solution):
    """The same map is a one-square example in part 1."""
    assert solution.part2(solution.parse_input(P2_FIVE_SQUARES)) == 5


def test_part2_statement_196_squares(solution):
    assert solution.part2(solution.parse_input(P2_196_SQUARES)) == 196


def test_part2_tilted_square_now_counts(solution):
    """The diamond that part 1 rejects as not grid-aligned."""
    assert solution.part2(solution.parse_input(".#.\n#.#\n.#.\n")) == 1


@pytest.mark.parametrize(
    "grid",
    [
        "#..#\n....\n#..#\n",  # rectangle, 4 wide by 3 tall
        "#...#\n.....\n#...#\n",  # rectangle, 5 wide by 3 tall
    ],
)
def test_part2_rectangle_is_not_a_square(solution, grid):
    assert solution.part2(solution.parse_input(grid)) == 0


@pytest.mark.parametrize("grid", ["...\n...\n...\n", "#\n"])
def test_part2_no_square_possible(solution, grid):
    assert solution.part2(solution.parse_input(grid)) == 0


def test_part2_crlf_input(solution):
    raw = P2_SIX_SQUARES[1].replace("\n", "\r\n")
    assert solution.part2(solution.parse_input(raw)) == 6


def _squares_by_corner_set(grid: str, rotated: bool) -> int:
    """Reference count for testing only: O(T^2) over ordered pairs of trees.

    Every ordered pair (a, b) is tried as a side; the other two corners are
    the side turned 90 degrees.  Each square is stored as the frozenset of its
    corners, so finding it from several sides still counts it once.
    `rotated=False` keeps only horizontal and vertical sides (part 1).
    """
    trees = {(x, y) for y, line in enumerate(grid.splitlines()) for x, c in enumerate(line) if c == "#"}
    found = set()
    for a in trees:
        for b in trees:
            dx, dy = b[0] - a[0], b[1] - a[1]
            if a == b or (not rotated and dx != 0 and dy != 0):
                continue
            c, d = (b[0] - dy, b[1] + dx), (a[0] - dy, a[1] + dx)
            if c in trees and d in trees:
                found.add(frozenset((a, b, c, d)))
    return len(found)


def _random_grids(seed: int, count: int):
    rng = random.Random(seed)
    for _ in range(count):
        width, height, density = rng.randint(1, 9), rng.randint(1, 9), rng.random()
        rows = ("".join("#" if rng.random() < density else "." for _ in range(width)) for _ in range(height))
        yield "\n".join(rows) + "\n"


def test_part1_matches_corner_set_count_on_random_grids(solution):
    for grid in _random_grids(2026, 300):
        assert solution.part1(solution.parse_input(grid)) == _squares_by_corner_set(grid, rotated=False), grid


def test_part2_matches_corner_set_count_on_random_grids(solution):
    """Pins src's `// 2` (every square found by exactly two pairs) and AI_src's
    dx > 0 filter (every square found by exactly one) on 300 random grids."""
    for grid in _random_grids(2027, 300):
        assert solution.part2(solution.parse_input(grid)) == _squares_by_corner_set(grid, rotated=True), grid


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
