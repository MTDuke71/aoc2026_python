"""Day 3: Foggy Forest.

Part 1: count grid-aligned squares whose four corners are all trees.
Part 2: count squares at any rotation.
"""

import itertools
from pathlib import Path

INPUT = Path(__file__).resolve().parent.parent / "inputs" / "day03.txt"


def parse_input(raw: str) -> list[list[int]]:
    # SIM113: enumerate() hands out the counter, so the manual ones go.
    # Was:  y = 0  /  x = 0
    trees = []
    tree_line = {}
    # Was:  for line in raw.splitlines():
    #           y += 1
    #           x = 0
    for y, line in enumerate(raw.splitlines(), start=1):
        # Was:  for square in line:
        #           x += 1
        for x, square in enumerate(line, start=1):
            if square == "#":
                trees.append([x, y])
                if y not in tree_line:
                    tree_line[y] = []
                tree_line[y].append(x)
    return trees, tree_line


def distance(pair: list[int]) -> int:
    return abs(pair[1] - pair[0])


def distance_pairwise_x(pair1: list[int], pair2: list[int]) -> int:
    return pair2[0] - pair1[0]


def distance_pairwise_y(pair1: list[int], pair2: list[int]) -> int:
    return pair2[1] - pair1[1]


def is_square_pairwise(pair1: list[int], pair2: list[int], tree_list: list[list[int]]) -> bool:
    x1, y1 = pair1
    x2, y2 = pair2
    if [x1 - distance_pairwise_y(pair1, pair2), y1 + distance_pairwise_x(pair1, pair2)] not in tree_list:
        return False
    return [x2 - distance_pairwise_y(pair1, pair2), y2 + distance_pairwise_x(pair1, pair2)] in tree_list


# it is a square if the there is point distance down from the first point and distance down from the second point exists in the tree list
def is_square(pair: list[int], tree_list: list[list[int]], y: int) -> bool:
    x1, y1 = pair[0], y
    x2, y2 = pair[1], y
    if [x1, y1 + distance(pair)] not in tree_list:
        return False
    return [x2, y2 + distance(pair)] in tree_list


def part1(parsed: tuple[list[list[int]], dict[int, list[int]]]) -> int:
    squares = 0
    trees, tree_line = parsed
    ymax = 0 if not trees else max(item[1] for item in trees)
    for y in range(1, ymax + 1):
        if y in tree_line:
            # PERF402: list() copies a list in one call.
            # Was:  tree_row = []
            #       for x_coords in tree_line[y]:
            #           tree_row.append(x_coords)
            tree_row = list(tree_line[y])
            row = list(itertools.combinations(tree_row, 2))
            for pair in row:
                if is_square(pair, trees, y):
                    squares += 1
    return squares


def part2(parsed: tuple[list[list[int]], dict[int, list[int]]]) -> int:
    trees, _tree_line = parsed
    squares = 0
    full_pairs = list(itertools.combinations(trees, 2))
    for pair1, pair2 in full_pairs:
        if is_square_pairwise(pair1, pair2, trees):
            squares += 1
    return squares // 2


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
