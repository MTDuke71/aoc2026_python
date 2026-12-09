"""Day 7: Lava Flows.

Each line places one named location: at fixed coordinates, at an offset from
another location, or exactly halfway between two others.

Part 1: follow the instructions back from SHOVEL with `locate`, recursively,
until every location it depends on is known.

Part 2: X depends on locations that no line defines, so following
instructions forward fails.  Instead every line becomes an equation (one for
x, one for y) and Z3 solves all of them at once.  The three steps of part2
were written by Claude, one at a time, at Matt's request.
"""

from pathlib import Path

from z3 import Or, Real, Solver, sat, unsat

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day07.txt"


def parse_input(raw: str) -> list[str]:
    return [line for line in raw.splitlines() if line.strip()]


def parse_line(line: str) -> tuple[str, str]:
    """Parse a single line into a (name, instruction) tuple."""
    if " is " not in line:
        raise ValueError(f"Invalid line: {line}")
    name, instruction = line.split(" is ", 1)
    return name.strip(), instruction.strip()


def parse_instruction(instruction: str) -> tuple[str, ...]:
    """Parse an instruction into its components."""
    if instruction.startswith("at "):
        return ("at", instruction[3:].strip())
    if "from " in instruction:
        return ("from",) + tuple(instruction.split(" from "))
    if instruction.startswith("between "):
        parts = instruction[8:].strip().split(" and ")
        if len(parts) != 2:
            raise ValueError(f"Invalid between instruction: {instruction}")
        return ("between", parts[0].strip(), parts[1].strip())
    raise ValueError(f"Unknown instruction type: {instruction}")


def locate(name: str, locations: dict[str, tuple[str, ...]]) -> tuple[int, int]:
    """The (x, y) of `name`, working out any locations it depends on first."""
    components = locations[name]
    kind = components[1]

    if kind == "at":
        # ('A', 'at', '10606,13707')  ->  (10606, 13707)
        x, y = components[2].split(",")
        return (int(x), int(y))

    if kind == "from":
        # ('B', 'from', '+17,-161', 'A')  ->  A's position, plus the offset
        dx, dy = components[2].split(",")
        base_x, base_y = locate(components[3], locations)  # recursion: find A first
        return (base_x + int(dx), base_y + int(dy))

    if kind == "between":
        # ('SHOVEL', 'between', 'F', 'C')
        x1, y1 = locate(components[2], locations)
        x2, y2 = locate(components[3], locations)
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    raise ValueError(f"Unknown instruction type: {kind}")


def part1(parsed: list[str]) -> str:
    locations = {}
    for line in parsed:
        # print(line)  # Debug: print each line to see the input being processed
        name, instruction = parse_line(line)
        # print(f"Parsed line: name={name}, instruction={instruction}")  # Debug: print parsed line
        parsed_instruction = parse_instruction(instruction)
        components = (name,) + parsed_instruction
        # print(f"Parsed instruction: {components}")
        locations[name] = components
    # print(f"Locations so far: {locations}")  # Debug: print parsed instruction
    answer = locate("SHOVEL", locations)
    # print(locations['SHOVEL'])
    # print(f"Shovel location: {answer}")  # Debug: print the final answer
    return f"{answer[0]},{answer[1]}"


def part2(parsed: list[str]) -> str:
    instructions = []
    locations = {}
    xs = {}
    ys = {}

    for line in parsed:
        name, instruction = parse_line(line)
        parsed_instruction = parse_instruction(instruction)
        instructions.append((name,) + parsed_instruction)
        locations.setdefault(name, []).append(parsed_instruction)

    # Step 1: one x unknown and one y unknown for every name, defined or only mentioned.
    for components in instructions:
        kind = components[1]
        if kind == "at":
            names = [components[0]]
        elif kind == "from":
            names = [components[0], components[3]]
        else:  # between
            names = [components[0], components[2], components[3]]
        for n in names:
            if n not in xs:
                xs[n] = Real(f"{n}_x")
                ys[n] = Real(f"{n}_y")

    # Step 2: every line becomes one constraint on x and one on y.
    s = Solver()
    for components in instructions:
        name = components[0]
        kind = components[1]
        if kind == "at":
            # ('A', 'at', '10606,13707')  ->  A_x == 10606, A_y == 13707
            x, y = components[2].split(",")
            s.add(xs[name] == int(x))
            s.add(ys[name] == int(y))
        elif kind == "from":
            # ('B', 'from', '+17,-161', 'A')  ->  B_x == A_x + 17, B_y == A_y - 161
            dx, dy = components[2].split(",")
            base = components[3]
            s.add(xs[name] == xs[base] + int(dx))
            s.add(ys[name] == ys[base] + int(dy))
        else:
            # ('D', 'between', 'E', 'B')  ->  2 * D_x == E_x + B_x  (and the same for y)
            a, b = components[2], components[3]
            s.add(2 * xs[name] == xs[a] + xs[b])
            s.add(2 * ys[name] == ys[a] + ys[b])

    # Step 3: solve, and read X's position out of the solution.
    if s.check() != sat:
        raise ValueError("the instructions contradict each other")
    m = s.model()
    x = m[xs["X"]].as_fraction()
    y = m[ys["X"]].as_fraction()

    # A model is *one* solution.  Make sure it is the only one for X: ask Z3
    # for a solution where X is anywhere else, and expect it to find none.
    s.add(Or(xs["X"] != x, ys["X"] != y))
    if s.check() != unsat:
        raise ValueError("the instructions do not pin X down to one place")

    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"X is not on whole-number coordinates: {x}, {y}")
    return f"{x.numerator},{y.numerator}"


def solve(raw: str) -> tuple[str, str]:
    parsed = parse_input(raw)
    return part1(parsed), part2(parsed)


def main() -> None:
    parsed = parse_input(INPUT.read_text())
    print(f"part1={part1(parsed)}")
    print(f"part2={part2(parsed)}")


if __name__ == "__main__":
    raise SystemExit(main())
