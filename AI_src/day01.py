"""Day 1: Dusty Shed -- Claude's version.

Comparison solution for src/day01.py.  Same five names, same answers; the
difference is where the counting happens.  parse_input returns the tally
itself (a Counter keyed by integer ID), so it is built once and both parts
are a one-line selection over it.
"""

from collections import Counter
from heapq import nsmallest
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day01.txt"


def parse_input(raw: str) -> Counter[int]:
    """Occurrences of each container ID.  split() drops blank lines and any \r."""
    return Counter(map(int, raw.split()))


def part1(counts: Counter[int]) -> int:
    return prod(cid for cid, _ in counts.most_common(3))


def part2(counts: Counter[int]) -> int:
    return prod(nsmallest(3, counts, key=counts.__getitem__))


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
