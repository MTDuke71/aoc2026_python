"""Day 1: Dusty Shed.

Every test takes the `solution` fixture, so it runs against src/day01.py and
AI_src/day01.py.  The two parse to different structures (a list of lines vs
a Counter), so nothing here asserts the shape of parse_input's result -- only
that it feeds part1/part2 the right answers and that CRLF parses the same as LF.
"""

from collections import Counter

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (11420235, 54025476)

# The statement's example list, one ID per line.
EXAMPLE = "57\n57\n55\n57\n76\n78\n57\n45\n43\n78\n43\n76\n43\n78\n57\n45\n57\n76\n43\n43\n76\n"

# Six IDs that are all prime, appearing 1..6 times, listed in a scrambled order.
# The product of any three distinct primes is unique to those three, so a wrong
# selection (counts swapped for IDs, an off-by-one, most vs least) can't land
# on the right number by accident.
#   id: 2  3  5  7 11 13
#   n:  1  2  3  4  5  6
PRIMES = "13\n2\n7\n11\n13\n5\n3\n13\n11\n7\n13\n5\n11\n3\n7\n13\n11\n5\n7\n13\n11\n"


def test_example_counts_are_what_the_statement_implies():
    """Sanity check on EXAMPLE itself: 57 x6, 43 x5, 76 x4, 78 x3, 45 x2, 55 x1."""
    assert Counter(EXAMPLE.split()) == {"57": 6, "43": 5, "76": 4, "78": 3, "45": 2, "55": 1}


def test_primes_fixture_counts():
    assert Counter(PRIMES.split()) == {"2": 1, "3": 2, "5": 3, "7": 4, "11": 5, "13": 6}


def test_part1_statement_example(solution):
    """76 * 57 * 43."""
    assert solution.part1(solution.parse_input(EXAMPLE)) == 186276


def test_part2_statement_example(solution):
    """45 * 78 * 55."""
    assert solution.part2(solution.parse_input(EXAMPLE)) == 193050


def test_solve_statement_example(solution):
    assert solution.solve(EXAMPLE) == (186276, 193050)


@pytest.mark.parametrize(("part", "want"), [("part1", 7 * 11 * 13), ("part2", 2 * 3 * 5)])
def test_primes(solution, part, want):
    assert getattr(solution, part)(solution.parse_input(PRIMES)) == want


def test_line_order_does_not_matter(solution):
    """Reversed input: the most common ID now shows up first, the least common last."""
    reversed_example = "\n".join(reversed(EXAMPLE.split())) + "\n"
    assert solution.solve(reversed_example) == (186276, 193050)


def test_no_trailing_newline(solution):
    assert solution.solve(EXAMPLE.rstrip("\n")) == (186276, 193050)


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \r; it must not end up in an ID."""
    crlf = EXAMPLE.replace("\n", "\r\n")
    assert solution.parse_input(crlf) == solution.parse_input(EXAMPLE)
    assert solution.solve(crlf) == (186276, 193050)


def test_real_input_has_no_tie_at_either_cut(real_input):
    """Both parts pick 'the three' by count; that is only well defined if the
    3rd and 4th counts differ at each end.  The statement never says what to
    do on a tie, and both solutions would silently break one by first
    appearance, so pin the property the answers depend on.
    """
    counts = sorted(Counter(real_input(1).split()).values())
    assert counts[-3] > counts[-4], "tie for 3rd most common"
    assert counts[2] < counts[3], "tie for 3rd least common"


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
