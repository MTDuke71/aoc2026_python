"""Day 10: Icy Expanse.

Every test takes the `solution` fixture, so it runs against src/day10.py and,
once it exists, AI_src/day10.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1 the right answers.

Every region here follows the layout of the real input and the statement's
examples: a solid outer wall, and inside it each robot walled off in its own
area with exactly one shelter.  The statement does not promise that, so it is
pinned twice: on every board used in these tests, and on the real input.  If
a future input broke it, `test_real_input_has_the_walled_layout` fails and
says so.

Part 1 checks, all from the statement:

- The worked example: each of the three regions on its own (28, 36, 48), and
  all three together (their product, 48384).
- The answer is a product over regions, so the order of the regions does not
  matter, and a region whose minimum is 1 leaves the product unchanged.
- Small hand-made regions.  Each expected value was checked outside the repo
  by a brute-force search over every position of every robot, one
  instruction at a time.  (That search also gives 28 for the statement's
  first region.)
- Mirroring or transposing a region moves every path but not its length, so
  the answer must not change.  These catch rows and columns swapped, or a
  move in one direction handled differently from another.
- CRLF input and a missing trailing newline.

Part 2 checks (broadcast mode: every robot gets the same instruction, and a
robot that can't move stays put), all from the statement:

- The worked example: 21, 16 and 34 per region, 11424 for all three.
- Small hand-made regions.  Each expected value was checked outside the
  repo by a brute-force search over every combination of robot positions,
  which also gives 21, 16 and 34 for the statement's regions.  Because the
  robots are walled apart, no two can ever meet: the statement does not say
  what happens when they would.
- With a single robot, broadcasting is the same as instructing it alone, so
  part 2 equals part 1.
- The same mirror and transpose checks as part 1.
- solve() returns both parts from one parse.
"""

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (35693199360, 881654400)

REGION_1 = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################
"""

REGION_2 = """\
#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################
"""

REGION_3 = """\
#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

EXAMPLE = REGION_1 + "\n" + REGION_2 + "\n" + REGION_3

# Hand-made regions: name -> (region, part 1, part 2).  Expected values checked
# by brute force (see module docstring).
HANDMADE = {
    "adjacent": ("####\n#@S#\n####\n", 1, 1),
    "two-steps": ("#####\n#@.S#\n#####\n", 2, 2),
    "single-corner": ("#####\n#@..#\n###.#\n###S#\n#####\n", 4, 4),
    "cross-axes": ("#####\n#@.S#\n#####\n#@###\n#.###\n#S###\n#####\n", 4, 4),
    "wall-stop": ("######\n#@.S##\n######\n#@..S#\n######\n", 5, 3),
    "loop-and-corridor": ("#######\n#@...S#\n#.###.#\n#.....#\n#######\n#S.@..#\n#######\n", 6, 10),
}
SMALL = {name: (region, p1) for name, (region, p1, _) in HANDMADE.items()}
BROADCAST = {name: (region, p2) for name, (region, _, p2) in HANDMADE.items()}
SINGLE_ROBOT = ["adjacent", "two-steps", "single-corner"]


# ---- The layout every board here shares ---------------------------------------------


def areas(region: str) -> list[tuple[int, int]]:
    """(robots, shelters) in each walled-off area of open tiles."""
    rows = rows_of(region)
    seen, found = set(), []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "#" or (r, c) in seen:
                continue
            seen.add((r, c))
            stack, tiles = [(r, c)], []
            while stack:
                y, x = stack.pop()
                tiles.append(rows[y][x])
                for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if rows[ny][nx] != "#" and (ny, nx) not in seen:
                        seen.add((ny, nx))
                        stack.append((ny, nx))
            found.append((tiles.count("@"), tiles.count("S")))
    return found


def has_walled_layout(region: str) -> bool:
    rows = rows_of(region)
    border = rows[0] + rows[-1] + "".join(row[0] + row[-1] for row in rows)
    return set(border) == {"#"} and all(area == (1, 1) for area in areas(region))


def test_every_test_board_has_the_walled_layout():
    """Guards the test data: every region used below follows the input's layout."""
    for region in (REGION_1, REGION_2, REGION_3, *(r for r, _, _ in HANDMADE.values())):
        for f in (lambda g: g, transpose, mirror_lr, mirror_ud):
            assert has_walled_layout(f(region))


def test_real_input_has_the_walled_layout(real_input):
    """The assumption the solutions may rely on: one robot and one shelter per walled-off area."""
    raw = real_input(10).replace("\r", "")
    regions = [r for r in raw.split("\n\n") if r.strip()]
    assert regions
    for i, region in enumerate(regions, 1):
        assert has_walled_layout(region), f"region {i} breaks the walled layout"


def part1_of(solution, raw: str) -> int:
    return solution.part1(solution.parse_input(raw))


def part2_of(solution, raw: str) -> int:
    return solution.part2(solution.parse_input(raw))


def join(*regions: str) -> str:
    return "\n".join(regions)


# ---- Region transforms --------------------------------------------------------------


def rows_of(region: str) -> list[str]:
    return region.strip("\n").splitlines()


def transpose(region: str) -> str:
    rows = rows_of(region)
    return "".join("".join(row[c] for row in rows) + "\n" for c in range(len(rows[0])))


def mirror_lr(region: str) -> str:
    return "".join(row[::-1] + "\n" for row in rows_of(region))


def mirror_ud(region: str) -> str:
    return "".join(row + "\n" for row in rows_of(region)[::-1])


def test_transforms_are_their_own_inverse():
    """Guards the helpers: applying each twice gives the region back."""
    regions = (
        REGION_1,
        REGION_2,
        REGION_3,
        *(r for r, _ in SMALL.values()),
        *(r for r, _ in BROADCAST.values()),
    )
    for region in regions:
        for f in (transpose, mirror_lr, mirror_ud):
            assert f(f(region)) == region


# ---- Part 1: the statement's example ------------------------------------------------


@pytest.mark.parametrize(
    ("region", "expected"),
    [(REGION_1, 28), (REGION_2, 36), (REGION_3, 48)],
    ids=["region1", "region2", "region3"],
)
def test_part1_each_example_region(solution, region, expected):
    assert part1_of(solution, region) == expected


def test_part1_statement_example(solution):
    assert part1_of(solution, EXAMPLE) == 48384 == 28 * 36 * 48


def test_part1_region_order_does_not_matter(solution):
    assert part1_of(solution, join(REGION_3, REGION_1, REGION_2)) == 48384
    assert part1_of(solution, join(REGION_2, REGION_3, REGION_1)) == 48384


def test_part1_two_regions(solution):
    assert part1_of(solution, join(REGION_1, REGION_3)) == 28 * 48


def test_part1_a_region_needing_one_instruction_changes_nothing(solution):
    adjacent = SMALL["adjacent"][0]
    assert part1_of(solution, join(REGION_2, adjacent)) == 36
    assert part1_of(solution, join(adjacent, EXAMPLE)) == 48384


# ---- Part 1: small regions ------------------------------------------------------------


@pytest.mark.parametrize(("region", "expected"), list(SMALL.values()), ids=list(SMALL))
def test_part1_small_region(solution, region, expected):
    assert part1_of(solution, region) == expected


def test_part1_small_regions_multiply(solution):
    regions = [r for r, _ in SMALL.values()]
    product = 1
    for _, expected in SMALL.values():
        product *= expected
    assert part1_of(solution, join(*regions)) == product


# ---- Part 1: mirrored and transposed regions -----------------------------------------


@pytest.mark.parametrize("transform", [transpose, mirror_lr, mirror_ud])
@pytest.mark.parametrize(
    ("region", "expected"),
    [(REGION_1, 28), (REGION_2, 36), (REGION_3, 48), *SMALL.values()],
    ids=["region1", "region2", "region3", *SMALL],
)
def test_part1_transformed_region(solution, transform, region, expected):
    assert part1_of(solution, transform(region)) == expected


# ---- Part 2: the statement's example ------------------------------------------------


@pytest.mark.parametrize(
    ("region", "expected"),
    [(REGION_1, 21), (REGION_2, 16), (REGION_3, 34)],
    ids=["region1", "region2", "region3"],
)
def test_part2_each_example_region(solution, region, expected):
    assert part2_of(solution, region) == expected


def test_part2_statement_example(solution):
    assert part2_of(solution, EXAMPLE) == 11424 == 21 * 16 * 34


def test_part2_region_order_does_not_matter(solution):
    assert part2_of(solution, join(REGION_3, REGION_1, REGION_2)) == 11424


# ---- Part 2: small regions ------------------------------------------------------------


@pytest.mark.parametrize(("region", "expected"), list(BROADCAST.values()), ids=list(BROADCAST))
def test_part2_small_region(solution, region, expected):
    assert part2_of(solution, region) == expected


def test_part2_small_regions_multiply(solution):
    product = 1
    for _, expected in BROADCAST.values():
        product *= expected
    assert part2_of(solution, join(*(r for r, _ in BROADCAST.values()))) == product


@pytest.mark.parametrize("name", SINGLE_ROBOT)
def test_part2_single_robot_equals_part1(solution, name):
    region, expected = BROADCAST[name]
    assert part1_of(solution, region) == part2_of(solution, region) == expected


# ---- Part 2: mirrored and transposed regions -----------------------------------------


@pytest.mark.parametrize("transform", [transpose, mirror_lr, mirror_ud])
@pytest.mark.parametrize(
    ("region", "expected"),
    [(REGION_1, 21), (REGION_2, 16), (REGION_3, 34), *BROADCAST.values()],
    ids=["region1", "region2", "region3", *BROADCAST],
)
def test_part2_transformed_region(solution, transform, region, expected):
    assert part2_of(solution, transform(region)) == expected


# ---- Both parts -------------------------------------------------------------------------


def test_solve_returns_both_parts(solution):
    assert solution.solve(EXAMPLE) == (48384, 11424)


# ---- Input format -----------------------------------------------------------------------


def test_no_trailing_newline(solution):
    parsed = solution.parse_input(EXAMPLE.rstrip("\n"))
    assert solution.part1(parsed) == 48384
    assert solution.part2(parsed) == 11424


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not end up as a tile or hide a blank line."""
    parsed = solution.parse_input(EXAMPLE.replace("\n", "\r\n"))
    assert solution.part1(parsed) == 48384
    assert solution.part2(parsed) == 11424


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
