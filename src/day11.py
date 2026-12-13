"""Day 11: Sprawling Warehouse.

Run a one-register program of `acc = acc + X` and `acc = X - acc` lines,
each optionally guarded by `if acc < Y` or `if acc > Y`.

Part 1 runs it from 2026.  Part 2 counts every integer start that ends at
2026: walk the program backwards from 2026, holding the possible values as
ranges.  Each line keeps the piece where it ran (undone) and the piece where
its condition skipped it; merge_ranges joins ranges that touch, which keeps
the count from doubling on every conditional line.
"""

from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day11.txt"
ITEM = 2026

def parse_input(raw: str) -> list[str]:
    return [line for line in raw.splitlines() if line.strip()]

def part1(parsed: list[str]) -> int:
    acc = ITEM
    for line in parsed:
        parts = line.split()
        if len(parts) == 9:
            treshold = int(parts[8])
            if parts[7] == '<':
                if acc >= treshold:
                    continue
            elif acc <= treshold:
                continue
        if parts[2] == 'acc':
            acc += int(parts[4])
        else:
            acc = int(parts[2]) - acc
    return acc
  
def merge_ranges(ranges: list) -> list:
    merged = []
    for a, b in sorted(ranges):
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged

def part2(parsed: list[str]) -> int:
    program = []
    for line in parsed:
        parts = line.split()
        add = parts[2] == "acc"
        x = int(parts[4] if add else parts[2])
        cond, y = (parts[7], int(parts[8])) if len(parts) > 5 else (None, 0)
        program.append((add, x, cond, y))
    possible: list[tuple[int, int]] = [(2026, 2026)]
    for add, x, cond, y in reversed(program):
        lo_c, hi_c = -10**20, 10**20
        if cond == "<":
            hi_c = y - 1
        elif cond == ">":
            lo_c = y + 1
        found = []
        for a, b in possible:
            pa, pb = (a - x, b - x) if add else (x - b, x - a)
            if max(pa, lo_c) <= min(pb, hi_c):
                found.append((max(pa, lo_c), min(pb, hi_c)))
            if cond == "<" and max(a, y) <= b:
                found.append((max(a, y), b))
            if cond == ">" and a <= min(b, y):
                found.append((a, min(b, y)))
        possible = merge_ranges(found)
    return sum(hi - lo + 1 for lo, hi in possible)

def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)

def main() -> None:
    # Printed one part at a time so part 1's answer is on screen to submit
    # while part 2 is still raising NotImplementedError.
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")

if __name__ == "__main__":
    raise SystemExit(main())
