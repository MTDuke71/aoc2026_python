"""Day 8: Word Pass.

Every test takes the `solution` fixture, so it runs against src/day08.py and
AI_src/day08.py.  Both parts return the password as a string.

Three kinds of check, all from the statement:

- The worked example: the password for each part, plus every intermediate
  string the statement prints (step 1 to step 11), read back as a password
  starting at letter 1.
- `extend`, a direct simulation of the rule (copy N letters starting at the
  Nth, reversed, onto the end).  It is slow but obviously right, so random
  seeds and windows are checked against it, including windows that start or
  end exactly on a step boundary.
- Part 2's positions (~10**14) are far beyond any simulation.  There the
  check is the copy rule itself: the letters step n wrote are the letters at
  positions n .. 2n-1, reversed.  A window ending on step n's last letter
  must read as the reverse of the window starting at position n.

A seed of one letter is left out: step 2 would copy letters 2 and 3 of a
2-letter string, which the statement does not define.
"""

import random
import string

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = ("mdjtkvmdqwdjwvmd", "wtkvvwjdqwtkdmvw")

OFFSET = 100_000_000_000_000

EXAMPLE = "Seed: abcde\nPassword start: 60\nPassword length: 8\n"

# The string after each step of the statement's example (step 0 is the seed).
EXAMPLE_STEPS = [
    "abcde",
    "abcdea",
    "abcdeacb",
    "abcdeacbedc",
    "abcdeacbedccaed",
    "abcdeacbedccaedebcae",
    "abcdeacbedccaedebcaecdebca",
    "abcdeacbedccaedebcaecdebcaaccdebc",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
]


def params(seed: str, start: int, length: int) -> str:
    return f"Seed: {seed}\nPassword start: {start}\nPassword length: {length}\n"


def extend(seed: str, min_length: int) -> str:
    """The statement's rule, run forwards until the string has min_length letters."""
    s, n = seed, 1
    while len(s) < min_length:
        s += s[n - 1 : 2 * n - 1][::-1]
        n += 1
    return s


def length_after(n: int, seed_len: int) -> int:
    """Letters after n steps: step k adds k.  The statement's example: 5, 6, 8, 11, ..."""
    return seed_len + n * (n + 1) // 2


def read(solution, seed: str, start: int, length: int) -> str:
    """The password the solution reads (part 1's rule) at an arbitrary start."""
    return solution.part1(solution.parse_input(params(seed, start, length)))


# ---- The example ------------------------------------------------------------


def test_part1_statement_example(solution):
    assert solution.part1(solution.parse_input(EXAMPLE)) == "dceacbed"


def test_part2_statement_example(solution):
    assert solution.part2(solution.parse_input(EXAMPLE)) == "edebcaac"


def test_part2_is_part1_shifted_by_the_offset(solution):
    """Part 2 is part 1 with 100000000000000 added to the start, nothing else."""
    shifted = solution.parse_input(params("abcde", 60 + OFFSET, 8))
    assert solution.part1(shifted) == "edebcaac"


def test_example_steps_simulation_matches_statement():
    """Guards the test helpers: `extend` reproduces the statement's diagram."""
    assert all(extend("abcde", len(s)) == s for s in EXAMPLE_STEPS)
    assert [len(s) for s in EXAMPLE_STEPS] == [length_after(n, 5) for n in range(12)]


@pytest.mark.parametrize("step", range(12))
def test_example_step_strings(solution, step):
    expected = EXAMPLE_STEPS[step]
    assert read(solution, "abcde", 1, len(expected)) == expected


@pytest.mark.parametrize(
    ("start", "length", "expected"),
    [
        (1, 1, "a"),  # first letter of the seed
        (5, 1, "e"),  # last letter of the seed
        (6, 1, "a"),  # first letter step 1 wrote
        (4, 4, "deac"),  # straddles the end of the seed
        (60, 1, "d"),  # last letter step 10 wrote
        (61, 1, "c"),  # first letter step 11 wrote
        (59, 4, "cdce"),  # straddles the step 10 / step 11 boundary
        (71, 1, "c"),  # last letter in the diagram
    ],
)
def test_example_single_positions_and_boundaries(solution, start, length, expected):
    assert read(solution, "abcde", start, length) == expected


# ---- Against the simulation ---------------------------------------------------


@pytest.mark.parametrize("seed_len", [2, 3, 5, 8, 13])
def test_every_position_against_simulation(solution, seed_len):
    """Each single letter of the first 600, for seeds of several lengths."""
    seed = string.ascii_lowercase[:seed_len]
    full = extend(seed, 600)
    got = [read(solution, seed, p, 1) for p in range(1, 601)]
    assert "".join(got) == full[:600]


@pytest.mark.parametrize("rng_seed", range(20))
def test_random_windows_against_simulation(solution, rng_seed):
    rng = random.Random(rng_seed)
    seed = "".join(rng.choice(string.ascii_lowercase) for _ in range(rng.randint(2, 12)))
    start, length = rng.randint(1, 20_000), rng.randint(1, 40)
    full = extend(seed, start + length)
    assert read(solution, seed, start, length) == full[start - 1 : start - 1 + length]


@pytest.mark.parametrize("n", [3, 17, 100, 999, 2500])
def test_windows_on_step_boundaries_against_simulation(solution, n):
    """Windows ending on step n's last letter, starting on step n+1's first, and straddling both."""
    seed = "tqwjdmvk"
    end = length_after(n, len(seed))
    full = extend(seed, end + 10)
    for start, length in [(end, 1), (end + 1, 1), (end - 4, 9), (end - 9, 10), (end + 1, 10)]:
        assert read(solution, seed, start, length) == full[start - 1 : start - 1 + length]


def test_long_password(solution):
    seed = "tqwjdmvk"
    full = extend(seed, 5000)
    assert read(solution, seed, 1, 5000) == full[:5000]


# ---- At part 2's scale: the copy rule ------------------------------------------


@pytest.mark.parametrize("n", [14_142_135, 14_142_136, 14_142_200, 50_000_000])
def test_copy_rule_at_large_positions(solution, n):
    """Step n wrote positions L(n-1)+1 .. L(n) as positions n .. 2n-1 reversed.

    L(n) for these n is around 10**14 (part 2's range) and, for the last, about 1.25 * 10**15.
    """
    seed = "tqwjdmvk"
    end = length_after(n, len(seed))
    # The last 8 letters of step n's block are positions n .. n+7, reversed.
    assert read(solution, seed, end - 7, 8) == read(solution, seed, n, 8)[::-1]
    # The first 8 letters of step n+1's block are positions 2n+1 down to 2n-6.
    assert read(solution, seed, end + 1, 8) == read(solution, seed, 2 * n - 6, 8)[::-1]
    # Straddling the boundary: 4 of each.
    assert read(solution, seed, end - 3, 8) == (
        read(solution, seed, n, 4)[::-1] + read(solution, seed, 2 * n - 2, 4)[::-1]
    )


# ---- Input format -----------------------------------------------------------


def test_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(EXAMPLE.rstrip("\n"))) == "dceacbed"


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up in the seed or a number."""
    parsed = solution.parse_input(EXAMPLE.replace("\n", "\r\n"))
    assert solution.part1(parsed) == "dceacbed"
    assert solution.part2(parsed) == "edebcaac"


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
