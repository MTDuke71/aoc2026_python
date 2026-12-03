"""Day 2: Fulminating Farmland.

Every test takes the `solution` fixture, so it runs against src/day02.py and
AI_src/day02.py.  The two parse to different shapes (a list of lines vs one
string), so nothing asserts the shape of parse_input's result -- only that it
feeds part1/part2 the right answers and that CRLF parses the same as LF.
"""

import random

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (3926, 6259)


@pytest.mark.parametrize(
    ("program", "distance"),
    [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)],
)
def test_part1_statement_examples(solution, program, distance):
    assert solution.part1(solution.parse_input(f"{program}\n")) == distance


@pytest.mark.parametrize(
    ("program", "distance"),
    [("o", 1), ("r", 6), ("v", 5)],
)
def test_part1_single_step_from_red(solution, program, distance):
    """The statement's own one-step cases: from red, `o` is 1 away and `r` is 6."""
    assert solution.part1(solution.parse_input(f"{program}\n")) == distance


@pytest.mark.parametrize(
    ("program", "distance"),
    [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)],
)
def test_part2_statement_examples(solution, program, distance):
    assert solution.part2(solution.parse_input(f"{program}\n")) == distance


@pytest.mark.parametrize(
    ("program", "distance"),
    [("vvv", 17), ("rrv", 17), ("rro", 13), ("o", 1), ("ooo", 13)],
)
def test_part2_missing_colors(solution, program, distance):
    """No red (the first move can't be a 6); missing colors only after the last one used."""
    assert solution.part2(solution.parse_input(f"{program}\n")) == distance


def _rule_by_rule(program: str) -> int:
    """Part 2 exactly as the statement words it: before every move, take the
    remaining instruction that goes furthest.  O(n^2) and only for testing."""
    strip = "roygbv"

    def step(a, b):
        return (strip.index(b) - strip.index(a) - 1) % 6 + 1

    left, here, total = list(program), "r", 0
    while left:
        best = max(left, key=lambda c: step(here, c))
        left.remove(best)
        total += step(here, best)
        here = best
    return total


def test_part2_matches_the_statement_rule_on_random_programs(solution):
    """Both versions use every color in the fixed order r, v, b, g, y, o
    instead of choosing move by move.  Pin that the two agree."""
    rng = random.Random(2026)
    for _ in range(2000):
        program = "".join(rng.choice("roygbv") for _ in range(rng.randint(1, 20)))
        assert solution.part2(solution.parse_input(program + "\n")) == _rule_by_rule(program)


def test_part2_matches_the_statement_rule_on_real_input(solution, real_input):
    raw = real_input(2)
    assert solution.part2(solution.parse_input(raw)) == _rule_by_rule("".join(raw.split()))


def test_part2_statement_rearrangements_score_as_part1(solution):
    """The statement's rearranged programs, walked as-is, give the part 2 totals."""
    assert solution.part1(solution.parse_input("rrbbyy\n")) == 32
    assert solution.part1(solution.parse_input("rvvvbg\n")) == 33


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input("obbvb")) == 16


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \r; it must not be read as a waypoint."""
    assert solution.part1(solution.parse_input("obbvb\r\n")) == 16


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
