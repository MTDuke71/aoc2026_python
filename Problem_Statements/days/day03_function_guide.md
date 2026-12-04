# Day 03 Function Guide — Foggy Forest

Source: [`src/day03.py`](../../src/day03.py) ·
Comparison: [`AI_src/day03.py`](../../AI_src/day03.py) ·
Tests: [`tests/test_day03.py`](../../tests/test_day03.py) ·
Statement: [`day03.md`](day03.md)

Answers (accepted): **334** / **1620**.

## 1. The problem

The input is a grid of trees (`#`) and ground (`.`). Count the squares whose
four corners are all trees.

- **Part 1:** only grid-aligned squares, with horizontal and vertical sides.
- **Part 2:** squares at any rotation.

The statement's 5-square map shows part 1. Its trees sit on a 3×3 lattice,
which gives four small squares (side 2) and one large one (side 4):

```text
#.#.#      small: corners (1,1) (3,1) (1,3) (3,3), and three more like it
.....      large: corners (1,1) (5,1) (1,5) (5,5)
#.#.#
.....
#.#.#
```

Part 2 adds tilted squares. This one has a side running from (2, 1) to
(5, 2), a step of 3 right and 1 down:

```text
.#...      corners (2,1) (5,2) (4,5) (1,4)
....#
.....
#....
...#.
```

A solid 7×7 block of trees has 196 squares under part 2's rules. In part 1 a
solid 5×5 has 30, and that 30 is 4² + 3² + 2² + 1²: there are k² places for a
square of side 5 − k.

The real input is 141×141 with **1,504 trees**, so there are
1,504 × 1,503 / 2 = **1,130,256** pairs of trees. Rows hold between 2 and 21
trees, 10.7 on average.

## 2. Representation

Coordinates are **1-based**, `x` across and `y` down, as the
`enumerate(..., start=1)` loops in `parse_input` produce them.

`parse_input` returns two views of the same trees:

- `trees`: a `list` of `[x, y]` lists in reading order (row by row, left to
  right). Both parts use this to ask "is there a tree here?", with
  `[x, y] in trees`.
- `tree_line`: a `dict` from row number to that row's x-coordinates, e.g.
  `{1: [3], 3: [1, 5], 5: [3]}` for the `..#..` diamond. Only part 1 uses it.

Because `y` grows *downward*, "down" means adding to y. That matters for which
way a 90° turn goes (§3).

`splitlines()` removes a trailing `\r`, so CRLF input parses cleanly
(`test_crlf_input`, `test_part2_crlf_input`).

## 3. Function walkthrough

### `parse_input(raw) -> (trees, tree_line)`

Two nested `enumerate` loops, one over rows and one over the characters in a
row. Each `#` is appended to `trees` and to its row's list in `tree_line`,
using the same `if not in: = []` then `append` dict pattern as days 1–2.

The `enumerate` form came from ruff's SIM113 suggestion. The old manual
counters are kept in comments. One bug you fixed on the way here: the first
version set `x = 0` once, outside the row loop, so x kept counting across
rows. On `'..#.\n#...'` it gave `[[3, 1], [5, 2]]` where the right answer is
`[[3, 1], [1, 2]]`. With `enumerate`, every row starts a new count, so that
bug can no longer happen.

### `part1(parsed) -> int`

For each row, take every pair of trees in it (`itertools.combinations`). A
pair at x1 < x2 is the **top side** of a candidate square of side
`d = x2 - x1`. `is_square` checks for the two bottom corners, `d` rows down:

```text
is_square((x1, x2), trees, y):
    [x1, y + d] in trees  and  [x2, y + d] in trees
```

Trace on the 5-square map:

| Row | Pair | d | Checks | Square? |
|---|---|---|---|---|
| 1 | (1, 3) | 2 | (1, 3), (3, 3) | yes |
| 1 | (1, 5) | 4 | (1, 5), (5, 5) | yes |
| 1 | (3, 5) | 2 | (3, 3), (5, 3) | yes |
| 3 | (1, 3) | 2 | (1, 5), (3, 5) | yes |
| 3 | (3, 5) | 2 | (3, 5), (5, 5) | yes |
| 3 | (1, 5) | 4 | row 7 doesn't exist | no |
| 5 | all three | — | nothing below row 5 | no |

The total is 5. Only looking *down* is what makes each square count once:
every square has exactly one top side.

On the real input: 8,343 row pairs give 334 squares. For example, row 1 has
the pairs (60, 129) and (98, 119), with sides 69 and 21. We checked both by
hand against the raw file while you were writing this.

The `ymax = 0 if not trees else ...` guard came from a failing test: on an
all-ground map, `max()` of an empty sequence raises `ValueError`.

### `part2(parsed) -> int`

Every pair of trees (`combinations(trees, 2)`, all 1.13 M of them) is treated
as a candidate **side** a → b, with step `(dx, dy) = b − a`. The next side of
the square is that step turned 90°: **(dx, dy) → (−dy, dx)**.
`is_square_pairwise` checks for the two corners that turned step reaches:

```text
d = a + (−dy, dx)        c = b + (−dy, dx)
```

With y pointing down, (4, 0), a step to the right, turns into (0, 4), a step
down. So a top side finds the square below it, just as in part 1.

`distance_pairwise_x` and `distance_pairwise_y` return the *signed*
differences. Getting there took two fixes, and the tests caught both:

1. **The first version didn't turn the step.** It added (−dx, +dy), which
   reflects the step instead of rotating it. For the top side
   (1, 1) → (5, 1) it looked at (−3, 1) and (1, 1) instead of (1, 5) and
   (5, 5). Three of the one-square maps came out 0.
2. **`abs()` on the differences threw away direction,** so a side sloping
   down-left was treated as sloping down-right.

**Why the last line is `squares // 2`.** Here is which pairs find the
tilted square from §1:

| Pair a → b | Step | Checks | Found? |
|---|---|---|---|
| (2,1) → (5,2) | (3, 1) | (1,4), (4,5) | **yes** |
| (5,2) → (4,5) | (−1, 3) | (2,1), (1,4) | **yes** |
| (2,1) → (1,4) | (−1, 3) | (−1,0), (−2,3) | no |
| (1,4) → (4,5) | (3, 1) | (0,7), (3,8) | no |
| the two diagonals | (2, 4), (−4, 2) | — | no |

Each square is found by **exactly two** of its sides. §4 explains why. The
statement doesn't say this, so
`test_part2_matches_corner_set_count_on_random_grids` checks it on 300 random
grids against a reference count that can't double-count.

### Small things in the file

- `parse_input` is annotated `-> list[list[int]]` but returns a tuple
  `(trees, tree_line)`. Python never checks annotations, so this is
  documentation only.
- `part2` unpacks `tree_line` into `_tree_line` and never uses it. The
  underscore came from ruff's RUF059 fix.
- `tree_row = list(tree_line[y])` in part 1 copies a list that
  `combinations` only reads. Passing `tree_line[y]` directly would also work.
- `is_square` computes `distance(pair)` twice, and `is_square_pairwise` calls
  each `distance_pairwise_*` helper twice. Each call is cheap; §5 shows the
  real cost is elsewhere.
- The file is `ruff format`-clean and `ruff check`-clean.

## 4. Why it is correct

**Part 1.** Every grid-aligned square has one top side: two trees in the same
row, d apart. Its bottom corners are exactly d rows below. Part 1 tries every
same-row pair once, from left to right, and checks those two corners. So every
square is found, and found once, from its top side. Nothing that isn't a
square gets in, because all four corners are checked.

**Part 2: every square is found.** Walk around any square so that each step
turns the same way as (dx, dy) → (−dy, dx). The four sides are then
v, turn(v), turn²(v), turn³(v): each is the one before it turned 90°. For
whichever side a → b you start from, the other two corners are b + turn(v)
and a + turn(v). That's exactly what `is_square_pairwise` checks. So any
pair that `combinations` hands over *in the walking direction* finds its
square.

**Part 2: found exactly twice.** `combinations` keeps `trees`' reading order,
so every pair it gives has b after a: either a lower row (dy > 0), or the
same row and further right (dy = 0, dx > 0). That's half of all directions,
call it the "forward" half. The square's four walking-direction sides come
in two opposite pairs: v and turn²(v) = −v, then turn(v) and turn³(v). For
any nonzero step, exactly one of a step and its opposite is forward. So
exactly **two** of the four sides reach the check, and each square counts
twice. In the tilted example, the forward sides are (3, 1) and (−1, 3). The
backward sides, (−3, −1) and (1, −3), only appear as the pairs reversed,
and reversed they point against the walking direction, so the check misses.

Nothing else gets counted: a hit means the pair plus the two checked points
form four trees at the corners of a square. A rectangle that isn't square
fails because its sides aren't equal, and a turned step keeps its length.

The random-grid tests compare both parts, for both implementations, with a
reference that stores each square as the `frozenset` of its four corners and
returns how many distinct sets it found.

## 5. Complexity

Let T = number of trees (1,504) and P = T(T − 1)/2 pairs (1.13 M).

- Parse: one pass over the 141 × 141 grid.
- Part 1: 8,343 row pairs, each with up to two lookups.
- Part 2: P pairs, each with up to two lookups.

**The lookup is the cost.** `[x, y] in trees` on a list compares against
each element in turn until it finds a match, so a miss scans all 1,504.
Measured: 10,000 misses take 122 ms on the list against 0.27 ms on a set of
tuples, about 450× slower per lookup. Only 41,468 of the 1.13 M pairs get as
far as the second check. So part 2 is about 1.13 M full list scans:
1.13 M × 12.2 µs ≈ 13.8 s, which is most of the measured 14.7 s. Part 2 is
O(P · T) ≈ O(T³) with a list, and O(P) = O(T²) with a set.

`bench.py 3`, best of 5 on the real input, in ms:

| phase | src | ai |
| --- | ---: | ---: |
| parse | 0.649 | 0.564 |
| part 1 | 108.709 | 1.352 |
| part 2 | 14668.809 | 101.975 |
| total | 14778.167 | 103.892 |

Medians were within 1.5% of the bests on both rows.

## 6. Comparison with `AI_src/day03.py`

Same answers. The tests run every check against both.

| | `src` | `AI_src` |
| --- | --- | --- |
| trees | `list` of `[x, y]`, plus a row dict | `frozenset` of `(x, y)` tuples |
| coordinates | 1-based | 0-based |
| part 1 | rows from the dict, `combinations`, check two corners | rows via `defaultdict(list)`, same check through `closes_square` |
| part 2 | all pairs, check, then `// 2` | all pairs with `dx > 0` only, no halving |
| counting | `for` loop with `squares += 1` | `sum(...)` over a generator of bools |

**Almost the whole gap is list vs set.** Your algorithm with one change,
looking up tuples in a `set` instead of lists in a `list`, measured on the
real input:

| part 2 variant | ms |
| --- | ---: |
| `src` as written (list lookups) | 14,669 |
| your helpers, set lookup | 170 |
| your algorithm inline, set lookup, `// 2` | 90 |
| `AI_src`: `dx > 0` filter, `sum` + `closes_square` | 101 |
| `AI_src` without the filter, `// 2` | 149 |

The same swap takes part 1 from 108.7 ms to 0.48 ms. **Your algorithm is as
good as the AI version's.** Written inline with a set, it's slightly faster,
because the AI version pays a Python function call per pair. The data
structure is the whole story. A Python `set` (and a `dict`'s keys) is a hash
table, the same idea as a lookup indexed by a hash of the key, and a
membership test costs about the same whether it holds 10 trees or 10,000.
`in` on a list is a linear search.

A set needs hashable items, so the points become tuples `(x, y)`, which can't
be changed, instead of lists `[x, y]`, which can. `{tuple(t) for t in trees}`
converts them.

**The `dx > 0` filter vs `// 2`.** The AI version keeps only pairs whose step
points right, (dx > 0, dy ≥ 0). Of a square's four walking-direction sides,
exactly one points that way, so each square is found once. That skips about
half the pairs (593,773 kept of 1,130,256) and saves about a third of the
time (101 vs 149 ms). Your `// 2` is just as correct: the random-grid test
pins it.

**Part 1 as a special case of part 2.** In the AI version, part 1 calls the
same `closes_square` with a horizontal step (d, 0). Turned, that's (0, d),
which is exactly your "go down d" check. Your separate `is_square` says the
same thing in part 1's own terms, which is easier to read if you never look
at part 2.

**Where your version reads just as well:** the explicit `for` loop and
`squares += 1` read more plainly than `sum()` over bools, which relies on
`True` counting as 1. And returning `tree_line` from `parse_input` saves
part 1 from rebuilding the rows, which the AI version does every time.

## 7. If I were writing this in Rust

The port of your algorithm, with a `HashSet` for the lookup:

```rust
use std::collections::{BTreeMap, HashSet};

type Point = (i32, i32);

fn parse(raw: &str) -> Vec<Point> {
    let mut trees = Vec::new();
    for (y, line) in raw.lines().enumerate() {
        for (x, b) in line.bytes().enumerate() {
            if b == b'#' {
                trees.push((x as i32 + 1, y as i32 + 1));
            }
        }
    }
    trees
}

fn part1(trees: &[Point], set: &HashSet<Point>) -> usize {
    let mut rows: BTreeMap<i32, Vec<i32>> = BTreeMap::new();
    for &(x, y) in trees {
        rows.entry(y).or_default().push(x);
    }
    let mut squares = 0;
    for (&y, xs) in &rows {
        for i in 0..xs.len() {
            for j in i + 1..xs.len() {
                let d = xs[j] - xs[i];
                if set.contains(&(xs[i], y + d)) && set.contains(&(xs[j], y + d)) {
                    squares += 1;
                }
            }
        }
    }
    squares
}

fn part2(trees: &[Point], set: &HashSet<Point>) -> usize {
    let mut squares = 0;
    for i in 0..trees.len() {
        for j in i + 1..trees.len() {          // = itertools.combinations
            let ((x1, y1), (x2, y2)) = (trees[i], trees[j]);
            let (dx, dy) = (x2 - x1, y2 - y1);
            if set.contains(&(x1 - dy, y1 + dx)) && set.contains(&(x2 - dy, y2 + dx)) {
                squares += 1;
            }
        }
    }
    squares / 2
}

// main: let set: HashSet<Point> = trees.iter().copied().collect();
```

Compiled with `rustc -O` and run on the real input:
`part1=334 part2=1620`, about 10 ms for the whole program over three runs.

Points the port brings out:

- **Signed coordinates.** `x1 - dy` goes negative near the left edge: the
  first trace in §3 looked at (−3, 1). With `usize` that subtraction would
  panic in a debug build and wrap in release. `i32` lets the off-grid point
  simply miss the set. Python ints are signed and unbounded, so neither
  version had to think about it.
- **`(i32, i32)` is hashable by default,** so it goes straight into a
  `HashSet`. Rust has no direct equivalent of the Python list-in-list `in`
  trap: you would have to write `trees.contains(&p)` on a `Vec` on purpose,
  and the name makes the linear scan visible.
- **`for j in i + 1..n`** is `combinations(trees, 2)` with no iterator
  object. That's the plain nested index loop you'd write in C.
- **`BTreeMap` vs `HashMap`** for the rows: either works. The B-tree gives
  rows in order, like Python dicts preserving insertion order here.
- An embedded alternative: the grid is 141 × 141, so a `[[bool; 141]; 141]`
  (or a bitset of 19,881 bits, under 2.5 KB) gives the lookup with no
  hashing at all, at the cost of a bounds check before indexing with
  possibly negative coordinates.

## 8. Possible optimization

The one change worth making is the list → set swap: one line in
`parse_input`, `{tuple(t) for t in trees}`, plus tuples instead of lists in
the two `in` checks. Measured above, that's about 160× on part 2
(14,669 → 90 ms) and about 220× on part 1 (108.7 → 0.48 ms).

After that, the AI version's `dx > 0` filter halves the pairs part 2 looks
at and makes the `// 2` unnecessary. It saves about a third. At about 0.1 s
for the whole day in Python, and 10 ms in Rust, nothing past that is worth
the extra code.
