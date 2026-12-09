"""Day 7: Lava Flows -- Claude's version.

Comparison solution for src/day07.py.  Same five names, same answers, no Z3.

Every line is a linear equation, once for x and once for y:

    A is at 10,20          A = 10
    B is +17,-161 from A   B - A = 17
    Z is between X and Y   2Z - X - Y = 0

Both parts solve that system by Gauss-Jordan elimination over exact
fractions, one axis at a time, and read off the location they want.  Part 1
could follow instructions forwards from SHOVEL, but the same solver answers
both, and a location counts as known only when the equations pin it to one
value.
"""

import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day07.txt"

AT = re.compile(r"(\w+) is at (-?\d+),(-?\d+)")
FROM = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
BETWEEN = re.compile(r"(\w+) is between (\w+) and (\w+)")


@dataclass(frozen=True)
class At:
    name: str
    xy: tuple[int, int]


@dataclass(frozen=True)
class From:
    name: str
    offset: tuple[int, int]
    base: str


@dataclass(frozen=True)
class Between:
    name: str
    a: str
    b: str


Instruction = At | From | Between
Equation = tuple[dict[str, int], int]  # coefficients by name, constant: sum(c * v) == const


def parse_line(line: str) -> Instruction:
    if m := AT.fullmatch(line):
        return At(m[1], (int(m[2]), int(m[3])))
    if m := FROM.fullmatch(line):
        return From(m[1], (int(m[2]), int(m[3])), m[4])
    if m := BETWEEN.fullmatch(line):
        return Between(m[1], m[2], m[3])
    raise ValueError(f"unrecognised line: {line!r}")


def parse_input(raw: str) -> list[Instruction]:
    """One instruction per non-blank line; strip() removes a trailing \\r."""
    return [parse_line(line.strip()) for line in raw.splitlines() if line.strip()]


def equation(ins: Instruction, axis: int) -> Equation:
    match ins:
        case At(name, xy):
            return {name: 1}, xy[axis]
        case From(name, offset, base):
            return {name: 1, base: -1}, offset[axis]
        case Between(name, a, b):
            coeffs = {name: 2}
            for end in (a, b):
                coeffs[end] = coeffs.get(end, 0) - 1
            return coeffs, 0
    raise TypeError(ins)


def solve_axis(equations: list[Equation]) -> dict[str, Fraction]:
    """Every unknown the equations fix to a single value.

    Gauss-Jordan, one equation at a time.  `rows` maps each pivot unknown to
    its row, kept fully reduced: a pivot appears in no other row.  A row whose
    only unknown is its pivot gives that unknown's value.
    """
    rows: dict[str, dict[str, Fraction]] = {}
    consts: dict[str, Fraction] = {}

    for coeffs, const in equations:
        row = {k: Fraction(v) for k, v in coeffs.items() if v}
        c = Fraction(const)
        # Substitute every pivot already found.
        for p in [k for k in row if k in rows]:
            f = row.pop(p)
            for k, v in rows[p].items():
                if k != p:
                    row[k] = row.get(k, 0) - f * v
            c -= f * consts[p]
        row = {k: v for k, v in row.items() if v}
        if not row:
            if c:
                raise ValueError("the instructions contradict each other")
            continue  # this equation added nothing new

        # The new row's first unknown becomes a pivot: scale it to 1 ...
        p = next(iter(row))
        f = row[p]
        row = {k: v / f for k, v in row.items()}
        c /= f
        # ... and remove it from every earlier row.
        for q, other in rows.items():
            if p in other:
                g = other.pop(p)
                for k, v in row.items():
                    if k != p:
                        other[k] = other.get(k, 0) - g * v
                consts[q] -= g * c
                rows[q] = {k: v for k, v in other.items() if v}
        rows[p], consts[p] = row, c

    return {p: consts[p] for p, row in rows.items() if len(row) == 1}


def locate(instructions: list[Instruction], name: str) -> str:
    """`name`'s position as "x,y", if the instructions pin it to whole numbers."""
    xy = []
    for axis in (0, 1):
        known = solve_axis([equation(ins, axis) for ins in instructions])
        if name not in known:
            raise ValueError(f"{name} is not pinned down on axis {axis}")
        if known[name].denominator != 1:
            raise ValueError(f"{name} is at a fraction: {known[name]}")
        xy.append(known[name].numerator)
    return f"{xy[0]},{xy[1]}"


def part1(instructions: list[Instruction]) -> str:
    return locate(instructions, "SHOVEL")


def part2(instructions: list[Instruction]) -> str:
    return locate(instructions, "X")


def solve(raw: str) -> tuple[str, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
