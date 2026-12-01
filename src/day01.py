"""Day 1: Dusty Shed Find the product of the three most and least common IDs."""

from heapq import nlargest, nsmallest
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day01.txt"


def parse_input(raw: str) -> list[str]:
    return [line for line in raw.splitlines() if line.strip()]


def part1(parsed: list[str]) -> int:
    id_dict = {}
    for line in parsed:
        if line not in id_dict:
            id_dict[line] = 0
        id_dict[line] += 1
    top_keys = nlargest(3, id_dict, key=id_dict.get)
    first, second, third = top_keys
    ans = int(first) * int(second) * int(third)
    return ans


def part2(parsed: list[str]) -> int:
    id_dict = {}
    for line in parsed:
        if line not in id_dict:
            id_dict[line] = 0
        id_dict[line] += 1
    top_keys = nsmallest(3, id_dict, key=id_dict.get)
    first, second, third = top_keys
    ans = int(first) * int(second) * int(third)
    return ans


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
