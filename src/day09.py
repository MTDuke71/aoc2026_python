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

# This was my original implementation of the check_neighbors function, which checks the surrounding tiles to determine the correct tile type for a given position.
# def check_neighbors(grid: list[list[str]], x: int, y: int) -> str | None:
#     matches = None
#     match_cnt = 0
#     up    = get_tile(grid, x, y - 1)
#     down  = get_tile(grid, x, y + 1)
#     left  = get_tile(grid, x - 1, y)
#     right = get_tile(grid, x + 1, y)
    
#     seven_ok = (
#     down in ("|", "L", "J", ".")       # 7 reaches down: the tile below must reach up, or be unknown
#     and right not in ("-", "7", "J")  # 7 doesn't reach right: nothing to the right may reach left into it
#     and up not in ("|", "F", "7")      # 7 doesn't reach up: nothing above may reach down into it
#     and left in ("-", "F", "L","." )    # 7 reaches left: the tile to the left must reach right, or be unknown
#     )
#     if seven_ok:
#         matches = "7"
#         match_cnt += 1

#     F_ok = (
#     down in ("|", "L", "J", ".")       # F reaches down: the tile below must reach up, or be unknown
#     and right in ("-", "7", "J", ".")  # F reaches right: the tile to the right must reach left, or be unknown
#     and up not in ("|", "F", "7")              # F doesn't reach up: nothing above may reach down into it
#     and left not in ("-", "F", "L")            # F doesn't reach left: nothing to the left may reach right into it
#     )
#     if F_ok:
#         matches = "F"
#         match_cnt += 1
    
#     L_ok = (
#     down not in ("|", "L", "J")       # L doesn't reach down: nothing below may reach up into it
#     and right in ("-", "7", "J", ".")      # L reaches right: the tile to the right must reach left, or be unknown
#     and up  in ("|", "F", "7", ".")             # L reaches up: the tile above must reach down, or be unknown
#     and left not in ("-", "F", "L")        # L doesn't reach left: nothing to the left may reach right into it
#     )
#     if L_ok:
#         matches = "L"
#         match_cnt += 1

#     J_ok = (
#     down not in ("|", "L", "J")       # J doesn't reach down: nothing below may reach up into it
#     and right not in ("-", "7", "J")  # J doesn't reach right: nothing to the right may reach left into it
#     and up in ("|", "F", "7",".")              # J reaches up: the tile above must reach down, or be unknown
#     and left in ("-", "F", "L", ".")            # J reaches left: the tile to the left must reach right, or be unknown
#     )
#     if J_ok:
#         matches = "J"
#         match_cnt += 1

#     pipe_ok = (
#     down in ("|", "L", "J", ".")       # | reaches down: the tile below must reach up, or be unknown
#     and right not in ("-", "7", "J")  # | doesn't reach right: nothing to the right may reach left into it
#     and up in ("|", "F", "7",".")         # | reaches up: the tile above must reach down, or be unknown
#     and left not in ("-", "F", "L")    # | doesn't reach left: nothing to the left may reach right into it
#     )
#     if pipe_ok:
#         matches = "|"
#         match_cnt += 1

#     horizontal_ok = (
#     down not in ("|", "L", "J")       # - doesn't reach down: nothing below may reach up into it
#     and right in ("-", "7", "J", ".")      # - reaches right: the tile to the right must reach left, or be unknown
#     and up not in ("|", "F", "7")          # - doesn't reach up: nothing above may reach down into it
#     and left in ("-", "F", "L",".")        # - reaches left: the tile to the left must reach right, or be unknown
#     )
#     if horizontal_ok:
#         matches = "-"
#         match_cnt += 1

#     if match_cnt == 1:
#         return matches
#     return None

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

# Part 2 Helper Functions

OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}

def count_tiles(grid):
    return sum(1 for row in grid for ch in row if ch != "#")    

def shape_fits(grid: list[list[str]], x: int, y: int, shape: str) -> bool:
    for d, (dx, dy) in directions.items():
        neighbor = get_tile(grid, x + dx, y + dy)
        reaches_back = OPPOSITE[d] in TILES.get(neighbor, [])
        if d in TILES[shape]:
            # shape reaches this way: neighbour must reach back, or be unknown
            if neighbor != "." and not reaches_back:
                return False
        elif reaches_back:
            # shape doesn't reach this way: neighbour must not reach into it
            return False
    return True

def candidates(grid, x, y):
    return [s for s in TILES if s != "#" and shape_fits(grid, x, y, s)]

def check_neighbors(grid: list[list[str]], x: int, y: int) -> str | None:
    fits = candidates(grid, x, y)
    return fits[0] if len(fits) == 1 else None

def is_single_loop(grid: list[list[str]]) -> bool:
    """Check that every non-obstruction tile belongs to one closed pipe loop."""
    starting_tile = next(
        ((x, y) for y, row in enumerate(grid) for x, ch in enumerate(row) if ch != "#"),
        None,
    )
    if starting_tile is None:
        return False
    visited = set()
    pending = [starting_tile]
    while pending:
        x, y = pending.pop()
        if (x, y) in visited:
            continue
        shape = grid[y][x]
        if shape not in TILES:
            return False
        visited.add((x, y))
        for d in TILES[shape]:
            dx, dy = directions[d]
            nx, ny = x + dx, y + dy
            neighbor = get_tile(grid, nx, ny)
            if OPPOSITE[d] not in TILES.get(neighbor, []):
                return False
            pending.append((nx, ny))
    return len(visited) == count_tiles(grid)

def has_closed_subloop(grid: list[list[str]]) -> bool:
    total = count_tiles(grid)                   # tiles that are not '#'
    checked = set()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == '.' or ch == '#' or (x, y) in checked:
                continue
            group = set()
            open = False
            pending = [(x, y)]
            while pending:
                (cx, cy) = pending.pop()
                if (cx, cy) in group: continue
                group.add((cx, cy))
                for d in TILES[grid[cy][cx]]:
                    dx, dy = directions[d]
                    nx, ny = cx + dx, cy + dy
                    neighbor = get_tile(grid, nx, ny)
                    if neighbor == '.':
                        open = True                 # an end can still grow
                    elif OPPOSITE[d] in TILES.get(neighbor, []):
                        pending.append((nx, ny))
            checked.update(group)
            if not open and len(group) < total:
                return True                         # closed, but too small
    return False

def solve_board(grid):
    grid = fix_grid(grid)    
    if has_closed_subloop(grid):
        return None
    # run the deduction until it stops making progress
    best = None
    new_grid = [row[:] for row in grid]
    for y, row in enumerate(new_grid):
        for x, ch in enumerate(row):
            if ch == ".":
                options = candidates(new_grid, x, y)
                if not options:
                    return None
                if best is None or len(options) < len(best[2]):
                    best = (x, y, options)
    if best == None:
        if is_single_loop(grid):
            return grid
        else:
            return None                    

    for shape in best[2]:
        trial = [row[:] for row in grid]
        trial[best[1]][best[0]] = shape
        result = solve_board(trial)
        if result is not None:
            return result
    return None


def print_time(grid: list[list[str]]) -> int:
    total_time = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in PRINT_TIMES:
                pos_factor = 1 + r + 1000 * c
                total_time += PRINT_TIMES[ch] * pos_factor
    return total_time

def part1(parsed: list[list[str]]) -> int:
    fixed_grid = fix_grid(parsed)
    total_time = print_time(fixed_grid)
    # print("Fixed grid:")
    # for row in fixed_grid:
    #     print("".join(row))

    return total_time

def part2(parsed: list[list[str]]) -> int:
    solved = solve_board(parsed)
    total_time = print_time(solved)
    return total_time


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
