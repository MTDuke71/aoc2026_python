"""Day 11: Sprawling Warehouse.

Every test takes the `solution` fixture, so it runs against src/day11.py and,
once it exists, AI_src/day11.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1 and part2 the right answers.

Part 1 always starts the accumulator at 2026, so each small program below
begins by moving it to whatever value the check needs.  Expected values were
checked outside the repo with a direct interpreter of the two instructions,
which also gives 3545 for the statement's example.

Part 1 checks, all from the statement:

- The worked example: 2026 runs to 3545.
- The statement's two one-line examples: 11, then `acc + -3` gives 8, then
  `93 - acc` gives 85; and from 90, `acc + 10 if acc < 100` gives 100 the
  first time and does nothing the second.
- The conditions are strict: `< Y` and `> Y` do nothing when acc equals Y.
- Negative X, negative Y, and the 14-digit values the real input uses.
- Instructions run once each, top to bottom.
- CRLF input (the real input has it) and a missing trailing newline (so does
  the real input).

Part 2 checks (how many starting values end at 2026), all from the statement:

- The worked example: 40 location IDs.  Each of the 40 the statement lists is
  also run forwards through part 1 and must give 2026.
- Small programs with none, one, two or three such IDs, including negative
  IDs and thresholds one either side of where the count changes.
- Four longer random programs.  Expected counts for these and the small
  programs come from an exhaustive scan outside the repo, which also
  reproduces the statement's list of 40 exactly.
- Shifting every location ID, even by 14 digits, does not change how many
  there are.
- solve() returns both parts from one parse.

AI_src helpers: undoing one step leaves at most one place where two ranges
touch (the condition's cut), and the edges of the ranges found for the real
input are confirmed by running the program forwards.
"""

import random
from itertools import pairwise

import pytest
from conftest import implementations

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (5477127, 121508139197538)

EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


# The location IDs the statement lists for the example.
EXAMPLE_LOCATIONS = [
    *(412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447),
    *(448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477),
    *(478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507),
]

# Random programs and their part 2 counts (see module docstring).
RANDOM_PROGRAMS = [
    (
        """\
acc = acc + 12 if acc > 2025
acc = acc + -52
acc = 3992 - acc
acc = acc + -54
acc = acc + -10 if acc < 2075
acc = 4078 - acc if acc > 1977
acc = acc + -8 if acc < 2066
acc = 4004 - acc if acc > 1998
""",
        0,
    ),
    (
        """\
acc = acc + -49 if acc < 2039
acc = acc + 39
acc = acc + -28 if acc < 2062
acc = 4070 - acc if acc > 2060
acc = acc + 59
acc = acc + -19 if acc > 2072
acc = 4109 - acc if acc < 2050
acc = 4109 - acc if acc > 2020
acc = acc + 47 if acc < 2011
acc = 4097 - acc if acc > 2003
acc = acc + 46 if acc > 2062
acc = acc + -20
""",
        3,
    ),
    (
        """\
acc = acc + 42
acc = acc + 56 if acc < 2040
acc = acc + 14
acc = 4025 - acc if acc < 2027
acc = acc + -43
acc = 4080 - acc if acc < 2027
acc = acc + -34 if acc > 2014
acc = 4052 - acc
""",
        6,
    ),
    (
        """\
acc = acc + 55 if acc > 2019
acc = acc + -33 if acc < 2025
acc = acc + 5 if acc < 2073
acc = acc + -10 if acc < 2070
acc = 4022 - acc if acc < 2073
acc = acc + -35 if acc > 2008
acc = acc + -25 if acc > 2042
acc = acc + 12 if acc > 2058
acc = acc + -51 if acc < 2025
acc = acc + 59 if acc < 2039
acc = acc + 9 if acc > 2029
acc = acc + -24 if acc > 2043
acc = acc + -24 if acc > 2060
""",
        7,
    ),
]


def part1_of(solution, raw: str) -> int:
    return solution.part1(solution.parse_input(raw))


def part2_of(solution, raw: str) -> int:
    return solution.part2(solution.parse_input(raw))


# ---- The statement's example -----------------------------------------------------------


def test_part1_statement_example(solution):
    assert part1_of(solution, EXAMPLE) == 3545


def test_statement_add_then_subtract(solution):
    """From 11: `acc + -3` gives 8, then `93 - acc` gives 85."""
    assert part1_of(solution, "acc = acc + -2015\n") == 11
    assert part1_of(solution, "acc = acc + -2015\nacc = acc + -3\n") == 8
    assert part1_of(solution, "acc = acc + -2015\nacc = acc + -3\nacc = 93 - acc\n") == 85


def test_statement_guarded_add_runs_once(solution):
    """From 90: `acc + 10 if acc < 100` gives 100, and a second copy does nothing."""
    prefix = "acc = acc + -1936\n"  # 2026 -> 90
    once = prefix + "acc = acc + 10 if acc < 100\n"
    twice = once + "acc = acc + 10 if acc < 100\n"
    assert part1_of(solution, prefix) == 90
    assert part1_of(solution, once) == 100
    assert part1_of(solution, twice) == 100


# ---- Each form on its own ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("program", "expected"),
    [
        ("acc = acc + 5\n", 2031),
        ("acc = acc + -5\n", 2021),
        ("acc = acc + 0\n", 2026),
        ("acc = 7 - acc\n", -2019),
        ("acc = -10 - acc\n", -2036),
        ("acc = 4052 - acc\n", 2026),
        ("acc = 5000 - acc\nacc = 5000 - acc\n", 2026),
    ],
    ids=["add", "add-negative", "add-zero", "subtract", "negative-x", "x-is-2acc", "subtract-twice"],
)
def test_unconditional(solution, program, expected):
    assert part1_of(solution, program) == expected


# ---- Conditions --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("program", "expected"),
    [
        ("acc = acc + 1 if acc < 2026\n", 2026),
        ("acc = acc + 1 if acc > 2026\n", 2026),
        ("acc = acc + 1 if acc < 2027\n", 2027),
        ("acc = acc + 1 if acc > 2025\n", 2027),
        ("acc = 100 - acc if acc < 2026\n", 2026),
        ("acc = 100 - acc if acc > 2025\n", -1926),
    ],
    ids=["lt-equal", "gt-equal", "lt-runs", "gt-runs", "subtract-lt-equal", "subtract-gt-runs"],
)
def test_conditions_are_strict(solution, program, expected):
    assert part1_of(solution, program) == expected


def test_condition_sees_the_value_before_its_own_instruction(solution):
    """Each condition tests acc as it is when that line runs, after every line above it."""
    program = "acc = acc + 1 if acc < 2027\nacc = acc + 1 if acc < 2027\nacc = acc + 100 if acc > 2026\n"
    assert part1_of(solution, program) == 2127


def test_negative_threshold(solution):
    program = "acc = 0 - acc\nacc = acc + 7 if acc > -2027\nacc = acc + 100 if acc < -2000\n"
    assert part1_of(solution, program) == -1919


def test_real_input_sized_numbers(solution):
    program = "acc = acc + 93583607298017\nacc = -24492822835554 - acc if acc > 93583607300042\n"
    assert part1_of(solution, program) == -118076430135597


# ---- Part 2 ------------------------------------------------------------------------------


def test_part2_statement_example(solution):
    assert len(EXAMPLE_LOCATIONS) == 40
    assert part2_of(solution, EXAMPLE) == 40


def test_statement_locations_all_give_2026(solution):
    """Part 1 starts at 2026, so a first line moves it to the location being checked."""
    for location in EXAMPLE_LOCATIONS:
        assert part1_of(solution, f"acc = acc + {location - 2026}\n" + EXAMPLE) == 2026


@pytest.mark.parametrize(
    ("program", "expected"),
    [
        ("acc = acc + 5\n", 1),  # 2021
        ("acc = 7 - acc\n", 1),  # -2019
        ("acc = acc + 10 if acc > 2020\n", 0),
        ("acc = acc + 10 if acc < 2016\n", 1),  # 2026
        ("acc = acc + 10 if acc < 2017\n", 2),  # 2016, 2026
        ("acc = acc + 10 if acc < 2026\n", 2),  # 2016, 2026
        ("acc = acc + 10 if acc < 2027\n", 1),  # 2016
        ("acc = acc + -10 if acc > 2036\n", 1),  # 2026
        ("acc = acc + -10 if acc > 2035\n", 2),  # 2026, 2036
        ("acc = acc + -10 if acc > 2026\n", 2),  # 2026, 2036
        ("acc = acc + -10 if acc > 2025\n", 1),  # 2036
        ("acc = 4000 - acc if acc < 2000\n", 2),  # 1974, 2026
        ("acc = 4052 - acc if acc < 3000\n", 1),  # 2026
        ("acc = acc + 5000 if acc < 0\n", 2),  # -2974, 2026
        ("acc = 2000 - acc if acc < 0\n", 2),  # -26, 2026
        ("acc = acc + 10 if acc < 2020\nacc = acc + 20 if acc < 2010\n", 3),  # 1996, 2016, 2026
    ],
)
def test_part2_small_program(solution, program, expected):
    assert part2_of(solution, program) == expected


@pytest.mark.parametrize(("program", "expected"), RANDOM_PROGRAMS, ids=["none", "three", "six", "seven"])
def test_part2_random_program(solution, program, expected):
    assert part2_of(solution, program) == expected


@pytest.mark.parametrize(
    "first",
    ["acc = acc + 1000", "acc = acc + -93583607298017", "acc = 24492822835554 - acc"],
    ids=["small", "14-digit", "14-digit-subtract"],
)
def test_part2_shifted_locations(solution, first):
    """An unconditional first line renames every location ID without merging or losing any."""
    assert part2_of(solution, first + "\n" + EXAMPLE) == 40


def test_solve_returns_both_parts(solution):
    assert solution.solve(EXAMPLE) == (3545, 40)


# ---- Input format -----------------------------------------------------------------------


def test_no_trailing_newline(solution):
    parsed = solution.parse_input(EXAMPLE.rstrip("\n"))
    assert solution.part1(parsed) == 3545
    assert solution.part2(parsed) == 40


@pytest.mark.parametrize("end", ["\r\n", ""], ids=["final-newline", "no-final-newline"])
def test_crlf_input(solution, end):
    """Windows-downloaded inputs carry \\r (the real input does); it must not end up in a number."""
    parsed = solution.parse_input("\r\n".join(EXAMPLE.splitlines()) + end)
    assert solution.part1(parsed) == 3545
    assert solution.part2(parsed) == 40


# ---- AI_src helpers ---------------------------------------------------------------------


def members(points: list[int]) -> set[int]:
    return {v for a, b in zip(points[::2], points[1::2], strict=True) for v in range(a, b)}


def test_undo_one_step_matches_a_scan_and_needs_one_join():
    """Two ranges can only come to touch at the condition's cut, so undo checks
    that one place instead of sorting and merging.  A strictly increasing list
    means no two ranges touch or overlap.
    """
    ai = dict(implementations(11))["ai"]  # loaded as ai_day11
    rng = random.Random(11)
    for _ in range(3000):
        points = sorted(rng.sample(range(-20, 21), 2 * rng.randint(0, 5)))
        step = ai.Step(
            rng.choice((1, -1)), rng.randint(-15, 15), rng.choice((None, "<", ">")), rng.randint(-20, 20)
        )
        before = ai.undo(points, step)
        assert all(a < b for a, b in pairwise(before)), (points, step)
        wanted = {v for v in range(-60, 61) if ai.run([step], v) in members(points)}
        assert members(before) == wanted, (points, step)


def test_real_input_range_edges_run_forwards():
    """The first and last value of a range end at 2026; the values just outside do not."""
    ai = dict(implementations(11))["ai"]
    if not ai.INPUT.exists():
        pytest.skip("no real input")
    program = ai.parse_input(ai.INPUT.read_text())
    points = [ai.ITEM, ai.ITEM + 1]
    for step in reversed(program):
        points = ai.undo(points, step)
    ranges = list(zip(points[::2], points[1::2], strict=True))
    for start, stop in ranges[:: len(ranges) // 500]:
        assert ai.run(program, start) == ai.run(program, stop - 1) == ai.ITEM
        assert ai.run(program, start - 1) != ai.ITEM
        assert ai.run(program, stop) != ai.ITEM


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
