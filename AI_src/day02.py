"""Day 2: Fulminating Farmland -- Claude's version.

Comparison solution for src/day02.py.  Same five names, same answers.  The
step distance is computed from each color's position on the strip, not looked
up in a table, and part 2 builds the rearranged program and walks it with
part 1, instead of adding up the distances directly.
"""

from collections import Counter
from itertools import pairwise
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day02.txt"

STRIP = "roygbv"
POS = {c: i for i, c in enumerate(STRIP)}

# Part 2's order: start on red, then each color's predecessor on the strip.
BACKWARD = "rvbgyo"


def step(here: str, to: str) -> int:
    """Distance from a `here` waypoint to the next `to` waypoint: 1..6, never 0."""
    return (POS[to] - POS[here] - 1) % 6 + 1


def parse_input(raw: str) -> str:
    """The program as one string.  split() drops newlines, any \r, and blank lines."""
    return "".join(raw.split())


def part1(program: str) -> int:
    return sum(step(a, b) for a, b in pairwise("r" + program))


def part2(program: str) -> int:
    counts = Counter(program)
    return part1("".join(c * counts[c] for c in BACKWARD))


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
