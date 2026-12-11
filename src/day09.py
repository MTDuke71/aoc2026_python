"""Day 9: Peaceful Parlor.

Part 1 is solved.  part2 still raises NotImplementedError; that is what
tests/conftest.py and bench.py key on to skip it, so an unsolved part can
never show up as an answer or a timing.
"""

from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day09.txt"

PRINT_TIMES: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

TILES: dict[str, list[str]] = {
    "|": ["U", "D"],
    "-": ["L", "R"],
    "F": ["D", "R"],
    "7": ["D", "L"],
    "L": ["U", "R"],
    "J": ["U", "L"],
    "#": []
}

directions = {
    "U": (0, -1),
    "D": (0, 1),
    "L": (-1, 0),
    "R": (1, 0),
}

def parse_input(raw: str) -> list[list[str]]:
    lines = [line for line in raw.splitlines() if line.strip()]
    return [list(line.rstrip()) for line in lines]


def check_neighbors(grid: list[list[str]], x: int, y: int) -> str | None:
    matches = None
    match_cnt = 0
    up    = get_tile(grid, x, y - 1)
    down  = get_tile(grid, x, y + 1)
    left  = get_tile(grid, x - 1, y)
    right = get_tile(grid, x + 1, y)
    
    seven_ok = (
    down in ("|", "L", "J", ".")       # 7 reaches down: the tile below must reach up, or be unknown
    and right not in ("-", "7", "J")  # 7 doesn't reach right: nothing to the right may reach left into it
    and up not in ("|", "F", "7")      # 7 doesn't reach up: nothing above may reach down into it
    and left in ("-", "F", "L","." )    # 7 reaches left: the tile to the left must reach right, or be unknown
    )
    if seven_ok:
        matches = "7"
        match_cnt += 1

    F_ok = (
    down in ("|", "L", "J", ".")       # F reaches down: the tile below must reach up, or be unknown
    and right in ("-", "7", "J", ".")  # F reaches right: the tile to the right must reach left, or be unknown
    and up not in ("|", "F", "7")              # F doesn't reach up: nothing above may reach down into it
    and left not in ("-", "F", "L")            # F doesn't reach left: nothing to the left may reach right into it
    )
    if F_ok:
        matches = "F"
        match_cnt += 1
    
    L_ok = (
    down not in ("|", "L", "J")       # L doesn't reach down: nothing below may reach up into it
    and right in ("-", "7", "J", ".")      # L reaches right: the tile to the right must reach left, or be unknown
    and up  in ("|", "F", "7", ".")             # L reaches up: the tile above must reach down, or be unknown
    and left not in ("-", "F", "L")        # L doesn't reach left: nothing to the left may reach right into it
    )
    if L_ok:
        matches = "L"
        match_cnt += 1

    J_ok = (
    down not in ("|", "L", "J")       # J doesn't reach down: nothing below may reach up into it
    and right not in ("-", "7", "J")  # J doesn't reach right: nothing to the right may reach left into it
    and up in ("|", "F", "7",".")              # J reaches up: the tile above must reach down, or be unknown
    and left in ("-", "F", "L", ".")            # J reaches left: the tile to the left must reach right, or be unknown
    )
    if J_ok:
        matches = "J"
        match_cnt += 1

    pipe_ok = (
    down in ("|", "L", "J", ".")       # | reaches down: the tile below must reach up, or be unknown
    and right not in ("-", "7", "J")  # | doesn't reach right: nothing to the right may reach left into it
    and up in ("|", "F", "7",".")         # | reaches up: the tile above must reach down, or be unknown
    and left not in ("-", "F", "L")    # | doesn't reach left: nothing to the left may reach right into it
    )
    if pipe_ok:
        matches = "|"
        match_cnt += 1

    horizontal_ok = (
    down not in ("|", "L", "J")       # - doesn't reach down: nothing below may reach up into it
    and right in ("-", "7", "J", ".")      # - reaches right: the tile to the right must reach left, or be unknown
    and up not in ("|", "F", "7")          # - doesn't reach up: nothing above may reach down into it
    and left in ("-", "F", "L",".")        # - reaches left: the tile to the left must reach right, or be unknown
    )
    if horizontal_ok:
        matches = "-"
        match_cnt += 1

    if match_cnt == 1:
        return matches
    return None

def get_tile(grid: list[list[str]], x: int, y: int) -> str:
    return '#' if y < 0 or y >= len(grid) or x < 0 or x >= len(grid[0]) else grid[y][x]

def fix_grid(grid: list[list[str]]) -> list[list[str]]:
    new_grid = [row[:] for row in grid]
    
    def swap(x, y, new_tile) -> None:
        nonlocal changed
        new_grid[y][x] = new_tile
        changed = True

    changed = True
    while changed:
        changed = False
        #print("Starting a new iteration of the fix loop")

        for y, row in enumerate(new_grid):
            for x, ch in enumerate(row):
                #print(f"Processing cell ({x}, {y}) with value '{ch}'")
                if ch == ".":
                    result = check_neighbors(new_grid, x, y)
                    if result is not None:
                        swap(x, y, result)
                        #print(f"Swapped cell ({x}, {y}) to '{result}'")
    return new_grid

def part1(parsed: list[list[str]]) -> int:
    fixed_grid = fix_grid(parsed)
    # print("Fixed grid:")
    # for row in fixed_grid:
    #     print("".join(row))
    total_time = 0
    for r, row in enumerate(fixed_grid):
        for c, ch in enumerate(row):
            if ch in PRINT_TIMES:
                pos_factor = 1 + r + 1000 * c
                total_time += PRINT_TIMES[ch] * pos_factor
    return total_time

def part2(parsed: list[list[str]]) -> int:
    raise NotImplementedError("day09 part2")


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
