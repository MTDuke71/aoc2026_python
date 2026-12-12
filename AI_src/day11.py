"""Day 11: Sprawling Warehouse -- Claude's version.

Comparison solution for src/day11.py.  Same five names, same answers.

Part 1 runs the program.  Part 2, like src, runs it backwards from 2026 with
whole ranges of values instead of single ones.  The difference is the
representation: a set of integers is one flat sorted list of the points where
membership switches on or off, so [3, 6, 9, 10] means 3, 4, 5 and 9.  Then

- undoing an instruction moves every point (subtracting also reverses the list),
- a condition is a cut at one point, found by bisect, and
- the two sides of the cut are already in order, so they are joined, not sorted.
"""

import re
from bisect import bisect_left, bisect_right
from pathlib import Path
from typing import NamedTuple

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day11.txt"

ITEM = 2026
LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)(?: if acc (?P<op>[<>]) (?P<y>-?\d+))?"
)


class Step(NamedTuple):
    sign: int  # the instruction is acc = x + sign * acc
    x: int
    op: str | None  # "<", ">" or None for an unconditional step
    y: int


def parse_step(line: str) -> Step:
    m = LINE.fullmatch(line)
    if m is None:
        raise ValueError(f"not an instruction: {line!r}")
    sign = 1 if m["add"] is not None else -1
    return Step(sign, int(m["add"] or m["sub"]), m["op"], int(m["y"] or 0))


def parse_input(raw: str) -> list[Step]:
    return [parse_step(line.strip()) for line in raw.splitlines() if line.strip()]


def run(program: list[Step], acc: int) -> int:
    for sign, x, op, y in program:
        if op is None or (acc < y if op == "<" else acc > y):
            acc = x + sign * acc
    return acc


def below(points: list[int], cut: int) -> list[int]:
    """The members less than cut."""
    i = bisect_left(points, cut)
    return points[:i] + [cut] * (i % 2)  # odd: the cut falls inside a range, so close it


def from_(points: list[int], cut: int) -> list[int]:
    """The members greater than or equal to cut."""
    i = bisect_right(points, cut)
    return [cut] * (i % 2) + points[i:]


def undo(points: list[int], step: Step) -> list[int]:
    """Every value that this step turns into a member of points."""
    sign, x, op, y = step
    if sign == 1:
        ran = [p - x for p in points]
    else:
        ran = [x + 1 - p for p in reversed(points)]  # +1: ranges exclude their end point
    if op is None:
        return ran
    if op == "<":
        left, right = below(ran, y), from_(points, y)
    else:
        left, right = below(points, y + 1), from_(ran, y + 1)
    if left and right and left[-1] == right[0]:  # off and on again at the cut: one range
        return left[:-1] + right[1:]
    return left + right


def part1(parsed: list[Step]) -> int:
    return run(parsed, ITEM)


def part2(parsed: list[Step]) -> int:
    points = [ITEM, ITEM + 1]
    for step in reversed(parsed):
        points = undo(points, step)
    return sum(points[1::2]) - sum(points[::2])


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    main()
