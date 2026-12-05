"""Day 4: Perilous Pier.

Every test takes the `solution` fixture, so it runs against src/day04.py and,
once it exists, AI_src/day04.py.  Nothing asserts the shape of parse_input's
result -- only that it feeds part1/part2 the right answers.

Part 1 answers are the fewest printer instructions per barcode, summed over
the list.  Single-line inputs below therefore check one barcode's count.
"""

import pytest

# (part1, part2) once adventofcode.com has accepted both; None until then.
LOCKED = (7893, 1995)


EXAMPLE = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???\n"

# Each barcode from the statement, with the count the statement gives for it.
STATEMENT_BARCODES = [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
]

# Not in the statement; worked out by hand from its rules.
MORE_BARCODES = [
    ("r", 1),
    ("rgbo", 4),
    ("rgr", 2),
    ("rr?r", 1),
    ("r?g", 3),
    ("?r?g", 3),
    ("r???g???r", 3),
    ("vvvvvvvb", 8),
    ("????????", 1),
    ("r?rg", 2),
    ("vyv??yvv", 4),
]


def test_part1_statement_example(solution):
    assert solution.part1(solution.parse_input(EXAMPLE)) == 16


@pytest.mark.parametrize(("barcode", "expected"), STATEMENT_BARCODES, ids=[b for b, _ in STATEMENT_BARCODES])
def test_part1_statement_barcode(solution, barcode, expected):
    assert solution.part1(solution.parse_input(barcode + "\n")) == expected


@pytest.mark.parametrize(("barcode", "expected"), MORE_BARCODES, ids=[b for b, _ in MORE_BARCODES])
def test_part1_more_barcodes(solution, barcode, expected):
    assert solution.part1(solution.parse_input(barcode + "\n")) == expected


def test_part1_sum_of_more_barcodes(solution):
    raw = "".join(barcode + "\n" for barcode, _ in MORE_BARCODES)
    assert solution.part1(solution.parse_input(raw)) == sum(n for _, n in MORE_BARCODES)


def test_part1_no_trailing_newline(solution):
    assert solution.part1(solution.parse_input(EXAMPLE.rstrip("\n"))) == 16


def test_crlf_input(solution):
    """Windows-downloaded inputs carry \\r; it must not be read as a colour."""
    assert solution.part1(solution.parse_input(EXAMPLE.replace("\n", "\r\n"))) == 16


# ---- Part 2: the whole document is one barcode ---------------------------

P2_EXAMPLE = (
    "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r\n"
)

P2_JOINED = "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"


def test_part2_statement_example(solution):
    assert solution.part2(solution.parse_input(P2_EXAMPLE)) == 16


def test_part2_statement_joined_barcode(solution):
    """The statement's joined form, given as a single line, gives the same count."""
    assert solution.part2(solution.parse_input(P2_JOINED + "\n")) == 16


def test_part2_single_line_matches_part1(solution):
    """With only one line in the document, part 2 and part 1 agree."""
    for barcode, expected in STATEMENT_BARCODES + MORE_BARCODES:
        assert solution.part2(solution.parse_input(barcode + "\n")) == expected, barcode


def test_part2_lines_are_joined_not_counted_separately(solution):
    """rg + rg reads as rgrg, which needs 2 instructions, not 2 + 2."""
    assert solution.part2(solution.parse_input("rg\nrg\n")) == 2


def test_part2_no_trailing_newline(solution):
    assert solution.part2(solution.parse_input(P2_EXAMPLE.rstrip("\n"))) == 16


def test_part2_crlf_input(solution):
    """A stray \\r left in the joined barcode would be read as a colour."""
    assert solution.part2(solution.parse_input(P2_EXAMPLE.replace("\n", "\r\n"))) == 16


def test_real_input_locked(solution, check_locked):
    check_locked(solution, LOCKED)
