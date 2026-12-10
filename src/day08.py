"""Day 8.

Word Pass find the password given a Seed, a starting position, and a length.
Password is constructed by repeatedly expanding the seed until it reaches the desired length.
Part 1 finds the password for the given starting position and length.
Part 2 finds the password for the starting position offset by a large constant.
This solution was found on Reddit and adapted for my use.
"""
from math import ceil
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day08.txt"
OFFSET = 100000000000000

def parse_input(raw: str) -> list[str]:
    return [row.split() for row in raw.splitlines()]

def calculate_steps(length, l):
    '''This function calculates the number of steps needed to reach a given length from the initial length.
    It uses the formula for the sum of the first n natural numbers to determine the number of steps.
    Parameters:
        length (int): The target length to reach.
        l (int): The initial length.
    Returns:
        float: The number of steps required to reach the target length.
    '''
    return (1 + (1 + 8 * (length - l)) ** 0.5) / 2 - 1

def calculate_length(steps, l):
    return l + steps * (steps + 1) / 2

def find_prev(position, seed_length):
    steps = ceil(calculate_steps(position, seed_length))
    return int(calculate_length(steps, seed_length)) - position + steps

def find_letter(params, position):
    while position > len(params["seed"]):
        position = find_prev(position, len(params["seed"]))
    return params["seed"][position - 1]

def password(params):
    return "".join(
        find_letter(params, position)
        for position in range(params["start"], params["start"] + params["length"])
    )

def part1(parsed: list[str]) -> str:
    seed = parsed[0][1]
    start = int(parsed[1][2])
    length = int(parsed[2][2])
    params = {"seed": seed, "start": start, "length": length}
    return password(params)

def part2(parsed: list[str]) -> str:
    seed = parsed[0][1]
    start = int(parsed[1][2])
    length = int(parsed[2][2])
    params = {"seed": seed, "start": start, "length": length}
    params["start"] += OFFSET
    return password(params)

def solve(raw: str) -> tuple[str, str]:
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
