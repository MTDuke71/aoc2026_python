# Day 06 Function Guide — Obscured Airfield

Source: [`src/day06.py`](../../src/day06.py) ·
Comparison: [`AI_src/day06.py`](../../AI_src/day06.py) ·
Tests: [`tests/test_day06.py`](../../tests/test_day06.py) ·
Statement: [`day06.md`](day06.md)

Answers (accepted): **1298** / **44,57**.

## 1. The problem

The input is a wiring list for a square grid of lights. Each line is one
light, a dash, and some of the lights it's wired to:

```text
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
```

Every wire joins two lights that are up/down/left/right neighbours, and each
wire is written once, under either end. The example unfolds into:

```text
4--9--2
|  |  |
1--6--5
|  |  |
3--8--7
```

- **Part 1:** the ID of the light in the exact middle of the grid (`6`
  in the example).
- **Part 2:** the statement gives coordinates for lights 1, 2 and 3. Rotate
  and flip the grid so those three land where they should, and report the
  coordinates of light 2026 as `x,y`. In the example, with 1 at `11,20`, 2 at
  `10,22` and 3 at `12,20`, light 7 lands at `12,22`.

The real input is a **41 × 41** grid: 1,681 lights and 3,280 wires on 1,563
lines. IDs run from 1 to 2026 with gaps.

### The key fact

The number of wires on a light tells you where it is: a **corner** has 2,
a light on a **side** has 3, and an **interior** light has 4. That gives
you a starting point (any corner) without knowing anything else about the
layout.

## 2. Representation

- **The graph** is `dict[str, list[str]]`: light ID → the IDs it's wired
  to, with each wire added in both directions. IDs stay as strings. They
  are only ever compared whole, so `"1"` and `"12"` never get mixed up
  (pinned by `test_part1_ids_that_are_prefixes_of_each_other`).
- **The map** (part 2) is `dict[str, tuple[int, int]]`: light ID →
  `(row, col)`. Row 0 is one side of the grid, starting at a corner. This is
  *our* orientation, not the statement's.
- **An orientation** is three on/off choices: swap row and column, mirror the
  first coordinate, mirror the second. 2 × 2 × 2 = 8, which is exactly the
  number of ways to rotate and flip a square.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

Splits the input into lines and drops blank ones. `splitlines()` treats
`\r\n` as a single line break, so CRLF input never leaves a `\r` on the
last ID of a line (`test_crlf_input`).

### `build_graph(parsed)` and `add_undirected_edge(graph, u, v)`

Each line `"5-7,6,2"` splits on `-` into the head `"5"` and the rest, and the
rest splits on `,`. Every pair goes in both directions with
`setdefault(u, []).append(v)`, which creates the list the first time a light
is seen. On the real input, the 1,563 lines become 1,681 lights.

### `find_corner_nodes`, `find_edge_neighbor_nodes`, `find_inner_nodes`

Filters on neighbour count: lights with 2 neighbours (the four corners), the
neighbours of a light that have 3 (side lights), and the neighbours of a light
that have 4 (interior lights).

### `step_straight(graph, previous, current) -> str`

The core of part 1. You've just moved from `previous` to `current`. Which
neighbour of `current` is **straight ahead**, with no coordinates to go on?

Here's a trace on the example, moving `4 → 9` along the top:

```text
neighbours of 9:  4, 2, 6      (4 is where we came from)
neighbours of 4:  {9, 1}

candidate 6:  neighbours {9, 1, 5, 8}  ∩ {9, 1} = {9, 1}  → 2 shared → a turn
candidate 2:  neighbours {9, 5}        ∩ {9, 1} = {9}     → 1 shared → straight
```

A light to the left or right of `current` forms a small square with
`previous`, so it shares *two* neighbours with `previous`: `current` and the
fourth corner of that square. The light straight ahead shares only `current`.
The same test works along a side, where there's no light on one of the two
sides.

### `walk_straight(graph, previous, current, steps)`

Calls `step_straight` `steps` times and returns the last two lights. Returning
`previous` as well as `current` means the caller can keep walking, or turn,
from where the walk stopped.

### `part1(parsed) -> int`

```text
corner → first neighbour → half - 1 more straight steps   (middle of a side)
turn inward: the one interior neighbour
→ half - 1 more straight steps                           (centre)
```

With n = 41, `half = 20`, so it's 19 steps along the side, one turn, and 19
steps in: 38 calls to `step_straight` (counted). In the example, `half = 1`,
so both walks take 0 steps: corner `7` → `8` → its interior neighbour `6`.

`part1_orig` is the first working version, kept as written. It walks the side
using "the side neighbour I didn't come from", and walks the interior using
the shared-neighbour test, which became `step_straight`.

### `create_all_rows(graph) -> dict[str, tuple[int, int]]`

*Claude wrote this one, at Matt's request, after he had placed row 0
himself.* It gives every light a `(row, col)` on our own map:

- **Row 0:** start at a corner, step to its first neighbour, then call
  `step_straight` until the far corner. The k-th light is `(0, k)`.
- **Rows 1 to n−1:** the light at `(row, col)` is the one neighbour of
  `(row−1, col)` that isn't placed yet.

Trace on the example. Row 0 is `7, 8, 3`, then:

```text
above 7: neighbours 8, 5      → 8 placed      → 5 is (1, 0)
above 8: neighbours 7, 6, 3   → 7, 3 placed   → 6 is (1, 1)
above 3: neighbours 1, 8      → 8 placed      → 1 is (1, 2)
```

`grid[row][col]` keeps the IDs row by row, so "the light above" is a plain
index. `n not in coords` is a dict lookup, O(1).

### `mirrorx_coords`, `mirrory_coords`, `swap_coords`

The three building blocks of an orientation, each changing one thing:

| function          | `(13, 4)` becomes | what it does                |
| ----------------- | ----------------- | --------------------------- |
| `mirrorx_coords`  | `(27, 4)`         | reverses the first axis (`40 − x`) |
| `mirrory_coords`  | `(13, 36)`        | reverses the second axis    |
| `swap_coords`     | `(4, 13)`         | exchanges the axes          |

Every combination of the three gives 8 different positions for `(13, 4)`
(checked), one per orientation.

### `orient(point, swap, flip_x, flip_y, bound)` and `part2(parsed, anchors, target) -> str`

*Claude wrote these two, at Matt's request, using his three helpers.*
`orient` applies the helpers whose flags are set. `part2`:

1. builds the map with `create_all_rows`;
2. loops over the 8 flag combinations. For each, it orients light 1, and
   the shift is whatever moves it onto its anchor;
3. keeps the orientation where that same shift also puts lights 2 and 3 on
   theirs, applies it to `target`, and returns `f"{x},{y}"`.

On the real input it's the third combination tried: no swap, mirror the
first axis, shift `(20, 26)`.

```text
light 1:    (13, 4)  → mirror x → (27, 4)  → + (20, 26) → (47, 30)  ✓ anchor
light 2026: (16, 31) → mirror x → (24, 31) → + (20, 26) → (44, 57)
```

That's the `x = 60 − row`, `y = col + 26` that Matt worked out by hand in
`part2_explore`: 40 − row + 20 = 60 − row.

`target` and `anchors` are parameters so the tests can run the statement's
example (light 7, other anchors) and random grids in all 8 orientations.

### How the solution got here

- **Part 1** was accepted on 2026-12-07 with the walk above. `part1_orig`
  is the first version.
- **Part 2 plan:** Matt wrote down the approach before coding: give every
  light a `(row, col)` by walking straight lines, then find the flip and
  rotation from lights 1, 2 and 3. He noted that the rows starting at corners
  would need special handling.
- **Row 0:** Matt placed it himself with a walk that recorded `(0, k)`. Two
  bugs came up in review: after the step, the new light was given column
  `i` instead of `i + 2`, which put the far corner at `(0, 38)` alongside
  light `84`, and the coordinates were stored as `str(...)` instead of
  tuples.
- **Remaining rows:** a level 1 hint (each light in row 1 is wired to the
  placed light above it). Matt then asked Claude to write `create_all_rows`.
- **The transformation:** Matt compared the map with the anchors himself and
  found `y = col + 26`. A level 1 hint for x (compare how row and x change
  between two anchors) gave `x = 60 − row`. His first submission, `44,60`,
  had `29` typed for `26`; `44,57` was accepted.
- **Generalizing:** a level 1 hint (8 orientations; try each). Matt wrote
  the mirror and swap helpers over several reviews: the first versions
  always mirrored both coordinates together, which reaches only 4 of the 8
  orientations. Claude wrote `orient` and the search in `part2` on request.

## 4. Why it is correct

**`step_straight` finds the light straight ahead.** Coming from P to C,
C's other neighbours are at most three: ahead A, and left/right L and R.

- **L shares two neighbours with P.** L and P are both next to C, and also
  both next to the fourth corner D of the square C–L–D–P. D is inside the
  grid whenever L and P are, since its row comes from one of them and its
  column from the other.
- **A shares only C with P.** A and P are two apart in a straight line, so
  C is the only cell next to both.

So "shares exactly one neighbour with P" picks out A and nothing else. Since
it never uses coordinates, it works just the same along a side.

**Part 1.** From a corner, 1 + (half − 1) = half steps along a side reach the
middle of that side. Turning inward and taking half steps more reaches the
middle row and middle column, which is the centre. "Middle" assumes n is
odd. The real input (41) and every test grid are odd.

**`create_all_rows`.** Row 0 is a side because the walk starts at a corner
and keeps going straight. Assume rows 0 to r−1 are placed. The light at
`(r−1, c)` has neighbours `(r−2, c)` and `(r−1, c±1)`, which are all placed,
and `(r, c)`, which isn't. Lights already placed in row r aren't neighbours of
`(r−1, c)`. So exactly one neighbour is unplaced, and it's `(r, c)`. The
function checks that count, and raises an error rather than guessing.

**Part 2.** Rotations and flips are the only ways to put a square back on a
square grid, and the three flags generate all 8 of them. Once one is picked,
light 1 fixes the shift. Lights 2 and 3 confirm it: when 1, 2 and 3 aren't in
a line, only one orientation can put all three on their anchors. That holds
for the real input (checked 2026-12-07, noted in the test module). If the
three were in a line, two orientations could fit, and `part2` would return the
first one.

## 5. Complexity

Let n be the side length (41) and N = n² the number of lights (1,681). Each
light has at most 4 wires, so there are fewer than 2N wires.

- **`build_graph`:** O(N). It runs once in `part1` and again in `part2`.
- **`step_straight`:** O(1). It builds two sets of at most 4 IDs.
- **Part 1:** O(n) after the graph is built: 38 steps.
- **Part 2:** O(N). `create_all_rows` visits each light once (39
  `step_straight` calls for row 0, then 1,640 lookups), and the orientation
  search is 8 × 3 constant-time checks.

`bench.py`, best of 5, milliseconds:

| Phase  |   src |    ai |
| ------ | ----: | ----: |
| parse  | 0.077 | 1.455 |
| part 1 | 0.927 | 1.256 |
| part 2 | 1.481 | 1.245 |
| total  | 2.485 | 3.956 |

`src`'s parse is only line splitting. Building the graph happens inside each
part, and takes **0.79 ms** of `part1`'s 0.93 ms (timed alone). The walk
itself costs about 0.13 ms.

## 6. Comparison with `AI_src/day06.py`

### Positions from two distance maps instead of walking

`AI_src` never walks straight lines. It does a breadth-first search (BFS)
from a corner A and another from a corner B on the same side, and reads each
light's position off its two distances.

Light 1 on the real input, with A at `(0, 0)` and B at `(0, 40)`:

```text
d_a = 17   = r + c           (hops from A)
d_b = 49   = r + (40 − c)    (hops from B)

r = (17 + 49 − 40) / 2 = 13
c = (17 − 49 + 40) / 2 = 4        → (13, 4)
```

On a grid, the BFS distance between two lights is the number of rows apart
plus the number of columns apart, which is why both formulas hold. It's a
shortcut, so it's pinned by `test_ai_positions_from_two_corner_distances`, on
random grids including even sizes. The two versions happen to choose the same
corners (`999` and `400`), so they produce the **same map**: light 2026 is at
`(16, 31)` in both.

```python
def positions(graph):
    side = math.isqrt(len(graph)) - 1
    corners = [light for light, wires in graph.items() if len(wires) == 2]
    d_a = distances(graph, corners[0])
    corner_b = next(c for c in corners if d_a[c] == side)
    d_b = distances(graph, corner_b)
    return {light: ((d_a[light] + d_b[light] - side) // 2,
                    (d_a[light] - d_b[light] + side) // 2) for light in graph}
```

**What it buys:** no special case for any row, no "unplaced neighbour"
reasoning. Two standard BFS passes and some arithmetic.

**What it costs:** part 1 has to place *every* light to find the centre.
Your walk touches about 40 lights; the BFS touches all 1,681, twice. Timed alone,
`positions` takes **1.23 ms**, against about 0.13 ms for your walk. For part
1 alone, your approach is the better algorithm: O(n) against O(N).

### Building the graph once

`AI_src`'s `parse_input` builds the graph (as `dict[int, set[int]]`), and
both parts reuse it. `src` builds it twice, once in each part. The `ai`
parse is slower than your `build_graph` because it converts every ID to
`int`. Timed with the same loop: lists of strings **0.76 ms**, sets of
strings 0.81 ms, sets of ints 1.10 ms. Strings work just as well here, since
IDs are never used as numbers. Your `int(current)` at the end of `part1` is
the only conversion needed.

### The 8 orientations

```python
def orientations():
    return [
        lambda p, swap=swap, sr=sr, sc=sc: (sr * p[swap], sc * p[not swap])
        for swap, sr, sc in product((False, True), (1, -1), (1, -1))
    ]
```

The same three choices as your flags, written as signs: multiplying by −1
reverses an axis, like your `bound − x`, and the shift takes up the
difference. `p[swap]` uses `False == 0` and `True == 1` as indexes.

The `swap=swap` default arguments are needed. A lambda looks up a variable
when it is *called*, not when it is created, so without them all 8 lambdas
would use the loop's last values. Checked:
`[lambda p: p*k for k in (1, 2)]` gives `[20, 20]` on input 10; with `k=k`
it gives `[10, 20]`.

**Where your version is clearer:** three nested `for` loops over `(False,
True)` and a function that calls `swap_coords`, `mirrorx_coords`,
`mirrory_coords` say exactly what's happening, with no indexing trick and
no default-argument gotcha. The `fits` flag with a loop does the same job as
`all(...)`. At 8 × 3 checks, speed doesn't come into it.

### Where your version is just as good or better

- **The straight-ahead rule** is a nice piece of reasoning: it finds direction
  from the shape of the wiring alone. `AI_src` has nothing like it, and for
  part 1 it's faster.
- **Strings as IDs** are cheaper to build and just as correct.
- **`part1_orig` and `part1` side by side** show the refactor: the inner
  loops became `step_straight` and `walk_straight`, and the second loop's
  shared-neighbour test turned out to work for the side too.

## 7. If I were writing this in Rust

```rust
use std::collections::HashMap;
type Graph = HashMap<u32, Vec<u32>>;

fn step_straight(g: &Graph, prev: u32, cur: u32) -> u32 {
    *g[&cur].iter()
        .find(|&&l| l != prev
              && g[&l].iter().filter(|x| g[&prev].contains(x)).count() == 1)
        .expect("nothing straight ahead")
}

fn orient((r, c): (i32, i32), swap: bool, fx: bool, fy: bool, bound: i32) -> (i32, i32) {
    let (mut x, mut y) = if swap { (c, r) } else { (r, c) };
    if fx { x = bound - x; }
    if fy { y = bound - y; }
    (x, y)
}

fn part2(g: &Graph, anchors: [(i32, i32); 3], target: u32) -> Option<(i32, i32)> {
    let coords = create_all_rows(g);                 // HashMap<u32, (i32, i32)>
    let bound = (g.len() as f64).sqrt() as i32 - 1;
    for bits in 0..8u8 {
        let (swap, fx, fy) = (bits & 4 != 0, bits & 2 != 0, bits & 1 != 0);
        let place = |l: u32| orient(coords[&l], swap, fx, fy, bound);
        let (x1, y1) = place(1);
        let (dx, dy) = (anchors[0].0 - x1, anchors[0].1 - y1);
        if (2..=3).all(|l| { let (x, y) = place(l);
                             (x + dx, y + dy) == anchors[l as usize - 1] }) {
            let (x, y) = place(target);
            return Some((x + dx, y + dy));
        }
    }
    None
}
```

- **Eight orientations are three bits.** `0..8u8` with masks `4`, `2`,
  `1` is the register-style version of the three nested loops: bit 2 = swap,
  bit 1 = mirror x, bit 0 = mirror y.
- **`Option` instead of `raise`.** "No orientation fits" is a value the
  caller has to handle, not an exception.
- **IDs as `u32`.** Rust makes you pick a type at parse time, and an integer
  key hashes faster than a `String`. The Python reason for keeping strings
  (no conversion cost) doesn't apply once parsing is compiled.
- **The closure `place` borrows `coords`** and captures `swap`, `fx`,
  `fy` by copy, fresh on each pass of the loop. The late-binding problem from
  the Python lambdas can't happen.
- **Checked:** the full program (with `build_graph` and `create_all_rows`
  translated line for line) compiles, and gives `(12, 22)` on the example
  and `(44, 57)` on the real input.

## 8. Possible optimization

Not needed at 2.5 ms. The obvious step is building the graph once in
`parse_input` instead of in each part, which saves about 0.8 ms (a third of
the total). Part 2 really only needs four positions (lights 1, 2, 3 and the
target), but finding any one light's row and column still means searching
outward from a corner, so a full placement is about as cheap as anything
else.
