"""Day 5: Rhythmic Factory.

The input is one line of microwave buttons; parse_input splits it into
button strings such as "[9]", "[*5]", "[1->9]", "[oct]", "[bksp]".

Part 1: sum every distinct value reachable from 0 in at most three presses.
Every sequence of one, two and three buttons is tried (9 + 81 + 729 for a
9-button input), the results are collected in sets, and the union is summed.

Part 2: any number of presses, but a button that would push the screen past
four digits does nothing.  Starting from the one-press values, every button
is pressed on every value found so far, and the new results are merged in.
That repeats until a round adds nothing, which must happen because the
screen can only show 0-9999.
"""

from collections.abc import Iterator
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day05.txt"


def parse_input(raw: str) -> list[str]:
    return raw.split()


def part1_button_rules(n: str, input: int = 0) -> int:
    if not n:
        return 0
    else:
        match n:
            case "[bksp]":
                return input // 10
            case _ if "*" in n:
                digits = n[2:-1]
                return input * int(digits)
            case _ if "/" in n:
                digits = n[2:-1]
                return input // int(digits)
            case _ if "->" in n:
                A = n[1]
                B = n[4]
                return int(str(input).replace(A, B))
            case _ if n[1:-1].isdigit():
                digits = n[1:-1]
                if input == 0:
                    return int(digits)
                return int(str(input) + digits)
            case "[oct]":
                return int(oct(input)[2:])
            case _:
                return input


def part2_button_rules(n: str, input: int = 0) -> int:
    if not n:
        return 0
    else:
        match n:
            case "[bksp]":
                return input // 10
            case _ if "*" in n:
                digits = n[2:-1]
                return input * int(digits) if input * int(digits) < 10000 else input
            case _ if "/" in n:
                digits = n[2:-1]
                return input // int(digits)
            case _ if "->" in n:
                A = n[1]
                B = n[4]
                return int(str(input).replace(A, B))
            case _ if n[1:-1].isdigit():
                digits = n[1:-1]
                if input == 0:
                    return int(digits)
                return int(str(input) + digits) if int(str(input) + digits) < 10000 else input
            case "[oct]":
                return int(oct(input)[2:]) if int(oct(input)[2:]) < 10000 else input
            case _:
                return input


def one_press(parsed: list[str]) -> set[int]:
    presses = set()
    for button in parsed:
        presses.add(part1_button_rules(button, input=0))
    return presses


def multiple_presses(parsed: list[str], input: set[int]) -> Iterator[int]:
    for result in input:
        for button in parsed:
            yield part2_button_rules(button, input=result)


def two_presses(parsed: list[str]) -> set[int]:
    presses = set()
    for first in parsed:
        for second in parsed:
            press1 = part1_button_rules(first, input=0)
            press2 = part1_button_rules(second, input=press1)
            presses.add(press2)
    return presses


def three_presses(parsed: list[str]) -> set[int]:
    presses = set()
    for first in parsed:
        for second in parsed:
            for third in parsed:
                press1 = part1_button_rules(first, input=0)
                press2 = part1_button_rules(second, input=press1)
                press3 = part1_button_rules(third, input=press2)
                presses.add(press3)
    return presses


def part1(parsed: list[str]) -> int:
    presses1 = one_press(parsed)
    # print(presses)
    presses2 = two_presses(parsed)
    # print(presses)
    presses3 = three_presses(parsed)
    # print(presses)
    return sum(presses1 | presses2 | presses3)


def part2(parsed: list[str]) -> int:
    presses1 = one_press(parsed)
    input = presses1
    while True:
        next_input = set(multiple_presses(parsed, input)) | input
        # print (len(next_input))
        if next_input == input:
            break
        input = next_input
    return sum(input)


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
