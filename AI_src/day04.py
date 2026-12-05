"""Day 4: Perilous Pier -- Claude's version.

Comparison solution for src/day04.py.  Same five names, same answers.

A printer given k instructions prints position i with instruction i % k, so
the barcode splits into k groups, line[g::k] for g in 0..k-1.  k works when no
group holds two different known colours: with the '?'s removed, each group's
set of colours has at most one member.  The answer is the smallest k that
works; k == len(line) always does, since every group is then one position.

Part 2 is the same search on the whole document joined into one barcode.
"""

from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day04.txt"

WILDCARD = frozenset("?")


def parse_input(raw: str) -> list[str]:
    """One barcode per line.  splitlines() drops any \\r."""
    return [line for line in raw.splitlines() if line]


def fits(barcode: str, k: int) -> bool:
    """True if k instructions, repeated, can print `barcode`."""
    return all(len(set(barcode[g::k]) - WILDCARD) <= 1 for g in range(k))


def min_instructions(barcode: str) -> int:
    return next(k for k in range(1, len(barcode) + 1) if fits(barcode, k))


def part1(barcodes: list[str]) -> int:
    return sum(map(min_instructions, barcodes))


def part2(barcodes: list[str]) -> int:
    return min_instructions("".join(barcodes))


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
