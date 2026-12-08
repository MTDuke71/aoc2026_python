"""Day 5: Rhythmic Factory.

Every test takes the `solution` fixture, so it runs against src/day05.py and,
once it exists, AI_src/day05.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1/part2 the right answers.

Part 1 is the sum of the distinct values reachable from 0 in at most three
presses.  The small button sets below each pin one rule from the statement;
the comment beside each case lists the reachable values that make up its sum.
The real input has the example's layout: buttons on one line, space
separated (checked 2026-12-07).
"""

import itertools
import random

import pytest
from conftest import implementations

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (18798, 41088027)


EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]\n"


def test_part1_statement_example(solution):
    assert solution.part1(solution.parse_input(EXAMPLE)) == 4268


# One rule each, from the statement's button descriptions.
RULE_CASES = [
    # [A] on 0 replaces the 0, then appends: 0, 5, 55, 555
    ("append_single_digit", "[5]", 615),
    # A can be more than one digit: 0, 12, 1212, 121212
    ("append_multi_digit", "[12]", 122436),
    # Appending 0 to the screen's 0 still shows 0
    ("append_zero_to_zero", "[0]", 0),
    # [*A] on 0 leaves 0
    ("multiply_zero", "[*11]", 0),
    # Statement: 123 then [*11] -> 1353.  Reachable: 0, 123, 1353, 14883,
    # 123123, 1353123, 1354353, 123123123
    ("multiply_statement_trace", "[123] [*11]", 125970081),
    # Statement: 118 -> [/7] -> 16 -> [/7] -> 2 (rounded down).  Reachable: 0, 2,
    # 16, 118, 16118, 16874, 118118, 118118118
    ("divide_rounds_down", "[118] [/7]", 118269364),
    # 3 // 4 is 0: 0, 3, 8 (33 // 4), 33, 333
    ("divide_to_zero", "[3] [/4]", 377),
    # Statement: [0->8] on 0 gives 8
    ("replace_zero_screen", "[0->8]", 8),
    # Statement: 101 -> [1->8] -> 808 (every instance).  Reachable: 0, 101, 808,
    # 101101, 808101, 808808, 101101101
    ("replace_all_instances", "[101] [1->8]", 102820020),
    # Statement: 123 -> [oct] -> 173 -> [oct] -> 255.  Reachable: 0, 123, 173,
    # 255, 123123, 173123, 360363, 123123123
    ("oct_statement_trace", "[123] [oct]", 123780283),
    # [oct] of 0 is 0
    ("oct_of_zero", "[oct]", 0),
    # Statement: 26 -> [bksp] -> 2 -> [bksp] -> 0.  Reachable: 0, 2, 26, 226,
    # 262, 2626, 262626
    ("backspace_statement_trace", "[26] [bksp]", 265768),
    # [bksp] on 0 leaves 0
    ("backspace_on_zero", "[bksp]", 0),
]


@pytest.mark.parametrize(
    ("raw", "expected"), [(r, e) for _, r, e in RULE_CASES], ids=[n for n, _, _ in RULE_CASES]
)
def test_part1_button_rules(solution, raw, expected):
    assert solution.part1(solution.parse_input(raw + "\n")) == expected


def test_part1_at_most_three_not_exactly_three(solution):
    """Values from one and two presses count too: 5 + 55 + 555, not just 555."""
    assert solution.part1(solution.parse_input("[5]\n")) == 615


def test_part1_distinct_values_counted_once(solution):
    """[2][*1] reaches 2 again; the reachable set is still 0, 2, 22, 222."""
    assert solution.part1(solution.parse_input("[2] [*1]\n")) == 246


def test_part1_values_reached_several_ways_counted_once(solution):
    """[9][oct] reaches 0, 9, 11, 13, 99, 119, 143, 999 -- several by more than one path."""
    assert solution.part1(solution.parse_input("[9] [oct]\n")) == 1393


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(EXAMPLE.rstrip("\n"))) == 4268


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up inside the last button."""
    assert solution.part1(solution.parse_input(EXAMPLE.replace("\n", "\r\n"))) == 4268


# ---- Part 2: any number of presses, screen holds at most four digits -----


def test_part2_statement_example(solution):
    assert solution.part2(solution.parse_input(EXAMPLE)) == 35332647


P2_CASES = [
    # 55555 would be five digits, so [5] does nothing on 5555: 0, 5, 55, 555, 5555
    ("four_digit_limit", "[5]", 6170),
    # Statement: [*2] on 4096 -> 8192, on 8192 does nothing.  Appending 4096 to
    # a non-zero screen is always too long.  Reachable: 0, 4096, 8192
    ("statement_8192_trace", "[4096] [*2]", 12288),
    # 121212 is six digits: 0, 12, 1212
    ("multi_digit_append_blocked", "[12]", 1224),
    # Reachable: 0, 123, 173, 255, 377, 571, 1073, 2061, 4015, 7657
    ("oct_chain", "[123] [oct]", 16305),
]


@pytest.mark.parametrize(
    ("raw", "expected"), [(r, e) for _, r, e in P2_CASES], ids=[n for n, _, _ in P2_CASES]
)
def test_part2_cases(solution, raw, expected):
    assert solution.part2(solution.parse_input(raw + "\n")) == expected


def test_part2_no_trailing_newline(solution):
    assert solution.part2(solution.parse_input(EXAMPLE.rstrip("\n"))) == 35332647


def test_part2_crlf_input(solution):
    assert solution.part2(solution.parse_input(EXAMPLE.replace("\n", "\r\n"))) == 35332647


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)


# ---- AI_src only ----------------------------------------------------------


def test_ai_pruned_search_matches_every_sequence():
    """AI_src's reachable() never re-expands a value it has already seen.

    That is safe for "at most N presses" because a value first reached at
    depth d < N already had its successors explored at depth d + 1.  Pinned
    here against brute force over every sequence of up to 3 presses, on
    random button sets.
    """
    ai = dict(implementations(5))["ai"]  # loaded as ai_day05
    rng = random.Random(2026)
    kinds = [
        lambda: f"[{rng.randint(0, 99)}]",
        lambda: f"[*{rng.randint(1, 12)}]",
        lambda: f"[/{rng.randint(1, 12)}]",
        lambda: f"[{rng.randint(0, 9)}->{rng.randint(0, 9)}]",
        lambda: "[oct]",
        lambda: "[bksp]",
    ]
    for _ in range(200):
        raw = " ".join(rng.choice(kinds)() for _ in range(rng.randint(1, 6)))
        buttons = ai.parse_input(raw)
        brute = {0}
        for n in range(1, 4):
            for seq in itertools.product(buttons, repeat=n):
                v = 0
                for press in seq:
                    v = press(v)
                brute.add(v)
        assert ai.reachable(buttons, max_presses=3) == brute, raw
