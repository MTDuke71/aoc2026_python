"""Day 7: Lava Flows.

Every test takes the `solution` fixture, so it runs against src/day07.py and,
once it exists, AI_src/day07.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1 the right answer.

Part 1's answer is a coordinate pair, so part1 returns the text AoC accepts,
"x,y", not an int (the same convention as day 6).

Besides the statement's example, the manuals below are built from known
coordinates by `make_instructions`, so the SHOVEL's position is known by
construction.  The builder uses all three instruction forms, writes offsets
with explicit signs (including +0 and -0, as the example does), shuffles the
lines, and adds a few lines that refer to locations nothing defines, as the
example's `G is +0,-0 from H` does.  A "between" line is only written when the
midpoint is a whole number on both axes, since the statement only shows
whole-number coordinates.
"""

import random
import string

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = ("13156,13841", "18726,13976")


EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def signed(n: int, rng: random.Random) -> str:
    """An offset with an explicit sign; 0 is written as +0 or -0 at random."""
    if n == 0:
        return rng.choice(["+0", "-0"])
    return f"{n:+d}"


def make_instructions(rng: random.Random, count: int, decoys: int = 3) -> tuple[str, str]:
    """Random location instructions with a SHOVEL in them.

    Returns (manual, expected "x,y").  Locations are created in an order where
    each one only refers to locations created before it, then the lines are
    shuffled.  SHOVEL is the last location created.  References lean towards
    recently created locations, so SHOVEL ends up several steps away from the
    nearest "is at" line, not just one or two.
    """
    names: list[str] = []
    while len(names) < count - 1:
        name = "".join(rng.choice(string.ascii_uppercase) for _ in range(rng.randint(1, 6)))
        if name not in names and name != "SHOVEL":
            names.append(name)
    names.append("SHOVEL")

    def pick(known: list[str]) -> str:
        return rng.choice(known[-3:]) if rng.random() < 0.8 else rng.choice(known)

    pos: dict[str, tuple[int, int]] = {}
    lines = []
    for name in names:
        known = list(pos)
        kind = rng.choices(["at", "from", "between"], weights=[1, 10, 10])[0] if len(known) >= 2 else "at"
        if kind == "between":
            a = pick(known)
            pairs = [
                (a, b)
                for b in known
                if b != a and (pos[a][0] + pos[b][0]) % 2 == 0 and (pos[a][1] + pos[b][1]) % 2 == 0
            ]
            if pairs:
                a, b = rng.choice(pairs)
                pos[name] = ((pos[a][0] + pos[b][0]) // 2, (pos[a][1] + pos[b][1]) // 2)
                lines.append(f"{name} is between {a} and {b}")
                continue
            kind = "from"
        if kind == "from":
            base = pick(known)
            dx, dy = rng.randint(-400, 400), rng.randint(-400, 400)
            pos[name] = (pos[base][0] + dx, pos[base][1] + dy)
            lines.append(f"{name} is {signed(dx, rng)},{signed(dy, rng)} from {base}")
            continue
        pos[name] = (rng.randint(5000, 20000), rng.randint(5000, 20000))
        lines.append(f"{name} is at {pos[name][0]},{pos[name][1]}")

    # Lines about locations nobody defines, like the example's G and H.
    for i in range(decoys):
        ghost, other = f"ZZQ{'Q' * i}", f"ZZX{'X' * i}"
        lines.append(
            f"{ghost} is {signed(rng.randint(-50, 50), rng)},{signed(rng.randint(-50, 50), rng)} from {other}"
        )

    rng.shuffle(lines)
    x, y = pos["SHOVEL"]
    return "\n".join(lines) + "\n", f"{x},{y}"


# ---- Part 1 -----------------------------------------------------------------


def test_part1_statement_example(solution):
    assert solution.part1(solution.parse_input(EXAMPLE)) == "10185,13797"


def test_part1_example_lines_reversed(solution):
    raw = "\n".join(reversed(EXAMPLE.splitlines())) + "\n"
    assert solution.part1(solution.parse_input(raw)) == "10185,13797"


@pytest.mark.parametrize("seed", range(5))
def test_part1_example_lines_shuffled(solution, seed):
    lines = EXAMPLE.splitlines()
    random.Random(seed).shuffle(lines)
    assert solution.part1(solution.parse_input("\n".join(lines) + "\n")) == "10185,13797"


def test_part1_shovel_given_directly(solution):
    raw = "A is at 1,2\nSHOVEL is at 345,6789\nB is +1,+1 from A\n"
    assert solution.part1(solution.parse_input(raw)) == "345,6789"


def test_part1_offset_signs(solution):
    """Each axis's sign is its own: +x,-y and -x,+y both appear in the statement."""
    raw = "A is at 1000,1000\nB is -250,+75 from A\nSHOVEL is +3,-1075 from B\n"
    assert solution.part1(solution.parse_input(raw)) == "753,0"


def test_part1_statement_between_example(solution):
    """The statement's own numbers: X at 123,456, Y = X + (-2,+8), Z between them."""
    raw = "SHOVEL is between X and Y\nY is -2,+8 from X\nX is at 123,456\n"
    assert solution.part1(solution.parse_input(raw)) == "122,460"


def test_part1_between_order_does_not_matter(solution):
    a = "A is at 100,200\nB is at 300,600\n"
    assert solution.part1(solution.parse_input(a + "SHOVEL is between A and B\n")) == "200,400"
    assert solution.part1(solution.parse_input(a + "SHOVEL is between B and A\n")) == "200,400"


def test_part1_names_that_are_prefixes_of_each_other(solution):
    """A, AB and ABC are three different locations."""
    raw = "A is at 11,9\nAB is at 20,40\nABC is +5,+5 from AB\nSHOVEL is between ABC and A\n"
    assert solution.part1(solution.parse_input(raw)) == "18,27"


def test_part1_a_name_containing_shovel_is_not_the_shovel(solution):
    raw = "SHOVELS is at 1,1\nXSHOVEL is at 2,2\nSHOVEL is at 3,3\n"
    assert solution.part1(solution.parse_input(raw)) == "3,3"


@pytest.mark.parametrize(("count", "seed"), [(3, 1), (5, 2), (10, 3), (50, 4), (200, 5), (800, 6)])
def test_part1_random_instructions(solution, count, seed):
    raw, expected = make_instructions(random.Random(seed), count)
    assert solution.part1(solution.parse_input(raw)) == expected


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(EXAMPLE.rstrip("\n"))) == "10185,13797"


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up in a name or a number."""
    assert solution.part1(solution.parse_input(EXAMPLE.replace("\n", "\r\n"))) == "10185,13797"


# ---- Part 2: find X ---------------------------------------------------------
#
# The statement gives no part 2 example, so these are built by hand and by
# `make_hidden_x`.  What the real input showed (checked 2026-12-08): X depends
# on locations no line defines, 174 names are defined on more than one line,
# and solving one line at a time for its one unknown stalls before reaching X.
# Every case below has exactly one possible position for X.


def make_hidden_x(rng: random.Random, count: int) -> tuple[str, str]:
    """Random instructions in which X is pinned down, but not always defined forwards.

    Built like `make_instructions` (each location defined from earlier ones,
    so every position is fixed), with X as the last location.  Then about half
    the "from" lines are written the other way round ("A is -dx,-dy from B"
    instead of "B is +dx,+dy from A"), which says the same thing but leaves the
    named location undefined by any line of its own.  A few extra true "from"
    lines and some lines about undefined locations are added, and the lines
    are shuffled.  Returns (manual, expected "x,y").
    """
    names: list[str] = []
    while len(names) < count - 1:
        name = "".join(rng.choice(string.ascii_uppercase) for _ in range(rng.randint(1, 6)))
        if name not in names and name != "X":
            names.append(name)
    names.append("X")

    def pick(known: list[str]) -> str:
        return rng.choice(known[-3:]) if rng.random() < 0.8 else rng.choice(known)

    def from_line(name: str, base: str) -> str:
        """`name` relative to `base`, written in either direction."""
        dx, dy = pos[name][0] - pos[base][0], pos[name][1] - pos[base][1]
        if rng.random() < 0.5:
            name, base, dx, dy = base, name, -dx, -dy
        return f"{name} is {signed(dx, rng)},{signed(dy, rng)} from {base}"

    pos: dict[str, tuple[int, int]] = {}
    lines = []
    for name in names:
        known = list(pos)
        kind = rng.choices(["at", "from", "between"], weights=[1, 10, 10])[0] if len(known) >= 2 else "at"
        if kind == "between":
            a = pick(known)
            pairs = [
                (a, b)
                for b in known
                if b != a and (pos[a][0] + pos[b][0]) % 2 == 0 and (pos[a][1] + pos[b][1]) % 2 == 0
            ]
            if pairs:
                a, b = rng.choice(pairs)
                pos[name] = ((pos[a][0] + pos[b][0]) // 2, (pos[a][1] + pos[b][1]) // 2)
                lines.append(f"{name} is between {a} and {b}")
                continue
            kind = "from"
        if kind == "from":
            base = pick(known)
            pos[name] = (pos[base][0] + rng.randint(-400, 400), pos[base][1] + rng.randint(-400, 400))
            lines.append(from_line(name, base))
            continue
        pos[name] = (rng.randint(5000, 20000), rng.randint(5000, 20000))
        lines.append(f"{name} is at {pos[name][0]},{pos[name][1]}")

    for _ in range(count // 10):
        a, b = rng.sample(names, 2)
        lines.append(from_line(a, b))
    for i in range(3):
        lines.append(f"ZZQ{'Q' * i} is +{i},-{i} from ZZX{'X' * i}")

    rng.shuffle(lines)
    x, y = pos["X"]
    return "\n".join(lines) + "\n", f"{x},{y}"


def test_part2_x_defined_forwards(solution):
    raw = "A is at 100,200\nX is +5,-7 from A\n"
    assert solution.part2(solution.parse_input(raw)) == "105,193"


def test_part2_x_only_on_the_right_of_a_from(solution):
    """M is +3,-2 from X, and M is known, so X = M - (3, -2)."""
    raw = "M is +3,-2 from X\nM is at 10,10\n"
    assert solution.part2(solution.parse_input(raw)) == "7,12"


@pytest.mark.parametrize("line", ["M is between X and N", "M is between N and X"])
def test_part2_x_is_one_end_of_a_between(solution, line):
    """M is halfway between X and N, so X = 2M - N."""
    raw = f"{line}\nM is at 10,10\nN is at 4,6\n"
    assert solution.part2(solution.parse_input(raw)) == "16,14"


def test_part2_two_lines_needed_together(solution):
    """Neither of the middle two lines can be solved alone: each has two unknowns.

    P = U + (4, 2) and 2K = P + U give 2U = 2K - (4, 2), so U = (8, 9).
    """
    raw = "K is at 10,10\nP is +4,+2 from U\nK is between P and U\nX is +1,+1 from U\n"
    assert solution.part2(solution.parse_input(raw)) == "9,10"


def test_part2_two_betweens_of_the_same_pair(solution):
    """S and T are both halfway between Q and R, so S = T, though Q and R stay unknown."""
    raw = "S is between Q and R\nT is between Q and R\nT is at 50,60\nX is -5,+5 from S\n"
    assert solution.part2(solution.parse_input(raw)) == "45,65"


def test_part2_same_offset_from_two_bases(solution):
    """N is the same offset from T and from F, so T = F."""
    raw = "N is +60,-323 from T\nN is +60,-323 from F\nF is at 100,400\nX is +0,+1 from T\n"
    assert solution.part2(solution.parse_input(raw)) == "100,401"


@pytest.mark.parametrize("order", [0, 1])
def test_part2_name_defined_on_two_lines(solution, order):
    """X has two lines; only one of them can be used.  Neither may be dropped."""
    lines = ["X is at 5,7", "X is +1,+1 from M"]
    if order:
        lines.reverse()
    assert solution.part2(solution.parse_input("\n".join(lines) + "\n")) == "5,7"


def test_part2_half_coordinate_elsewhere(solution):
    """H is halfway between 0,0 and 1,1, at 0.5,0.5.  X doesn't depend on it."""
    raw = "A is at 0,0\nB is at 1,1\nH is between A and B\nX is +2,+3 from A\n"
    assert solution.part2(solution.parse_input(raw)) == "2,3"


def test_part2_statement_example_plus_x(solution):
    """The part 1 example (with its undefined H) plus one line for X: D is at 10501,13717."""
    raw = EXAMPLE + "X is +1,+1 from D\n"
    assert solution.part2(solution.parse_input(raw)) == "10502,13718"


@pytest.mark.parametrize(("count", "seed"), [(3, 1), (5, 2), (10, 3), (50, 4), (200, 5), (800, 6)])
def test_part2_random_hidden_x(solution, count, seed):
    raw, expected = make_hidden_x(random.Random(seed), count)
    assert solution.part2(solution.parse_input(raw)) == expected


def test_part2_no_trailing_newline(solution):
    raw = "K is at 10,10\nP is +4,+2 from U\nK is between P and U\nX is +1,+1 from U"
    assert solution.part2(solution.parse_input(raw)) == "9,10"


def test_part2_crlf_input(solution):
    raw = "K is at 10,10\r\nP is +4,+2 from U\r\nK is between P and U\r\nX is +1,+1 from U\r\n"
    assert solution.part2(solution.parse_input(raw)) == "9,10"


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
