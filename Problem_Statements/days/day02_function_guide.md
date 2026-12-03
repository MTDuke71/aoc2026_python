# Day 02 Function Guide — Fulminating Farmland

Source: [`src/day02.py`](../../src/day02.py) ·
Comparison: [`AI_src/day02.py`](../../AI_src/day02.py) ·
Tests: [`tests/test_day02.py`](../../tests/test_day02.py) ·
Statement: [`day02.md`](day02.md)

Answers (accepted): **3926** / **6259**.

## 1. The problem

A robot walks along an endless strip of waypoints. The strip repeats six
colors in a fixed order, and the robot starts on the first red:

```text
roygbvroygbvroygbv...
^ start
```

The program (the input) is a string of color letters. Each letter means
"move forward to the **next** waypoint of this color." The next one is always
1 to 6 steps ahead, never 0. Asking for the color you are standing on means a
full lap of 6.

- **Part 1:** run the program as written and add up the distances.
- **Part 2:** you may reorder the letters. Before each move, use the
  remaining letter that goes the furthest. Add up the distances.

The statement's part 1 example, `obbvb`, from red:

```text
from  to  distance
r     o   1
o     b   3
b     b   6   (same color: a full lap)
b     v   1
v     b   5
                  total 16
```

The real input is one line of 1,044 letters. It uses only five colors.
**There is no `b` in it at all:**

```text
r: 293   y: 276   v: 204   o: 137   g: 134   b: 0
```

If the letters were random, the chance of no `b` in 1,044 of them would be
about (5/6)^1044 ≈ 10⁻⁸³. So the gap is deliberate. It only matters for part 2
(§3), and it is why some part 2 bugs pass the real input but fail the
examples.

## 2. Representation

`parse_input` returns `list[str]`: the non-blank lines, unchanged. For this
input that is a one-element list holding the whole program.

Colors become numbers through a dict, `color = {'r': 0, 'o': 1, ..., 'v': 5}`,
numbered in strip order.

The step distance is a 6×6 table, `distance[from][to]`:

```text
         to:  r  o  y  g  b  v
from r      [ 6  1  2  3  4  5 ]
from o      [ 5  6  1  2  3  4 ]
from y      [ 4  5  6  1  2  3 ]
...
```

Each row is the one above it rotated right by one, and the diagonal is all 6
(same color, full lap). All 36 entries were checked against a walk along the
real strip.

Part 2 doesn't use the table. It only needs how many times each color
appears.

`splitlines()` removes a trailing `\r`, so a Windows-downloaded file parses
cleanly. `test_crlf_input` pins that.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

`splitlines()`, then drop blank lines.

### `part1(parsed) -> int`

A straight simulation, with the table standing in for the strip:

```text
start = color['r']                         # 0
for each char in the program:
    total += distance[start][color[char]]
    start = color[char]
```

For `obbvb`: `distance[0][1]=1`, `[1][4]=3`, `[4][4]=6`, `[4][5]=1`,
`[5][4]=5`, total 16.

`start` is the robot's current color as a number. Each step reads one table
entry, the same as indexing a 2-D lookup array in C.

### `part2(parsed) -> int`

Two steps: count each color, then add up the distances from the counts with
a closed-form rule.

**Count.** The same `if not in: = 0; += 1` dict loop as day 1.

**Why counts are enough.** Follow the "furthest move" rule from red:

- Standing on a color, another of the **same** color is 6 away, the furthest
  move there is. So the rule uses up every copy of the current color before
  it moves on.
- With the current color used up, the next best is 5: the color **just
  behind** it on the strip. Behind red is violet, behind violet is blue, and
  so on.

So the rearranged program is always all the `r`s, then all the `v`s, then
`b`, `g`, `y`, `o`. You worked that order out yourself before writing any
code. A color with a count of zero is skipped.

That fixed order isn't stated anywhere in the puzzle, so the tests pin it:
`test_part2_matches_the_statement_rule_on_random_programs` checks 2,000
random programs against a literal move-by-move version of the rule, and
`..._on_real_input` checks the real input.

**Scoring a color block.** Inside a block every move is 6. Only the move
**into** the block can be shorter: it's 6 minus how many colors back the
block starts. That's your `skip`:

```text
ans += count * 6 - skip
```

- `skip` starts at 0. The robot stands on red, so the first `r` is a full 6.
- After a present color, `skip = 1`: the next color, one back, is 5 away.
- A missing color adds 1 to `skip`: the next jump goes one color further
  back, so it's one shorter.

Trace for the statement's `rybryb` (r 2, b 2, y 2):

```text
color  count  skip  adds              skip after
r      2      0     2*6 - 0 = 12      1
v      0      1     -                 2
b      2      2     2*6 - 2 = 10      1
g      0      1     -                 2
y      2      2     2*6 - 2 = 10      1
o      0      1     -                 2
                    total 32
```

That matches the statement's `rrbbyy` → 32.

**The bug fixed along the way.** The first version charged 1 for **every**
missing color (`else: ans += -1`), with no carried-over `skip`. That is wrong
in two places:

- **Missing colors after the last used color.** There is nothing left to jump
  to, so they cost nothing. `rybryb` lacks `o` at the end, and the old code
  came out at 31.
- **No red at all.** The robot still starts on red, so the move into the
  first present color is shortened once, not twice. With `vvv` the right
  answer is 5 + 6 + 6 = 17. The old code charged 1 for the missing `r`, 1
  for entering `v` (18 − 2 = 16), then 1 each for the trailing `b`, `g`,
  `y`, `o`, ending at 12.

The real input's only missing color is `b`, in the middle of the order with
present colors after it. That's the one case the old rule got right, so it
gave the accepted 6259 anyway. `test_part2_missing_colors` pins the cases
that caught it.

### Small things in the file

- The module docstring still says "Not solved yet".
- `part1` reads only `parsed[0]`, while `part2` loops over every line. The
  input is one line, so it makes no difference. With a two-line input
  `"ro\ny"`, `part1` ignores the `y` (gives 7, where `"roy"` gives 8) but
  `part2` counts it.
- In `part2` the `o` block's `skip = 1` and `else: skip += 1` are never read
  afterwards. Keeping them makes all six blocks identical, which is a fair
  reason to leave them.
- `ruff check` is clean. `ruff format` would change 41 lines, mostly quote
  style and spacing in the table. Cosmetic only. I haven't touched the file.

## 4. Why it is correct

**Part 1** walks the program step by step. The only thing to trust is the
table, and every entry equals the walk along the real strip (checked for all
36 pairs).

**Part 2** rests on two facts.

1. *The rule uses up a color before leaving it.* A same-color move is 6, the
   maximum, so while any copy of the current color is left, nothing beats it.
2. *Once a color is used up, it never comes back.* So the robot visits each
   present color exactly once, as one block. The order is fixed by fact 1 and
   by "next best is one color back": r, v, b, g, y, o.

Ties never come up. From any color, the six possible distances 1 to 6 belong
to six different colors, so "the furthest remaining instruction" always
names exactly one color.

Given the block order, the total is a sum per block: (count − 1) moves of 6,
plus one entry move of 6 − skip. That's `count * 6 - skip`. The randomized
test checks the whole argument against a literal simulation of the rule.

## 5. Complexity

Let N = program length (1,044).

- Part 1: N table lookups, O(N).
- Part 2: O(N) to count, then 6 constant-time steps. No sorting, and the
  rearranged program is never built.

`bench.py 2`, best of 5 on the real input, in ms. These numbers held steady
over three back-to-back runs:

| phase | src | ai |
| --- | ---: | ---: |
| parse | 0.001 | <0.001 |
| part 1 | 0.056 | 0.104 |
| part 2 | 0.046 | 0.123 |
| total | 0.102 | 0.228 |

Your version is about twice as fast in both parts. §6 explains why.

## 6. Comparison with `AI_src/day02.py`

Same answers. The tests run every check against both.

| | `src` | `AI_src` |
| --- | --- | --- |
| parse | non-blank lines | `"".join(raw.split())`: one string |
| step distance | 6×6 table, `distance[a][b]` | `step(a, b) = (POS[b] - POS[a] - 1) % 6 + 1` |
| part 1 | `for` loop, carrying `start` | `sum(step(a, b) for a, b in pairwise("r" + program))` |
| part 2 | dict tally, then six `if`/`else` blocks | `Counter`, rebuild the rearranged string, run part 1 on it |

**Part 1: your loop beats the generator.** Measured variants of part 1 on the
real input:

| part 1 | ms |
| --- | ---: |
| `src` loop with the table | 0.053 |
| `pairwise`, dict keyed by color pair | 0.059 |
| `pairwise`, your table | 0.071 |
| `pairwise`, modular arithmetic inline | 0.085 |
| `pairwise` + `step()` function (AI_src) | 0.104 |

Two things cost the AI version time. One is the extra Python function call
per step: about 0.02 ms here. The other is computing the distance where you
look it up. Your table is a precomputed answer, the same trade as a lookup
ROM in hardware. What `step()` buys is that the rule is written down once, in
one line, where the table has 36 numbers that could hide a typo.

`pairwise` itself is a fine way to say "consecutive pairs" and is clearer
than carrying `start` by hand. It just isn't faster.

**Part 2: your closed form is the better algorithm.** The AI version builds
the 1,044-letter rearranged program and walks it with part 1, which is
another O(N) pass with Python work per letter. Your version needs only the
six counts plus six additions. That is the main reason for 0.046 vs 0.123 ms.

What the AI version buys is that it can't get the scoring wrong. It reuses
part 1, which already passes its tests, so the `skip` bug (§3) couldn't
happen. The trade is a little speed for one less piece of arithmetic to get
right. Your version is still both shorter and faster where it counts.

**Counting.** Measured on the real input:

| tally | ms |
| --- | ---: |
| your dict loop | 0.048 |
| `Counter(program)` | 0.018 |
| `program.count(c)` for each of the 6 colors | 0.003 |

With only six possible keys, six `str.count` calls (each one a C scan of the
string) are 16× faster than the dict loop. This is nearly all of your part 2
time: the six `if` blocks cost almost nothing.

**Where your version reads just as well:** the six `if`/`else` blocks make the
order r, v, b, g, y, o visible on the page. A loop over `"rvbgyo"` would be
shorter, but the unrolled form is easy to check against the trace in §3.

## 7. If I were writing this in Rust

Map letters to strip positions with a `match`, then both parts are plain
loops:

```rust
fn pos(c: u8) -> usize {
    match c {
        b'r' => 0, b'o' => 1, b'y' => 2, b'g' => 3, b'b' => 4, b'v' => 5,
        _ => panic!("bad color {}", c as char),
    }
}

fn step(here: usize, to: usize) -> u64 {
    ((to + 6 - here - 1) % 6 + 1) as u64
}

let program: Vec<usize> = raw.bytes()
    .filter(|b| !b.is_ascii_whitespace())
    .map(pos)
    .collect();

// part 1
let mut here = 0;
let mut part1 = 0;
for &c in &program {
    part1 += step(here, c);
    here = c;
}

// part 2
let mut counts = [0u64; 6];
for &c in &program {
    counts[c] += 1;
}
let mut part2 = 0;
let mut skip = 0;
for c in [0, 5, 4, 3, 2, 1] {          // r v b g y o
    if counts[c] > 0 {
        part2 += counts[c] * 6 - skip;
        skip = 1;
    } else {
        skip += 1;
    }
}
```

Compiled with `rustc -O` and run on the real input:
`part1=3926 part2=6259`, matching Python.

Points the port brings out:

- **The `+ 6` in `step` matters.** With unsigned `usize`, `to - here - 1`
  would underflow whenever `to <= here`, which panics in a debug build and
  wraps in release. Adding 6 first keeps it non-negative. Python's `%`
  returns a non-negative result for a positive divisor, so the AI version
  doesn't need that: `-2 % 6` is 4 in Python. C's `%` truncates toward
  zero, so `-2 % 6` is −2 in C (checked with gcc), and C needs the same
  `+ 6` as Rust.
- **`counts` is a `[u64; 6]` array indexed by color,** not a hash map: six
  dense keys known in advance. That's the embedded choice, and the one the
  Python `str.count` numbers point towards too.
- `filter(|b| !b.is_ascii_whitespace())` drops `\n` and `\r` together, so
  CRLF needs no special handling.
- The match's `panic!` makes a bad letter fail loudly. In Python, a bad
  letter raises `KeyError` in both versions.

## 8. Possible optimization

Part 1 could count pairs instead of walking. The distance depends only on
the pair (from, to), so you could count the 36 possible pairs with
`Counter(pairwise("r" + program))` and multiply each count by its table
entry. Measured on the real input: 0.048 ms against your loop's 0.052, so
almost nothing, because building the pairs is still a Python-level pass over
the string. At 0.1 ms for the whole day, there's nothing here worth changing.
