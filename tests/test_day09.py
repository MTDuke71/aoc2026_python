"""Day 9: Peaceful Parlor.

Every test takes the `solution` fixture, so it runs against src/day09.py and,
once it exists, AI_src/day09.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1 and part2 the right answers.

`print_time` below scores a grid exactly as the statement prices it: base time
times position factor (1 + row + 1000 * column), summed over every trace
character, with `.` and `#` costing nothing.  It does no deducing.  It is
pinned against the statement's numbers, then used to state expected answers
for grids whose deduced or repaired form is known.

Part 1 checks, all from the statement:

- The three worked examples.
- The statement's partly-deduced example grids, fed back in as input, reach
  the same answer, and so does the fully-deduced grid: once nothing more can
  be deduced, running it again changes nothing.
- A border of damaged traces around a block of obstructions has only one
  possible shape at every tile.  The 26-tall, 3-wide one contains the
  statement's bottom-right J worth 26338.
- Transposing or mirroring the board relabels the shapes but does not change
  what can be deduced.  The answer moves with the position factors, so these
  catch swapped rows and columns, or a corner shape confused with its mirror.

Part 2 checks, all from the statement (every trace forms a single closed
loop, so every damaged trace gets a shape).  Every board used here was checked
outside the repo to have exactly one such loop, so its repaired form, and so
its answer, is well defined:

- The two worked examples, and the statement's repaired boards.
- The same answer from any of the statement's partly- or fully-deduced
  grids, and from the repaired board itself.
- Damaged borders, including 2-tall and 2-wide ones that part 1 cannot
  finish: two separate loops are not a single circuit.
- The same transpose and mirror checks as part 1.
- solve() returns both parts from one parse.
"""

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (7987168531, None)

BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

EXAMPLE = """\
...#..
......
F...F.
L..7..
......
...#..
"""

# The statement's example after each step it shows, then the final result.
EXAMPLE_STEPS = [
    "F..#..\n......\nF...F.\nL..7..\n......\n...#..\n",
    "F.7#..\n......\nF...F.\nL..7..\n......\n...#..\n",
    "F-7#..\n......\nF...F.\nL..7..\n......\n...#..\n",
]
EXAMPLE_DEDUCED = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""

TINY = """\
F-7
|#|
L-J
"""

LARGER = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
LARGER_DEDUCED = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""

# Part 2: the statement's fully repaired boards.
EXAMPLE_REPAIRED = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""
LARGER_REPAIRED = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""


def print_time(grid: str) -> int:
    """The statement's price for every trace already drawn in grid.  No deduction."""
    rows = [line.rstrip("\r") for line in grid.splitlines() if line.strip()]
    return sum(
        BASE_TIME[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(rows)
        for c, ch in enumerate(row)
        if ch in BASE_TIME
    )


def part1_of(solution, grid: str) -> int:
    return solution.part1(solution.parse_input(grid))


# ---- Board transforms ---------------------------------------------------------
# Each maps a shape to the shape with the same connections after the transform.

TRANSPOSE = str.maketrans("|-F7LJ", "-|FL7J")  # swaps up<->left, down<->right
MIRROR_LR = str.maketrans("F7LJ", "7FJL")  # swaps left<->right
MIRROR_UD = str.maketrans("F7LJ", "LJF7")  # swaps up<->down


def rows_of(grid: str) -> list[str]:
    return [line for line in grid.splitlines() if line]


def transpose(grid: str) -> str:
    rows = rows_of(grid)
    return "".join("".join(row[c] for row in rows).translate(TRANSPOSE) + "\n" for c in range(len(rows[0])))


def mirror_lr(grid: str) -> str:
    return "".join(row[::-1].translate(MIRROR_LR) + "\n" for row in rows_of(grid))


def mirror_ud(grid: str) -> str:
    return "".join(row.translate(MIRROR_UD) + "\n" for row in rows_of(grid)[::-1])


# ---- Rings ----------------------------------------------------------------------


def ring(height: int, width: int, fill: str | None = None) -> str:
    """A one-tile border around a block of obstructions.

    With fill=None the border is drawn: F 7 L J at the corners, - along the
    top and bottom, | down the sides.  With fill="." every border tile is
    damaged instead.
    """
    rows = []
    for r in range(height):
        if r in (0, height - 1):
            left, right = ("F", "7") if r == 0 else ("L", "J")
            row = left + "-" * (width - 2) + right
        else:
            row = "|" + "#" * (width - 2) + "|"
        rows.append(row if fill is None else "".join(fill if ch != "#" else ch for ch in row))
    return "".join(row + "\n" for row in rows)


# ---- The helper, pinned to the statement --------------------------------------


def test_print_time_matches_statement():
    """Guards the helper: the statement's three totals, and its 26x3 J."""
    assert print_time(EXAMPLE_DEDUCED) == 290521
    assert print_time(TINY) == 50104
    assert print_time(LARGER_DEDUCED) == 1853455
    assert print_time(EXAMPLE_REPAIRED) == 662985
    assert print_time(LARGER_REPAIRED) == 2663193
    assert print_time("J") == 13  # top-left corner: factor 1
    assert print_time("...\n" * 25 + "..J\n") == 26338


def test_transforms_are_their_own_inverse():
    """Guards the helpers: applying each twice gives the board back."""
    for grid in (EXAMPLE, EXAMPLE_DEDUCED, EXAMPLE_REPAIRED, LARGER, LARGER_DEDUCED, LARGER_REPAIRED):
        for f in (transpose, mirror_lr, mirror_ud):
            assert f(f(grid)) == grid


# ---- The examples -------------------------------------------------------------


@pytest.mark.parametrize(
    ("grid", "expected"),
    [(EXAMPLE, 290521), (TINY, 50104), (LARGER, 1853455)],
    ids=["example", "tiny", "larger"],
)
def test_part1_statement_examples(solution, grid, expected):
    assert part1_of(solution, grid) == expected


@pytest.mark.parametrize("step", range(len(EXAMPLE_STEPS)))
def test_part1_from_partly_deduced_example(solution, step):
    """Each intermediate grid the statement shows still reaches 290521."""
    assert part1_of(solution, EXAMPLE_STEPS[step]) == 290521


@pytest.mark.parametrize(
    ("grid", "expected"),
    [(EXAMPLE_DEDUCED, 290521), (LARGER_DEDUCED, 1853455)],
    ids=["example", "larger"],
)
def test_part1_from_fully_deduced_grid(solution, grid, expected):
    """Nothing more can be deduced from the statement's final grids."""
    assert part1_of(solution, grid) == expected


def test_undamaged_board_is_just_priced(solution):
    """No damaged traces: the answer is the price of what is drawn."""
    for grid in (TINY, ring(26, 3), ring(7, 11)):
        assert part1_of(solution, grid) == print_time(grid)


def test_all_obstructions(solution):
    assert part1_of(solution, "#####\n#####\n") == 0


# ---- Fully determined boards -------------------------------------------------


@pytest.mark.parametrize(
    ("height", "width"),
    [(2, 2), (2, 3), (3, 2), (3, 3), (26, 3), (5, 9), (9, 5), (12, 40)],
)
def test_damaged_ring_is_fully_deduced(solution, height, width):
    """Every tile of a damaged border has exactly one possible shape."""
    assert part1_of(solution, ring(height, width, fill=".")) == print_time(ring(height, width))


def test_damaged_tiny_board(solution):
    """The statement's tiny board with every trace damaged deduces back to itself."""
    assert part1_of(solution, "...\n.#.\n...\n") == 50104


# ---- Symmetry -------------------------------------------------------------------


@pytest.mark.parametrize("transform", [transpose, mirror_lr, mirror_ud])
@pytest.mark.parametrize(
    ("grid", "deduced"),
    [(EXAMPLE, EXAMPLE_DEDUCED), (LARGER, LARGER_DEDUCED)],
    ids=["example", "larger"],
)
def test_transformed_board(solution, transform, grid, deduced):
    """Transform the board: the deduced board is the transformed deduced board."""
    assert part1_of(solution, transform(grid)) == print_time(transform(deduced))


# ---- Part 2 -----------------------------------------------------------------------


def part2_of(solution, grid: str) -> int:
    return solution.part2(solution.parse_input(grid))


@pytest.mark.parametrize(
    ("grid", "expected"),
    [(EXAMPLE, 662985), (LARGER, 2663193)],
    ids=["example", "larger"],
)
def test_part2_statement_examples(solution, grid, expected):
    assert part2_of(solution, grid) == expected


@pytest.mark.parametrize(
    "grid",
    [*EXAMPLE_STEPS, EXAMPLE_DEDUCED, EXAMPLE_REPAIRED],
    ids=["step1", "step2", "step3", "deduced", "repaired"],
)
def test_part2_example_from_any_stage(solution, grid):
    """Whatever stage of the example is the input, the repaired board is the same."""
    assert part2_of(solution, grid) == 662985


@pytest.mark.parametrize("grid", [LARGER_DEDUCED, LARGER_REPAIRED], ids=["deduced", "repaired"])
def test_part2_larger_from_any_stage(solution, grid):
    assert part2_of(solution, grid) == 2663193


def test_part2_tiny_board(solution):
    """The tiny board is already a closed loop, drawn or damaged."""
    assert part2_of(solution, TINY) == 50104
    assert part2_of(solution, "...\n.#.\n...\n") == 50104


@pytest.mark.parametrize(
    ("height", "width"),
    [(2, 2), (2, 3), (3, 2), (3, 3), (26, 3), (5, 9), (9, 5), (12, 40), (2, 4), (2, 10), (10, 2)],
)
def test_part2_damaged_ring(solution, height, width):
    """A damaged border repairs to the border: the only single closed loop."""
    assert part2_of(solution, ring(height, width, fill=".")) == print_time(ring(height, width))


@pytest.mark.parametrize("transform", [transpose, mirror_lr, mirror_ud])
@pytest.mark.parametrize(
    ("grid", "repaired"),
    [(EXAMPLE, EXAMPLE_REPAIRED), (LARGER, LARGER_REPAIRED)],
    ids=["example", "larger"],
)
def test_part2_transformed_board(solution, transform, grid, repaired):
    assert part2_of(solution, transform(grid)) == print_time(transform(repaired))


@pytest.mark.parametrize(
    ("grid", "expected"),
    [(EXAMPLE, (290521, 662985)), (LARGER, (1853455, 2663193))],
    ids=["example", "larger"],
)
def test_solve_returns_both_parts(solution, grid, expected):
    """One parse feeds both parts: part 1 running first must not disturb part 2."""
    assert solution.solve(grid) == expected


# ---- Input format ---------------------------------------------------------------


def test_no_trailing_newline(solution):
    parsed = solution.parse_input(LARGER.rstrip("\n"))
    assert solution.part1(parsed) == 1853455
    assert solution.part2(parsed) == 2663193


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up as a tile."""
    parsed = solution.parse_input(LARGER.replace("\n", "\r\n"))
    assert solution.part1(parsed) == 1853455
    assert solution.part2(parsed) == 2663193


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
