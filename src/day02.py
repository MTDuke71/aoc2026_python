"""Day 2.

Not solved yet.  part1 and part2 raise NotImplementedError; that is what
tests/conftest.py and bench.py key on to skip the day, so an unsolved day
can never show up as an answer or a timing.
"""

from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day02.txt"


def parse_input(raw: str) -> list[str]:
    return [line for line in raw.splitlines() if line.strip()]

color = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}

distance = [[6,1,2,3,4,5],
            [5,6,1,2,3,4],
            [4,5,6,1,2,3],
            [3,4,5,6,1,2],
            [2,3,4,5,6,1],
            [1,2,3,4,5,6]]

def part1(parsed: list[str]) -> int:
    #print(parsed)
    total = 0
    start = color['r']
    for char in parsed[0]:
        total += distance[start][color[char]]
        start = color[char]
    return total


def part2(parsed: list[str]) -> int:
    id_dict = {}
    for line in parsed:
        for char in line:
            if char not in id_dict:
                id_dict[char] = 0
            id_dict[char] += 1
    #print(id_dict)
    ans = 0
    # skip = how many colors back the next present color is from where the
    # robot stands.  It starts at 0 because the robot starts on red, so the
    # first r is a full 6.  Each missing color pushes the next jump one shorter;
    # missing colors after the last present one cost nothing.
    skip = 0
    if 'r' in id_dict:
        ans += id_dict['r'] * 6 - skip
        skip = 1
    else:
        skip += 1
    if 'v' in id_dict:
        ans += id_dict['v'] * 6 - skip
        skip = 1
    else:
        skip += 1
    if 'b' in id_dict:
        ans += id_dict['b'] * 6 - skip
        skip = 1
    else:
        skip += 1
    if 'g' in id_dict:
        ans += id_dict['g'] * 6 - skip
        skip = 1
    else:
        skip += 1
    if 'y' in id_dict:
        ans += id_dict['y'] * 6 - skip
        skip = 1
    else:
        skip += 1
    if 'o' in id_dict:
        ans += id_dict['o'] * 6 - skip
        skip = 1
    else:
        skip += 1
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
