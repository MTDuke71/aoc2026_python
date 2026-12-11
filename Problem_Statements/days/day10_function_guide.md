# Day 10 Function Guide — Icy Expanse

Source: [`src/day10.py`](../../src/day10.py) ·
Comparison: [`AI_src/day10.py`](../../AI_src/day10.py) ·
Tests: [`tests/test_day10.py`](../../tests/test_day10.py) ·
Statement: [`day10.md`](day10.md)

Answers (accepted): **35693199360** / **881654400**.

> **How it was written.** Both parts are Matt's. Part 1 was solved with no
> hints. For part 2 he asked for one hint, level 1 ("search the joint state,
> but steer toward states that look nearly finished"), and wrote the A*
> from there.

## 1. The problem

The input is several **regions**, separated by blank lines. Each region is a
grid of paths `.`, walls `#` (crystals), robots `@` and shelters `S`. The goal
is to get every robot into its own shelter. Each part's answer is the product,
over regions, of the fewest instructions needed.

- **Part 1:** each instruction moves **one** robot one step.
- **Part 2:** **broadcast**: each instruction (U, D, L, R) goes to **every**
  robot in the region. A robot that can't move that way stays put, and a
  robot already in its shelter leaves it if the move is open.

On the statement's first region, part 1 is 8 + 8 + 12 = 28: each robot walks
its own route. Part 2 is 21: one sequence of 21 instructions that leaves all
three robots in shelters at the same moment.

## 2. Representation, and the layout the input guarantees

The statement doesn't promise it, but every region in the input and in the
examples has the same shape:

```text
###################
#@#...#@....#@....#     a solid outer wall, and inside it
#.#.#.#.###.#.#####     each robot walled into its own area
#...#.#.#.#.#.#...#     with exactly one shelter
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################
```

| region | robots | tiles per area |
|-------:|-------:|---------------:|
| 1      | 4      | 31             |
| 2      | 12     | 17             |
| 3      | 5      | 31             |
| 4      | 3      | 127            |
| 5      | 2      | 1,151          |

Two consequences matter:

- **Robots never meet,** so the statement's "two robots may not share a
  tile" never comes up, and nobody has to decide what a broadcast does
  when two robots collide.
- **Each robot's nearest shelter is its own shelter,** so there is no
  assignment problem.

`test_real_input_has_the_walled_layout` pins this on the real input, so an
input that broke it would fail loudly. (Matt's part 1 sends each robot to
its nearest shelter. Early tests with two robots in one corridor showed that
undercounts on such boards. Those boards were then dropped as outside the
input's layout. See section 6.)

`parse_input` returns a list of regions, each a list of row strings. It splits
on blank lines by hand, so a CRLF blank line (`"\r"`) still counts as blank
(`line.strip()`).

## 3. Function walkthrough

### `bfs(grid, start)` and `solve_region(region)`: part 1

`bfs` is a textbook breadth-first search from one robot. It returns the step
count at the first `S` it pops. `solve_region` sums that over every `@`, and
`part1` multiplies the region sums.

Because the robots are walled apart, part 1 really is that simple: the
robots' moves don't interact, so the fewest instructions is the sum of each
robot's own shortest path.

### `solvep2(region)`: part 2

Takes one region as a single string. The steps:

**1. Number the open tiles.** `positions` maps `(r, c)` to an index 0…n−1.
Every later step works on these small integers.

**2. Precompute the moves.** `moves[k][i]` is where instruction k takes a
robot standing on tile i. That's the neighbour if it's open, else `i` itself
(blocked, so it stays):

```python
moves = tuple(
    tuple(positions.get((r + dr, c + dc), i) for (r, c), i in positions.items())
    for dr, dc in directions
)
```

`positions.get(..., i)` does both jobs at once: a wall isn't in `positions`,
so the lookup falls back to "stay on `i`". After this, applying an
instruction to the whole state is one tuple comprehension:
`tuple(move[p] for p in state)`.

**3. Distance to a shelter.** A breadth-first search starting from *all*
shelters at once gives `distance[i]`, the fewest steps from tile i to the
nearest shelter. It searches outward from the shelters along the forward
moves, which gives distances *to* the shelters because grid steps are
reversible: if U takes you from p to q, D takes you from q back to p.

**4. The lower bound.** `heuristic(state) = max(distance[p] for p in state)`.
One instruction moves each robot at most one step, so a robot 12 steps from
its shelter needs at least 12 more instructions, whatever else happens. The
farthest robot sets the bound.

**5. A\*.** The heap holds `(f, h, g, state)` with f = g + h. Popping the
smallest f explores states whose "steps so far + at least this many more" is
lowest. Some details:

- `if g != best[state]: continue` skips stale heap entries. A state can be
  pushed again with a better g, and only the best copy counts.
- `if h == 0: return g`: h is 0 only when every robot is on a shelter. With a
  consistent bound (below), the first time that state is popped, g is the
  minimum.
- `if successor == state: continue` drops instructions that move nobody.
- **The tie-break is `h`.** On equal f, the state closer to finishing pops
  first. Section 6 measures what that's worth.

### `part2(parsed)`

Joins each region's rows back into a string for `solvep2` and multiplies
the results.

## 4. Why it is correct

**Part 1.** Robots never interact (walled apart), so any order of single-robot
moves works, and the total is the sum of independent shortest paths. BFS gives
each of those exactly.

**Part 2.** The state is the tuple of all robot tiles. An instruction is a
function from state to state, and the answer is the shortest path from the
start state to any all-sheltered state. A* returns the shortest path when the
bound is:

- **Admissible**, never above the true remaining cost. Shown above: each
  instruction moves each robot at most one step.
- **Consistent**: one instruction lowers the bound by at most 1. Each
  robot's distance changes by at most 1, so their maximum does too.

With a consistent bound, each state's g is final the first time it is popped,
so `best` plus the stale-entry skip is enough, and no state is reopened.

The tests check the result against a brute-force breadth-first search over
every joint state. That search reproduces the statement's 21 / 16 / 34, and
the statement's three instruction sequences replay to all-sheltered. Six
hand-made regions add cases where a robot waits against a wall, robots needing
different axes, and a loop. With a single robot, part 2 must equal part 1.

## 5. Complexity

Let n be the tiles in one robot's area and k the number of robots. The joint
state space is up to nᵏ: 17¹² ≈ 5.8×10¹⁴ in region 2. What A* actually
explores is far smaller. Measured (heap pops, and best-of-3 ms for that
region alone):

| region | robots × tiles | answer | src pops | src ms |
|-------:|---------------:|-------:|---------:|-------:|
| 1      | 4 × 31         | 30     | 4,289    | 14.2   |
| 2      | 12 × 17        | 23     | 19,228   | 110.7  |
| 3      | 5 × 31         | 33     | 31,041   | 114.8  |
| 4      | 3 × 127        | 64     | 38,718   | 107.9  |
| 5      | 2 × 1,151      | 605    | 172,190  | 447.2  |

Region 5 is over half the time. It has only two robots, but the path is long
(605) and each area is big.

**What plain search would cost** (measured with throwaway code, not in the
repo): breadth-first search over the joint state takes 2.6 s on region 1 and
hadn't finished region 2 after about 8 minutes. Intersecting the robots as
automata and minimising after each step didn't help either. On region 2 the
minimised product grew 277 → 4,392 → 56,642 → 759,728 → 9,623,106 states
and never shrank. The lower bound is what makes this tractable.

`bench.py`, best of 5, milliseconds:

| phase  | src     | ai      |
|--------|--------:|--------:|
| parse  | 0.008   | 4.265   |
| part 1 | 1.768   | 0.002   |
| part 2 | 788.320 | 608.694 |
| total  | 790.097 | 612.961 |

`AI_src` does the per-robot work (tile numbering, moves, distances) in
`parse_input`, so its parse is slower and its part 1 is just a sum.

## 6. Comparison with `AI_src/day10.py`

### Same algorithm, stronger lower bound

`AI_src` also runs A* with the "farthest robot" bound. It adds exact
distances for **pairs** of robots. For two robots, the pair state space is
small enough (n₁ × n₂ tiles) to search completely, backwards from "both
sheltered", giving the true number of broadcasts each pair needs. The bound
is then the largest of all the single and pair values. It's still
admissible, because the whole group needs at least as many instructions as
any pair within it.

What it buys at the start state:

| region | single bound | with pairs | answer |
|-------:|-------------:|-----------:|-------:|
| 1      | 16           | 23         | 30     |
| 2      | 8            | 18         | 23     |
| 3      | 20           | 26         | 33     |
| 4      | 40           | 54         | 64     |
| 5      | 548          | 548        | 605    |

and in work (heap pops / ms per region):

| region | src             | `AI_src`        | `AI_src`, pairs off |
|-------:|----------------:|----------------:|--------------------:|
| 1      | 4,289 / 14.2    | 187 / 7.3       | 4,292 / 16.9        |
| 2      | 19,228 / 110.7  | 67 / 21.7       | 19,235 / 150.3      |
| 3      | 31,041 / 114.8  | 1,030 / 18.4    | 31,046 / 133.2      |
| 4      | 38,718 / 107.9  | 2,661 / 72.9    | 38,724 / 123.9      |
| 5      | 172,190 / 447.2 | 172,203 / 502.2 | 172,203 / 502.9     |

Pairs cut the search by 14–290× in regions 1–4. Region 5 gets nothing: its
one pair has 1,151² ≈ 1.3 M states, above `PAIR_LIMIT` (40,000). An earlier
throwaway version that built it anyway took 4.8 s on region 5. Region 5
dominates the total, so the overall gain is only 790 → 613 ms.

### Matt's tie-break is worth having

Matt's heap entry is `(f, h, g, state)`, so on equal f the state with the
smaller remaining bound pops first. The first `AI_src` draft used
`(f, g, state)` instead, which prefers the *shallower* state on ties. On
region 2, without pairs, that took 39,059 pops; switching to deepest-first
dropped it to 19,235, the same as Matt's 19,228. On region 3: 49,249 →
31,046. When many states share the minimum f, as here, the tie-break decides
how much of that flat layer gets explored before the goal.

### Idioms, and what each buys

- **A `Robot` dataclass per area** with local tile ids. src numbers every
  open tile in the region with one shared table. That's simpler, and it
  works because robots never share tiles. Local ids keep each robot's tables
  small, which is what makes the pair tables possible (17 × 17 rather than
  204 × 204).
- **One generic `bfs_back(move, goals)`** serves both the single-robot
  distances and the pair tables, since both are "search backwards from the
  goal states over a transition table".
- **`combinations(range(k), 2)`** lists the pairs. A double loop would do the
  same.
- **Goal test `f == g`.** The bound is 0 only when every robot is sheltered.
  src's `h == 0` is the same test, and clearer.

### Where src is clearer

src's `solvep2` is one function: number tiles, precompute moves, compute
distances, run A*. Every step is right there. It leans on the walled layout
only in that it never checks for two robots meeting or sharing a shelter,
while the shared tile numbering and multi-source distances work for any
region. `AI_src` spreads the same steps over `robot_at`, `bfs_back`,
`pair_table` and `broadcast`, and leans on the layout harder (one `Robot`
per area). It's faster per region where pairs fit, slower per pop on region
5 (502 ms against 447 ms for the same number of pops).

### Bugs or complexity differences

No bugs affect the answers: both pass all 177 tests and agree region by
region. Two things are worth knowing:

- **Part 1 relies on the layout.** The docstring says so, and the tests now
  pin the layout. On a board with two robots sharing one area, picking each
  robot's nearest shelter would undercount (3 instead of 4 on
  `######/#@@SS#/######`).
- **`parse_input`** handles CRLF and blank-line splitting correctly (the
  CRLF test passes).

## 7. If I were writing this in Rust

Matt's `solvep2`, ported. Compiled on rustc 1.99; run on the real input it
gives the same five region answers (30, 23, 33, 64, 605) and product,
**133 ms** (one run, `-O`) against 788 ms in Python:

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, VecDeque};

const STEPS: [(i32, i32); 4] = [(-1, 0), (1, 0), (0, -1), (0, 1)];

fn broadcast(rows: &[&[u8]]) -> u32 {
    // Number every open tile; moves[k][t] is where step k takes tile t.
    let mut id = HashMap::new();
    let mut tiles = Vec::new();
    for (r, row) in rows.iter().enumerate() {
        for (c, &ch) in row.iter().enumerate() {
            if ch != b'#' {
                id.insert((r as i32, c as i32), tiles.len() as u16);
                tiles.push((r as i32, c as i32, ch));
            }
        }
    }
    let moves: Vec<Vec<u16>> = STEPS.iter().map(|&(dr, dc)| {
        tiles.iter().enumerate()
            .map(|(t, &(r, c, _))| *id.get(&(r + dr, c + dc)).unwrap_or(&(t as u16)))
            .collect()
    }).collect();

    // Distance from every tile to the nearest shelter (multi-source BFS).
    let mut dist = vec![u32::MAX; tiles.len()];
    let mut queue = VecDeque::new();
    for (t, &(_, _, ch)) in tiles.iter().enumerate() {
        if ch == b'S' { dist[t] = 0; queue.push_back(t as u16); }
    }
    while let Some(p) = queue.pop_front() {
        for m in &moves {
            let q = m[p as usize] as usize;
            if dist[q] == u32::MAX { dist[q] = dist[p as usize] + 1; queue.push_back(q as u16); }
        }
    }
    let h = |s: &[u16]| s.iter().map(|&t| dist[t as usize]).max().unwrap();

    let start: Vec<u16> = (0..tiles.len()).filter(|&t| tiles[t].2 == b'@').map(|t| t as u16).collect();
    let mut best = HashMap::from([(start.clone(), 0u32)]);
    // Reverse turns Rust's max-heap into a min-heap: smallest (f, h) first, as in src.
    let mut heap = BinaryHeap::from([Reverse((h(&start), h(&start), 0u32, start))]);
    while let Some(Reverse((_, hs, g, state))) = heap.pop() {
        if best[&state] != g { continue; }
        if hs == 0 { return g; }
        for m in &moves {
            let next: Vec<u16> = state.iter().map(|&t| m[t as usize]).collect();
            if next == state || g + 1 >= *best.get(&next).unwrap_or(&u32::MAX) { continue; }
            best.insert(next.clone(), g + 1);
            let hn = h(&next);
            heap.push(Reverse((g + 1 + hn, hn, g + 1, next)));
        }
    }
    unreachable!("no sequence shelters every robot")
}
```

Notes for the Python reader:

- **`BinaryHeap` is a max-heap.** Wrapping entries in `Reverse` flips it to
  the min-heap Python's `heapq` gives you. Tuples compare field by field in
  both languages, so `(f, h, g, state)` breaks ties the same way.
- **`u16` tile ids:** region 5 has 2,302 open tiles, well under 65,535. A
  state is a `Vec<u16>`, 2 bytes per robot.
- **`unwrap_or(&(t as u16))`** is Python's `positions.get(..., i)`: a wall
  isn't in the map, so the robot stays.
- **6× rather than 50×.** Most of the time goes to hashing `Vec<u16>` keys
  with the default SipHash. A faster hasher, or packing the state into a
  `u64` (12 robots × 5 bits fits), would be the next step. Neither is
  measured here.

## 8. Possible optimization

Measured above: pair bounds help a lot where they fit (regions 1–4) and not
at all on region 5, which is most of the time. For region 5 (two robots), the
pair table *is* the exact answer, so the question is just how to search 1.3 M
pair states quickly. One idea, not implemented or measured here:

- **Pack the state into one integer** (tile id × n + tile id) so `best` is
  keyed by `int` rather than a tuple. In Python that mostly saves tuple
  building and hashing per successor.
