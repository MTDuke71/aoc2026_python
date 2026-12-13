# Day 12 Function Guide — Unfathomable Workshop

Source: [`src/day12.py`](../../src/day12.py) ·
Comparison: [`AI_src/day12.py`](../../AI_src/day12.py) ·
Tests: [`tests/test_day12.py`](../../tests/test_day12.py) ·
Statement: [`day12.md`](day12.md)

Answer (accepted): **934258837295946**. Day 12 has no part 2 puzzle: the
last star is for delivering the supplies, and `part2` returns
`"Merry Christmas"`.

> **Where this solution came from.** Matt adapted this day's solution from a
> Reddit post, as on day 8. Claude added one line to `parse_input` (turning
> `\r\n` into `\n`) at his request, so the CRLF test passes.

## 1. The problem

The input describes 36 **rooms**, each with a single-character name
(case-sensitive). Every room has two 19×19 diagrams:

- a **recursive** grid of room names, and
- a **mundane** layout of walls `#` and floor `.`, with one opening in
  the middle of each outer wall.

Start with room `T`'s recursive grid. **Expand** it eight times: every name
becomes that room's own recursive grid. Then replace every name with its
mundane layout. The answer is the fewest up/down/left/right steps from any
floor cell in the leftmost column to any floor cell in the rightmost column.

The final map is 19¹⁰ = 6,131,066,257,801 cells on a side, so it can never
be drawn. The statement's example uses 5×5 rooms: 40 steps on the map with
no expansion (25 cells wide), and 19472200 after eight expansions
(9,765,625 wide).

## 2. Representation: a room is four doors

Seen from outside, a room is only its four doors. Everything inside it can
be summed up in a 4×4 table: the fewest steps from each door to each other
door, or "no route". Here is the example's room `T` as a mundane room:

```text
##.##        to:  up  right  down  left
##..#   from up    0    4     6     8
..#..       right  4    0     4     6
#...#       down   6    4     0     4
##.##       left   8    6     4     0
```

A room expanded once is a 19×19 grid of mundane rooms, but it still has
just four doors (the middle of each edge, as a later section explains), so
it gets a 4×4 table too. Do that once per level, and nine levels later only
`T`'s table remains to read.

`parse_input` returns `{name: (layout, floor)}`. `layout` maps a complex
coordinate `c + r*1j` to the room name at that cell of the recursive grid.
`floor` is the set of open cells in the mundane diagram. Complex numbers
make a step a single addition: `MOVES = [-1j, 1, 1j, -1]` are up, right,
down, left, and the opposite of side `s` is `(s + 2) % 4`.

## 3. Function walkthrough

### `parse_input(raw)`

It turns `\r\n` into `\n`, splits on blank lines and strips each block,
then takes the blocks three at a time: header, recursive grid, mundane
layout. Rooms are separated by two blank lines, but stripping makes the
extra one harmless. It walks both grids together with `zip`, so a cell's
name and its floor share one coordinate.

### `part1(data)`, step 1: the mundane tables

`doors` holds the four midpoints in side order: `half*(1+1j) + half*move`
is the centre plus half a room in each direction. For every room and every
door, a breadth-first search over `floor` gives the distance to every cell.
Reading off the four doors gives one row of the table. `seen` is a
`defaultdict(lambda: math.inf)`, so a door that can't be reached reads as
`inf` without a special case.

### Step 2: the sources

`starts` lists five ways to enter a room: through each of its four doors,
or through *every* left-edge cell at once (`(r*1j, 3)` for each row). The
fifth is the multi-source start the final answer needs. It is computed for
every room at every level, but only `T`'s at the last level is used.

### Step 3: nine rounds of Dijkstra

Each round builds every room's table one level up from the tables one
level down. A state is `(cell of the recursive grid, side)`: "standing at
that sub-room's door on that side". From a state, there are two moves:

- **Across the sub-room:** to any of its doors, costing the sub-room's table
  entry. That includes back to the same door at cost 0, which section 6
  measures.
- **Through the door:** one step into the neighbouring cell, arriving at its
  opposite door, `(side + 2) % 4`.

The heap holds `(d, r, c, side)` with the coordinates split into real
numbers, because Python can't order complex numbers. For each source, the
new table row is the distance to each of the grid's four middle doors.
`crossing[name]` keeps the best right-edge exit from the left-edge sources.

There are nine rounds because `T`'s own grid is one level and the eight
expansions are eight more. After round 9, `crossing["T"]` is the answer.

## 4. Why it is correct, and the assumption it rests on

**Within the model it is ordinary shortest paths.** A route through a room
is a door-to-door route, and the tables hold the fewest steps for each
door pair. Dijkstra over door states with those costs gives the fewest
steps across the grid. Building level by level is valid because a room
can't tell whether its neighbour is mundane or expanded: only the doors
matter.

**But the code only lets expanded rooms meet at their middle doors.** On
the real map, two neighbouring expanded rooms share an edge with an opening
at *every* mundane room along it, 19ᴸ of them at level L. Likewise, every
row of the leftmost column has a door, not just the middle row of each
expanded room. The statement never says the off-centre openings don't
matter. On general inputs, they do.

Measured with throwaway code (not in the repo): 400 random schematics with
3×3 or 5×5 rooms, against a search of the whole map.

| depth            | cases | code agrees | code wrong                                    |
|------------------|------:|------------:|-----------------------------------------------|
| 0 (no expansion) | 193   | 193         | 0                                             |
| 1 expansion      | 188   | 115         | 73: 42 find no path at all, 31 find a longer one |

A model that allows only middle crossings and middle-row starts reproduced
the code's result in all 188 depth-1 cases, so that is exactly what the code
computes.

**Why the real input is safe.** Look at any grid's edge. Every room placed
there **off-centre** has an outward door that connects to none of its other
three doors: a dead end. The middle positions are always open.

- At the mundane level: 2,592 off-centre edge placements, all sealed; 144
  middle ones, all open.
- At every level from mundane to eight expansions, using the level tables:
  23,328 off-centre placements, none open.

So any off-centre opening leads into a pocket you can only leave the way you
came, and a shortest route never uses one. The same goes for off-centre
start cells. `test_real_input_edges_are_sealed_at_every_level` pins this.
The exact search confirms it where it can still run: it agrees with the code
on the real input after 0 and 1 expansions (1270 and 38944), and on the
example after 0–3 expansions (40, 222, 1168, 6006).

The statement's example is *not* sealed: 30 of its 64 off-centre edge
placements are open. It still gives the right answers at every depth
checked, which is why it couldn't reveal the problem.

The tests also check six small hand-made schematics whose answers can be
counted by hand, all of which pass.

## 5. Complexity

Let R be the number of rooms (36), k the grid side (19), and L the levels
(9). Each level runs one Dijkstra per room per source over k²·4 = 1,444
states, so the work is about R × 5 × L × k² log k², independent of the map's
6×10¹² width. That is 1,620 searches and 2,186,370 heap pops in all.

`bench.py`, best of 5, milliseconds:

| phase  | src      | ai      |
|--------|---------:|--------:|
| parse  | 2.772    | 0.301   |
| part 1 | 1128.173 | 471.071 |
| part 2 | 0.000    | 0.000   |
| total  | 1130.945 | 471.373 |

## 6. Comparison with `AI_src/day12.py`

### Same model, said out loud

`AI_src` uses the same level-by-level door tables, with the same
middle-door model. The difference is that it names the assumption. The
docstring states it, `edges_sealed` checks it, and the tests run that
check on the real input at every level. A future input that broke it would
fail a test, not quietly give a wrong answer.

A hard stop inside `part1` was tried and dropped: the statement's own
example isn't sealed, so it would refuse a valid input that it answers
correctly.

### Where the 2.4× comes from

Measured by counting heap pops:

| version                                       | searches | heap pops | ms    |
|-----------------------------------------------|---------:|----------:|------:|
| src                                           | 1,620    | 2,186,370 | 1,142 |
| src, without the cost-0 push to the same door | 1,620    | 1,526,076 | 893   |
| `AI_src`                                      | 1,153    | 1,073,996 | 472   |
| `AI_src`, without stopping early              | 1,153    | 1,087,137 | 477   |

- **The cost-0 push back to the same door** is about a third of src's pops.
  Each one is popped and immediately skipped as already settled. One
  `other != side` test saves about 250 ms.
- **Fewer searches:** src runs the left-edge search for every room at every
  level, and a ninth round of door tables nobody reads. `AI_src` runs only
  the four door searches for each level, then one left-edge search on `T`.
- **Stopping once every target is found** is worth about 1%. The targets are
  far apart, so a search settles most states anyway.
- The rest, about 0.58 against 0.44 µs per pop, is plain integer tuples
  rather than complex numbers and `defaultdict`.

An early draft of `AI_src` called the search once per *target*: 16
searches per room instead of 4, and 1.8 s. The bench caught it.

### Idioms, and what each buys

- **`None` for "no route"** rather than `math.inf`. Either works. `inf`
  lets the arithmetic carry on unchecked; `None` makes a missing route
  impossible to add to by accident.
- **A regex for each room** (`ROOM.findall`), with names and layouts kept as
  strings. It doesn't depend on the number of blank lines between rooms, so
  it is more robust than chunking blocks in threes.
- **`levels(parsed)`** returns every level's tables as a list, which is
  what lets a test check the sealing property level by level.

### Where src is just as good or clearer

Complex coordinates make the moves very short: `pos + MOVES[side]` and
`(side + 2) % 4` read cleanly. Computing the left-edge search for every
room is wasted work, but it means the last round needs no special case.

### Bugs or complexity differences

No bugs on the real input: the answer was accepted, and the sealing test
shows why the shortcut holds. On inputs the statement allows but this one
doesn't contain, both versions can give a wrong answer or none. Section 4
has the numbers.

## 7. If I were writing this in Rust

Matt's `part1`, ported, cost-0 pushes and all. Compiled with rustc 1.99
(`-O`), it gives 19472200 on the example and the accepted answer on the real
input in **138 ms** (best of 5) against 1,128 ms in Python:

```rust
struct Room { names: Vec<Vec<char>>, floor: Vec<Vec<bool>> }

fn parse(raw: &str) -> HashMap<char, Room> {
    let raw = raw.replace("\r\n", "\n");
    let blocks: Vec<&str> = raw.split("\n\n").map(str::trim).collect();
    blocks.chunks(3).map(|b| {
        let name = b[0].split('"').nth(1).unwrap().chars().next().unwrap();
        let names = b[1].lines().map(|l| l.chars().collect()).collect();
        let floor = b[2].lines().map(|l| l.chars().map(|ch| ch == '.').collect()).collect();
        (name, Room { names, floor })
    }).collect()
}

fn part1(rooms: &HashMap<char, Room>) -> u64 {
    let size = rooms[&'T'].names.len() as i64;
    let half = size / 2;
    let doors: Vec<(i64, i64)> = MOVES.iter().map(|&(dr, dc)| (half + half * dr, half + half * dc)).collect();

    // Level 0: BFS from every door to every other door inside each mundane room.
    let mut tables: HashMap<char, Vec<Vec<u64>>> = HashMap::new();
    for (&name, room) in rooms {
        let rows = doors.iter().map(|&door| {
            let mut seen = HashMap::from([(door, 0u64)]);
            let mut queue = VecDeque::from([door]);
            while let Some((r, c)) = queue.pop_front() {
                for (dr, dc) in MOVES {
                    let nxt = (r + dr, c + dc);
                    let open = nxt.0 >= 0 && nxt.1 >= 0 && nxt.0 < size && nxt.1 < size
                        && room.floor[nxt.0 as usize][nxt.1 as usize];
                    if open && !seen.contains_key(&nxt) {
                        seen.insert(nxt, seen[&(r, c)] + 1);
                        queue.push_back(nxt);
                    }
                }
            }
            doors.iter().map(|d| *seen.get(d).unwrap_or(&INF)).collect()
        }).collect();
        tables.insert(name, rows);
    }

    // Four single-door sources, plus every left-edge door at once.
    let mut starts: Vec<Vec<((i64, i64), usize)>> = (0..4).map(|s| vec![(doors[s], s)]).collect();
    starts.push((0..size).map(|r| ((r, 0), 3)).collect());

    let mut crossing = HashMap::new();
    for _ in 0..9 {
        let mut expanded: HashMap<char, Vec<Vec<u64>>> = HashMap::new();
        for (&name, room) in rooms {
            for sources in &starts {
                let mut dist: HashMap<((i64, i64), usize), u64> = HashMap::new();
                let mut heap: BinaryHeap<Reverse<(u64, i64, i64, usize)>> =
                    sources.iter().map(|&((r, c), s)| Reverse((0, r, c, s))).collect();
                while let Some(Reverse((d, r, c, side))) = heap.pop() {
                    if dist.contains_key(&((r, c), side)) { continue; }
                    dist.insert(((r, c), side), d);
                    let sub = room.names[r as usize][c as usize];
                    for (other, &step) in tables[&sub][side].iter().enumerate() {
                        if step < INF { heap.push(Reverse((d + step, r, c, other))); }
                    }
                    let (nr, nc) = (r + MOVES[side].0, c + MOVES[side].1);
                    if nr >= 0 && nc >= 0 && nr < size && nc < size {
                        heap.push(Reverse((d + 1, nr, nc, (side + 2) % 4)));
                    }
                }
                let row = (0..4).map(|s| *dist.get(&(doors[s], s)).unwrap_or(&INF)).collect();
                expanded.entry(name).or_default().push(row);
                // The last sources are the left edge: keep the cheapest exit on the right.
                let right = (0..size).filter_map(|r| dist.get(&((r, size - 1), 1))).min();
                crossing.insert(name, *right.unwrap_or(&INF));
            }
        }
        tables = expanded;
    }
    crossing[&'T']
}
```

Notes for the Python reader:

- **No complex numbers in std.** Coordinates are `(i64, i64)` and `MOVES`
  are row/column pairs. Python's `c + r*1j` trick has no direct equivalent
  without a crate.
- **`u64::MAX` as infinity** is safe here only because `step < INF` is
  checked before anything is added to it. Python's `math.inf + 1` is still
  `inf`; `u64::MAX + 1` panics in debug builds and wraps in release.
- **`BinaryHeap` is a max-heap**, so entries are wrapped in `Reverse`.
  Tuples order field by field in both languages.
- **`chunks(3)`** is `range(0, len(blocks), 3)` plus the slice.

## 8. Possible optimization

Not implemented or measured here:

- **Use symmetry.** Door distances are symmetric (a → b equals b → a), so
  three searches per room per level would do instead of four.
- **Skip unused rooms.** Only rooms that appear in some grid reachable from
  `T` need tables. On this input that is likely all 36, so it would mostly
  help on other inputs.
