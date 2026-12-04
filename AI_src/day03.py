"""Day 3: Foggy Forest -- Claude's version.

Comparison solution for src/day03.py.  Same five names, same answers.

Trees are a frozenset of (x, y) tuples, so "is there a tree here?" is a hash
lookup.  Both parts treat a pair of trees as one side of a square and look for
the other two corners.  Part 1 only tries horizontal sides, row by row.  Part 2
tries every pair, but keeps only sides pointing right (dx > 0), which finds
each square exactly once, so nothing needs halving afterwards.

Coordinates here are 0-based.  src/day03.py uses 1-based; the answers don't
depend on it.
"""

from collections import defaultdict
from itertools import combinations
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day03.txt"

Point = tuple[int, int]


def parse_input(raw: str) -> frozenset[Point]:
    """Every '#' as (x, y), y growing downward.  splitlines() drops any \\r."""
    return frozenset(
        (x, y) for y, line in enumerate(raw.splitlines()) for x, cell in enumerate(line) if cell == "#"
    )


def closes_square(trees: frozenset[Point], a: Point, b: Point) -> bool:
    """True if a -> b is one side of a square whose other corners are trees.

    The next side is a -> b turned 90 degrees: (dx, dy) becomes (-dy, dx).
    With y growing downward, a side pointing right turns to point down.
    """
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    return (bx - dy, by + dx) in trees and (ax - dy, ay + dx) in trees


def part1(trees: frozenset[Point]) -> int:
    rows: defaultdict[int, list[int]] = defaultdict(list)
    for x, y in trees:
        rows[y].append(x)
    return sum(
        closes_square(trees, (x1, y), (x2, y))
        for y, xs in rows.items()
        for x1, x2 in combinations(sorted(xs), 2)
    )


def part2(trees: frozenset[Point]) -> int:
    # Reading order (row, then column) makes every pair (a, b) point down or
    # right along the row: dy > 0, or dy == 0 and dx > 0.  Keeping only dx > 0
    # leaves exactly one of each square's four sides (see the guide).
    ordered = sorted(trees, key=lambda p: (p[1], p[0]))
    return sum(closes_square(trees, a, b) for a, b in combinations(ordered, 2) if b[0] > a[0])


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
