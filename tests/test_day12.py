"""Day 12: Unfathomable Workshop.

Every test takes the `solution` fixture, so it runs against src/day12.py and,
once it exists, AI_src/day12.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1 the right answers.

Part 1 checks, all from the statement:

- The worked example: 19472200 after eight expansions.
- Small hand-made schematics whose answers can be counted by hand: every
  room the same, rooms 3x3 instead of 5x5, room names that differ only in
  case, a mix of room types by position, and a start room whose own layout
  differs from what it expands into.  Expected values were checked outside
  the repo by building the full map at depths 0, 1 and 2 and searching it
  cell by cell, then carried to depth 8.
- Room `T` need not be the first room in the schematic.
- CRLF input and a missing trailing newline (the real input has both).

Day 12 has no part 2 puzzle: the last star is for delivering the supplies.

AI_src helpers pin why the middle-door shortcut both solutions take is safe
on the real input (see that section below).
"""

import pytest
from conftest import implementations

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (934258837295946, None)  # part 2: no puzzle, see test_real_input_locked

EXAMPLE = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

PLUS = "##.##\n##.##\n.....\n##.##\n##.##"
DETOUR = "##.##\n#...#\n..#..\n#...#\n##.##"
PLUS3 = "#.#\n...\n#.#"


def room(name: str, grid: str, mundane: str) -> str:
    return f'Room "{name}":\n\n{grid}\n\n{mundane}\n'


def schematic(*rooms: str) -> str:
    """Rooms separated by two blank lines, as in the statement and the real input."""
    return "\n\n".join(rooms)


def fill(name: str, size: int = 5) -> str:
    return "\n".join([name * size] * size)


COLUMNS = "\n".join(["abbab"] * 5)


def part1_of(solution, raw: str) -> int:
    return solution.part1(solution.parse_input(raw))


# ---- The statement's example ---------------------------------------------------------


def test_part1_statement_example(solution):
    assert part1_of(solution, EXAMPLE) == 19472200


# ---- Hand-made schematics -------------------------------------------------------------
#
# After eight expansions of a 5x5 T, the map is 5**9 rooms wide (5**10 = 9765625
# cells, as the statement says).


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (schematic(room("T", fill("T"), PLUS)), 9765624),
        (schematic(room("T", fill("T"), DETOUR)), 13671874),
        (schematic(room("T", fill("T", 3), PLUS3)), 59048),
        (schematic(room("t", fill("t"), PLUS), room("T", fill("t"), DETOUR)), 9765624),
        (schematic(room("T", COLUMNS, PLUS), room("a", COLUMNS, PLUS), room("b", COLUMNS, DETOUR)), 12109374),
        (
            schematic(room("b", fill("b"), DETOUR), room("a", fill("b"), PLUS), room("T", fill("a"), PLUS)),
            13671874,
        ),
    ],
    ids=["straight", "detour", "3x3-rooms", "case-sensitive", "mixed-columns", "start-room-differs"],
)
def test_part1_hand_made(solution, raw, expected):
    assert part1_of(solution, raw) == expected


def test_room_order_does_not_matter(solution):
    """Moving room T from first to last changes nothing."""
    rooms = ['Room "' + r.strip("\n") + "\n" for r in EXAMPLE.split('Room "')[1:]]
    reordered = schematic(*rooms[1:], rooms[0])
    assert reordered.index('Room "T"') > 0
    assert part1_of(solution, reordered) == 19472200


# ---- Input format ------------------------------------------------------------------


def test_no_trailing_newline(solution):
    assert part1_of(solution, EXAMPLE.rstrip("\n")) == 19472200


@pytest.mark.parametrize("end", ["\r\n", ""], ids=["final-newline", "no-final-newline"])
def test_crlf_input(solution, end):
    """Windows-downloaded inputs carry \\r (the real input does); it must not end up in a room."""
    assert part1_of(solution, "\r\n".join(EXAMPLE.splitlines()) + end) == 19472200


def test_real_input_locked(solution, real_input):
    """Day 12 has no part 2 puzzle (the last star is for finishing), so only part 1 is asserted."""
    assert solution.part1(solution.parse_input(real_input(12))) == LOCKED[0]


# ---- The real input's edges (AI_src helpers) ----------------------------------------
#
# Both solutions let expanded rooms meet only through the middle door of each
# edge.  That is not enough in general: on random schematics it was wrong 73
# times in 188 at depth 1, against a search of the whole map.  The real input
# makes it enough, and these tests pin why.


def test_real_input_edges_are_sealed_at_every_level(real_input):
    """Every room placed off-centre on a grid's edge has an outward door that
    leads nowhere, at every level from mundane to eight expansions."""
    ai = dict(implementations(12))["ai"]  # loaded as ai_day12
    parsed = ai.parse_input(real_input(12))
    assert all(ai.edges_sealed(parsed, tables) for tables in ai.levels(parsed))


def test_unsealed_example_is_detected():
    """The statement's example is not sealed (it gets the right answer anyway)."""
    ai = dict(implementations(12))["ai"]
    parsed = ai.parse_input(EXAMPLE)
    assert not ai.edges_sealed(parsed, ai.levels(parsed)[0])


def test_mundane_door_table():
    """DETOUR: 6 steps left to right and 4 to an adjacent door."""
    ai = dict(implementations(12))["ai"]
    table = ai.mundane_table(DETOUR.splitlines())
    assert table[3][1] == 6
    assert table[0][3] == 4
