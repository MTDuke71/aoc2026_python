"""Day 5: Rhythmic Factory -- Claude's version.

Comparison solution for src/day05.py.  Same five names, same answers.

parse_input turns each button's text into a function int -> int once, so the
search never looks at button strings again.  Both parts are a breadth-first
search over screen values starting from 0:

- part 1 runs exactly three rounds, each one pressing every button on the
  previous round's values;
- part 2 runs until no new value appears, expanding only values that are new
  in the latest round, and a press that would pass four digits leaves the
  screen unchanged.
"""

import re
from collections.abc import Callable, Iterable
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day05.txt"

Button = Callable[[int], int]

MAX_SCREEN = 9999  # part 2: at most four digits
BUTTON_RE = re.compile(r"\[([^\]]+)\]")


def append(digits: str) -> Button:
    return lambda v: int(f"{v}{digits}") if v else int(digits)


def replace(a: str, b: str) -> Button:
    return lambda v: int(str(v).replace(a, b))


def backspace(v: int) -> int:
    return v // 10


def octal(v: int) -> int:
    return int(f"{v:o}")


def make_button(label: str) -> Button:
    """One button's text, without the brackets, to the function it performs."""
    match label:
        case "oct":
            return octal
        case "bksp":
            return backspace
        case _ if label.startswith("*"):
            k = int(label[1:])
            return lambda v: v * k
        case _ if label.startswith("/"):
            k = int(label[1:])
            return lambda v: v // k
        case _ if "->" in label:
            return replace(*label.split("->"))
        case _ if label.isdigit():
            return append(label)
    raise ValueError(f"unknown button [{label}]")


def parse_input(raw: str) -> list[Button]:
    """Every [...] on the line, in order.  \\r and \\n are never inside brackets."""
    return [make_button(label) for label in BUTTON_RE.findall(raw)]


def press_all(values: Iterable[int], buttons: list[Button]) -> set[int]:
    return {press(v) for v in values for press in buttons}


def capped(press: Button) -> Button:
    """Part 2's safety feature: a press that would overflow the screen does nothing."""

    def run(v: int) -> int:
        w = press(v)
        return w if w <= MAX_SCREEN else v

    return run


def reachable(buttons: list[Button], max_presses: int | None = None) -> set[int]:
    """Every value reachable from 0, in at most max_presses (None: any number)."""
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        frontier = press_all(frontier, buttons) - seen
        seen |= frontier
        presses += 1
    return seen


def part1(buttons: list[Button]) -> int:
    return sum(reachable(buttons, max_presses=3))


def part2(buttons: list[Button]) -> int:
    return sum(reachable([capped(b) for b in buttons]))


def solve(raw: str) -> tuple[int, int]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
