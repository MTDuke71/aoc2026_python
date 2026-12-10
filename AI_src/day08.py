"""Day 8: Word Pass -- Claude's version.

Comparison solution for src/day08.py.  Same five names, same answers.

Like src, it never builds the string: it works backwards from the positions
it needs to the seed.  The difference is the unit of work.  src resolves one
position at a time, 16 chains of square roots for a 16-letter password.  This
version resolves a whole *range* of positions at once:

    positions lo..hi, all written by step n  ==  source positions
    (top - hi)..(top - lo), read in reverse,  where top = n + L(n)

So a run of letters that one step copied comes back as one reversed slice,
not letter by letter.  A range that crosses a step boundary is cut there
first.  All arithmetic is integer (`isqrt`, `//`), so nothing depends on
floating-point rounding, whatever the position.
"""

from dataclasses import dataclass
from math import isqrt
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day08.txt"
OFFSET = 100_000_000_000_000  # part 2 reads the password this much further along


@dataclass(frozen=True)
class Params:
    seed: str
    start: int  # 1-based, as in the statement
    length: int


def parse_input(raw: str) -> Params:
    fields = dict(line.split(":", 1) for line in raw.splitlines() if line.strip())
    return Params(
        seed=fields["Seed"].strip(),
        start=int(fields["Password start"]),
        length=int(fields["Password length"]),
    )


def length_after(n: int, seed_len: int) -> int:
    """String length after n steps: step k adds k letters, so seed_len + 1 + 2 + ... + n."""
    return seed_len + n * (n + 1) // 2


def step_of(p: int, seed_len: int) -> int:
    """The step that wrote position p (p > seed_len): the smallest n with length_after(n) >= p."""
    n = (isqrt(1 + 8 * (p - seed_len)) - 1) // 2  # largest n with length_after(n) <= p
    return n if length_after(n, seed_len) >= p else n + 1


def read(seed: str, lo: int, hi: int) -> str:
    """Letters at positions lo..hi inclusive (1-based) of the fully extended string."""
    seed_len = len(seed)
    pieces = []
    while lo <= hi:
        if lo <= seed_len:
            end = min(hi, seed_len)
            pieces.append(seed[lo - 1 : end])
        else:
            n = step_of(lo, seed_len)
            block_end = length_after(n, seed_len)
            end = min(hi, block_end)
            top = n + block_end  # position p in this block is a copy of position top - p
            pieces.append(read(seed, top - end, top - lo)[::-1])
        lo = end + 1
    return "".join(pieces)


def password(params: Params, offset: int = 0) -> str:
    start = params.start + offset
    return read(params.seed, start, start + params.length - 1)


def part1(parsed: Params) -> str:
    return password(parsed)


def part2(parsed: Params) -> str:
    return password(parsed, OFFSET)


def solve(raw: str) -> tuple[str, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
