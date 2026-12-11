# Day 09 Function Guide — Peaceful Parlor

Source: [`src/day09.py`](../../src/day09.py) ·
Comparison: [`AI_src/day09.py`](../../AI_src/day09.py) ·
Tests: [`tests/test_day09.py`](../../tests/test_day09.py) ·
Statement: [`day09.md`](day09.md)

Answers (accepted): **7987168531** / **8759582636**.

> **How part 2 was written.** Part 1 is Matt's, start to finish. For part 2,
> Matt first pasted in a search from another solution. It didn't work with
> his helpers (different coordinate order, a global board size, a different
> idea of what `fix_grid` returns), so it was taken out and part 1 committed
> as a checkpoint. He then wrote the search himself from hints: levels 1–3
> for the search, and again levels 2–3 for detecting closed loops early.
> Claude wrote `shape_fits` and the short `check_neighbors` on request, as a
> table-driven rewrite of his part 1 check (checked to give the same answer
> at all 13,308 damaged tiles on 8 boards). `has_closed_subloop` follows the
> level-3 pseudocode closely. `is_single_loop`, `solve_board`, `print_time`
> and the wiring are his.

## 1. The problem

A grid of tiles: `#` obstructions, `.` damaged traces, and six trace shapes,
each connecting exactly two of its four sides:

```text
|  up + down      F  down + right     L  up + right
-  left + right   7  down + left      J  up + left
```

Every non-`#` tile is a trace. Two neighbours are connected only if each
one reaches toward the other.

- **Part 1:** fill in every damaged tile whose shape is *forced* (only one
  shape fits its neighbours), repeating until nothing more is forced. Then
  price the board: base time × (1 + row + 1000 × column), summed over every
  known trace.
- **Part 2:** every trace must form **one closed loop** through every
  non-`#` tile. Fill in every damaged tile, then price the board.

The real input is 140 × 140: 19,600 tiles, 540 obstructions, 5,908 given
traces and 13,152 damaged tiles. Part 1's deduction fills in all but
**2,028** of them. Part 2 has to work out those 2,028 by search.

## 2. Representation

- The board is a `list[list[str]]`, indexed `grid[y][x]`: row first, then
  column. Everything else takes `(x, y)` and goes through `get_tile`.
- **Off the board counts as `#`.** `get_tile` returns `#` outside the grid,
  so edge tiles need no special case: a shape that reaches off the board is
  treated exactly like one reaching into an obstruction.
- Shapes are described by data, not code:
  - `TILES` maps each shape to the sides it reaches (`"F": ["D", "R"]`).
    `#` is in it with `[]`, meaning it reaches nothing.
  - `directions` maps a side to its `(dx, dy)` step.
  - `OPPOSITE` pairs each side with the one facing it (`U` with `D`).
- A guess is made on a **copy** of the grid. Undoing a wrong guess means
  dropping the copy, so nothing has to be put back by hand.

## 3. Function walkthrough

### `parse_input(raw)`

Splits into lines, drops blank ones, strips trailing whitespace (which takes
a CRLF file's `\r` with it), and turns each line into a list of characters
so a tile can be overwritten in place.

### `get_tile(grid, x, y)`

Returns the tile, or `#` if `(x, y)` is off the board.

### `shape_fits(grid, x, y, shape)` — the one rule

For each of the four sides:

- **If the shape reaches that way,** the neighbour must reach back, or be
  `.` (still unknown, so it could).
- **If the shape doesn't reach that way,** the neighbour must not reach back.

Worked through for the top-left tile of the first example, (0, 0):

```text
...#..      up:    off the board -> '#', reaches nothing
......      left:  off the board -> '#', reaches nothing
F...F.      down:  '.'
L..7..      right: '.'
```

- `F` reaches down and right, both `.`: fine. It doesn't reach up or left,
  and nothing there reaches in: fine. **Fits.**
- `7` reaches left, into `#`, which doesn't reach back and isn't `.`:
  **fails.** `|`, `-`, `L` and `J` all reach up or left, so they fail the
  same way.

So `candidates(E, 0, 0)` is `['F']`, and likewise (2, 0) next to the `#`
gives `['7']`. Tile (1, 0) between them starts with three possibilities
(`-`, `F`, `7`). Once its neighbours are `F` and `7`, both reaching toward
it, only `-` is left. That's the chain of deductions in the statement.

`reaches_back = OPPOSITE[d] in TILES.get(neighbor, [])` is the whole
connection test. `TILES.get(..., [])` makes `.` count as reaching nowhere.

### `candidates(grid, x, y)` and `check_neighbors(grid, x, y)`

`candidates` lists every shape that fits (it skips `#`). The length is what
matters:

| length | meaning                              | used by            |
|-------:|--------------------------------------|--------------------|
| 0      | nothing fits: this board is wrong    | `solve_board`      |
| 1      | forced                               | `check_neighbors`  |
| 2+     | undecided: a guess would be needed   | `solve_board`      |

`check_neighbors` returns the shape when exactly one fits, else `None`.

The original part 1 version wrote out all 24 conditions (6 shapes × 4 sides)
by hand. It is kept, commented out, in the source. The rewrite is the same
rule with the `in (...)` lists worked out from `TILES`, so one table answers
"does `F` reach down?" everywhere.

### `fix_grid(grid)` — deduce until nothing changes

Copies the grid, then sweeps every tile. Each `.` with exactly one fitting
shape gets it. If anything changed, it sweeps again. It returns the copy and
leaves its argument alone.

Shapes placed during a sweep are visible to the rest of that same sweep, so
one pass often fills a whole run of tiles. On the real input,
`check_neighbors` is called **63,802** times before the sweeps settle.

### `print_time(grid)` and `part1`

`print_time` adds `PRINT_TIMES[ch] * (1 + r + 1000 * c)` over every trace
character. `.` and `#` aren't in `PRINT_TIMES`, so they cost nothing.
`part1` is `print_time(fix_grid(parsed))`.

### `count_tiles(grid)`

The number of non-`#` tiles. A single loop through all of them has exactly
this many tiles.

### `is_single_loop(grid)` — the final check

Starts at the first non-`#` tile and spreads through connections with a
`pending` stack, collecting a `visited` set. It returns `False` at once if it
reaches a `.`, or a tile that doesn't reach back. At the end, it is one loop
only if `visited` holds every tile.

Why that is enough: every visited tile has exactly two connections and each
one is returned, so the visited group is a closed cycle. If it is also every
tile, there is nothing left over to form a second loop. On `TINY` (`F-7 /
|#| / L-J`) it visits all 8 border tiles and returns `True`. On `F7F7 /
LJLJ` it visits only the left square: 4 of 8, so `False`.

### `has_closed_subloop(grid)` — catching a wrong guess early

Same spreading as `is_single_loop`, but run from every trace, one connected
group at a time, and with a different meaning for `.`:

- A connection that leads into a `.` makes the group **open**. Its ends can
  still grow, so it isn't a problem yet.
- A group with no connection into a `.` is **closed**. Its tiles all have
  their shapes and connect only to each other, so nothing later can change
  it. If it is smaller than `count_tiles`, the final board can never be one
  loop, so this returns `True`.

| board          | group               | open? | size / total | result |
|----------------|---------------------|-------|-------------:|--------|
| `F7.. / LJ..`  | the 2×2 square      | no    | 4 / 8        | `True` |
| `F7 / LJ`      | the 2×2 square      | no    | 4 / 4        | `False`|
| `F-.. / LJ..`  | `F`, `-`, `L`, `J`  | yes   | —            | `False`|

`checked` stops it walking the same group again from another of its tiles.

### `solve_board(grid)` — the search

```text
1. grid = fix_grid(grid)                      deduce everything forced
2. has_closed_subloop?        -> None         a wrong guess, caught early
3. any '.' with no candidates -> None         a wrong guess, caught directly
4. no '.' left: is_single_loop? -> grid / None
5. take the '.' with the fewest candidates; for each shape:
       copy, place it, recurse; return the first result that isn't None
6. every shape failed         -> None
```

Step 5's choice matters: a tile with 2 candidates halves the search at worst,
where a tile with 4 could quarter it. Each call returns either a finished
board or `None`, and a success passes straight back up the chain of calls.

On the statement's examples, part 1 leaves 17 and 32 damaged tiles, and
`solve_board` is called 6 and 13 times.

Small note: `new_grid = [row[:] for row in grid]` makes a copy that is only
read (`candidates` changes nothing), so the scan could read `grid` directly.

### `part2(parsed)`

`print_time(solve_board(parsed))`. `solve_board` starts with `fix_grid`, so
part 2 starts from part 1's deductions without saying so. Starting from the
raw grid or from part 1's board gives the same answer (pinned by
`test_part2_example_from_any_stage`).

## 4. Why it is correct

**Part 1.** A placed shape is the only one consistent with its neighbours,
so on a valid board it is the true shape. Placing it can only *remove*
possibilities from neighbouring tiles, never add any. So the order in which
tiles are filled can't change which tiles end up filled: sweeping, or a work
queue as in `AI_src`, reach the same board (pinned tile for tile by
`test_ai_deduce_gives_the_statement_board`).

**Part 2.** Four things together make the search find the loop:

1. **Nothing true is ever thrown away.** `fix_grid` only places forced
   shapes. `candidates` only removes shapes that disagree with a tile already
   known. So the true shape of the guessed tile is always one of the options
   tried.
2. **Pruning only cuts dead branches.** Step 3: a tile with no possible shape
   can't be completed. Step 2: a closed group never changes again, so if it
   is too small, no completion is one loop.
3. **It finishes.** Every call either stops or places at least one shape
   before recursing, so the search can go at most 2,028 deep. In practice it
   reached depth 479, under Python's default recursion limit of 1000.
4. **The result is right.** A board is returned only when `is_single_loop`
   agrees.

The search returns the first loop it finds. Every test board was checked
outside the repo to have exactly one loop, so "first" is "the" loop there.
AoC's answer for the real input implies the same.

## 5. Complexity

Let N be the number of tiles (19,600).

- **Part 1:** each sweep is O(N), with a constant 6 × 4 checks per damaged
  tile. The number of sweeps depends on how far deductions chain. 63,802
  tile checks here.
- **Part 2:** each `solve_board` call costs a full `fix_grid`, a full
  `has_closed_subloop` (O(N)) and a full candidate scan (O(N)), whatever
  changed. Measured on the real input:

| measure                                  | value     |
|------------------------------------------|----------:|
| `solve_board` calls                      | 1,616     |
| deepest recursion                        | 479       |
| branches cut by `has_closed_subloop`     | 661       |
| time in `fix_grid`                       | 19.1 s    |
| time in `has_closed_subloop`             | 20.6 s    |
| total (with counters on)                 | 45.0 s    |

Almost all the time goes to re-checking the whole 140 × 140 board after
every guess, when a guess only changes a small area.

Before `has_closed_subloop` was added, the search was stopped after more
than a minute without finishing. In its first 30 s it made 10,578 calls and filled the whole board
5,064 times, every time with more than one loop.

`bench.py`, best of 5, milliseconds:

| phase  | src        | ai      |
|--------|-----------:|--------:|
| parse  | 0.070      | 0.064   |
| part 1 | 286.183    | 87.899  |
| part 2 | 48,267.075 | 64.332  |
| total  | 48,553.328 | 152.295 |

## 6. Comparison with `AI_src/day09.py`

### Part 1: a work queue instead of repeated sweeps

Same rule, same answer. `AI_src`'s `deduce` starts with every `.` in a
`deque`. When a tile gets a shape, only its damaged neighbours go back on the
queue, since nothing else's options changed. That's **20,759** tile checks
against src's **63,802**, and 88 ms against 286 ms: the ~3× matches.

For a single pass of part 1 at 0.3 s, the sweep is perfectly fine, and it is
simpler to reason about: "repeat until a whole pass changes nothing" is
obviously a fixed point. The queue earns its keep inside a search that
deduces thousands of times.

### Part 2: deciding edges instead of tiles

src asks, for each tile, "which of six shapes goes here?". `AI_src` asks,
for each pair of neighbouring tiles, "is there a connection between these
two, yes or no?". There are 36,814 such edges. A tile's shape is just which
two of its four edges are on. Three rules propagate:

1. a tile with **2 edges on** has its other edges off;
2. a tile with **exactly 2 edges not yet off** has both of them on;
3. an edge that would **join the two ends of one path** is off, unless it
   closes the loop through every tile.

Rule 3 is src's `has_closed_subloop`, applied before the mistake instead of
after it. Each tile at the end of a path stores the tile at its other end
(`end[c]`). When an edge goes on, the two paths merge and the two far ends
update each other in O(1). If those far ends are neighbours, the edge
between them is set off at once. src finds the same thing by flood-filling
the whole board, O(N), after every guess.

What that buys, measured:

| version                                | search calls | part 2  |
|----------------------------------------|-------------:|--------:|
| src (tiles, sub-loop check after)      | 1,616        | 48.3 s  |
| `AI_src` without rule 3 (reject only when a loop actually closes) | 1,563 | 1.6 s |
| `AI_src` with rule 3                   | 1            | 0.064 s |

**With all three rules, the real input needs no guesses at all**: one call
of `search`, which finds the board already complete. The middle row shows
the two ingredients separately. Edge propagation alone makes each step cheap
(1.6 s for about the same number of calls as src). Rule 3 is what removes the
search.

Why edges propagate further: when a tile could still be `F` or `7`, src
knows nothing new, because both are still possible. In edge terms, both
shapes reach down, so the down edge is on, and the tile below learns that
immediately. Tile-level deduction only acts when a tile is down to one
shape. Edge-level deduction acts on every fact that all the remaining shapes
share.

### Idioms, and what each buys

- **`State` dataclass with `copy()`.** All the mutable search state is in one
  object, copied whole before a guess. src's equivalent is copying the grid,
  which is just as clear for a single grid.
- **`raise Contradiction`** instead of returning `None` through every helper.
  A contradiction found three calls deep inside propagation jumps straight to
  the `except` in `search`. src's helpers are shallow enough that returning
  `None` is just as clean.
- **Integer ids and flat lists** (`edge[e]`, `on[c]`, `end[c]`) instead of
  `(x, y)` everywhere. Faster to copy and index, but you need the
  `cells` / `between` tables to get back to coordinates. src's `(x, y)` is
  easier to debug: you can print the grid.
- **`sum(...)` comprehension in `print_time`.** Same thing as the loop. The
  loop is just as readable.

### Where src is clearer

src works in the statement's own terms: shapes on tiles. Its part 2 reuses
part 1's `fix_grid` and `candidates` unchanged and adds three plain
functions. You can print the grid at any point and see exactly what the
search believes. The edge model needs id tables, end pointers, an exception
type and a state object before it does anything. For a reader, src's version
is the one to learn the problem from.

### Bugs or complexity differences

No bugs: both implementations pass every test and agree on the real input.
The difference is complexity per step. src re-deduces and re-floods the
whole board after every guess: O(N) each, about 1,600 times. `AI_src`
touches only what a change affects, and its stronger rules mean there are
no guesses to make.

## 7. If I were writing this in Rust

Shapes are natural bitmasks: one bit per side, and a shape is the OR of its
two sides. "Does `F` reach down?" becomes `mask & D != 0`, the same test as
checking a flag in a status register:

```rust
const U: u8 = 1;
const D: u8 = 2;
const L: u8 = 4;
const R: u8 = 8;
const SHAPES: [(u8, u8); 6] = [
    (b'|', U | D), (b'-', L | R), (b'F', D | R),
    (b'7', D | L), (b'L', U | R), (b'J', U | L),
];
// (side, dx, dy, the side facing it)
const SIDES: [(u8, i32, i32, u8); 4] = [(U, 0, -1, D), (D, 0, 1, U), (L, -1, 0, R), (R, 1, 0, L)];

type Grid = Vec<Vec<u8>>;

fn reaches(ch: u8) -> u8 {
    SHAPES.iter().find(|&&(c, _)| c == ch).map_or(0, |&(_, m)| m) // '.', '#' reach nothing
}

fn shape_fits(g: &Grid, x: i32, y: i32, mask: u8) -> bool {
    SIDES.iter().all(|&(side, dx, dy, back)| {
        let n = tile(g, x + dx, y + dy);
        let reaches_back = reaches(n) & back != 0;
        if mask & side != 0 { n == b'.' || reaches_back } else { !reaches_back }
    })
}

fn solve_board(g: &Grid) -> Option<Grid> {
    let g = fix_grid(g);
    if has_closed_subloop(&g) { return None; }
    let mut best: Option<(usize, usize, Vec<u8>)> = None;
    for y in 0..g.len() {
        for x in 0..g[0].len() {
            if g[y][x] != b'.' { continue; }
            let options = candidates(&g, x as i32, y as i32);
            if options.is_empty() { return None; } // dead end
            if best.as_ref().map_or(true, |b| options.len() < b.2.len()) {
                best = Some((x, y, options));
            }
        }
    }
    let Some((x, y, options)) = best else {
        return Some(g); // no '.' left, no closed sub-loop: one loop
    };
    options.into_iter().find_map(|shape| {
        let mut trial = g.clone();
        trial[y][x] = shape;
        solve_board(&trial)
    })
}
```

`tile`, `candidates`, `fix_grid` and `has_closed_subloop` are direct
translations. A full port with them compiled on rustc 1.99, gave 662985 and
2663193 on the statement's examples, and solved the real input in **1.0 s**
(one run, `-O`). That's the same algorithm, about 48× faster than Python.

Notes for the Python reader:

- **`Option<Grid>` is src's `grid` or `None`**, but the compiler makes every
  caller deal with the `None`. `find_map` is the "try each shape, return the
  first success" loop in one call.
- **`let ... else`** is the "no `.` left" check: if there was no best tile,
  return the finished board.
- **Bytes, not chars.** The board is ASCII, so `Vec<Vec<u8>>` with `b'F'`
  literals indexes in O(1).
- **`i32` for coordinates** so `x - 1` at the left edge is −1, which `tile`
  maps to `#`. With `usize` that subtraction would panic in debug builds.
- **Recursion depth** isn't limited the way Python's is, but each frame
  holds a cloned grid (about 20 KB here), so the clones are on the heap and
  the stack stays small.
- The final `is_single_loop` is dropped. Every placed shape agreed with its
  neighbours when placed, and so did every shape placed after it next to
  it, so with no `.` left every tile has two returned connections. That
  makes a set of loops, and "no closed group smaller than the board" says
  there is only one.

## 8. Possible optimization

Section 6 measures where the big win is: decide edges, and reject a
sub-loop the moment it would form. Smaller steps that keep src's tile model
(not implemented or measured here):

- **Only re-check what changed.** After a guess, run deduction from the
  guessed tile's neighbours (a work queue, as in `AI_src`'s part 1) instead
  of sweeping 19,600 tiles. Run `has_closed_subloop` only on the group
  containing the guessed tile, since no other group changed.
- **Act on shared facts.** If every candidate at a tile reaches down, the
  tile below can be told so even before the tile itself is decided. That is
  most of what the edge model does, expressed on tiles.
