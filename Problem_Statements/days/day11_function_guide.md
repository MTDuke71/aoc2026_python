# Day 11 Function Guide — Sprawling Warehouse

Source: [`src/day11.py`](../../src/day11.py) ·
Comparison: [`AI_src/day11.py`](../../AI_src/day11.py) ·
Tests: [`tests/test_day11.py`](../../tests/test_day11.py) ·
Statement: [`day11.md`](day11.md)

Answers (accepted): **5477127** / **121508139197538**.

> **How it was written.** Part 1 needed no hints. For part 2 Matt first
> sampled starting values and worked out that the program must be linear far
> from 2026, then asked for one hint, level 1 ("nearby starting values mostly
> take the same path, so work with whole ranges of numbers").

## 1. The problem

The input is a program for a machine with one register, `acc`. Every line is
one of two instructions, optionally guarded by one comparison:

```text
acc = acc + X            acc = X - acc
... if acc < Y           ... if acc > Y
```

There are no jumps: each line runs (or is skipped) once, top to bottom. The
real input has 163 lines, 89 of them conditional, with numbers up to 14 digits.

- **Part 1:** start at 2026 and run the program.
- **Part 2:** count the starting values, over *all* integers, that **end** at
  2026.

### Why part 2 can't be brute force

One run takes about 38 µs. The program is linear at both ends: below
−24,290,159,005,189 and above 117,872,731,618,900 the result just moves by 1
per step and never hits 2026. That leaves a middle stretch of about 1.4×10¹⁴
starting values, roughly 170 years of runs. And 2026 is a *common* result:
the accepted answer is 85% of that stretch, so there is no short list of hits
to find.

## 2. Representation

A set of possible `acc` values is a **list of inclusive ranges** `(lo, hi)`,
sorted, with gaps between them. The accepted answer is 1.2×10¹⁴ numbers, held
in 122,880 ranges. The smallest covers 90 million numbers.

`parse_input` just returns the non-blank lines. Each part splits them into
words, and `len(parts)` says whether there is a condition.

## 3. Function walkthrough

### `part1(parsed)`

A direct interpreter. If the line has nine words it has a condition, and
`continue` skips the line when the condition fails (`acc >= treshold` is
"not `<`"). Then add or subtract.

### `part2(parsed)`: run it backwards

Start with the only acceptable final value, `[(2026, 2026)]`, and walk the
program from the last line to the first. At each line, replace the set of
good values *after* the line with the set of good values *before* it.

Here is the statement's example. Each row is the set before that line:

| line undone                        | `possible` before it                                |
|------------------------------------|-----------------------------------------------------|
| `acc = acc + -359`                 | 2385                                                |
| `acc = 4769 - acc if acc < 2385`   | 2384–2385                                           |
| `acc = acc + -1 if acc < 2384`     | 2384–2385                                           |
| `acc = 4765 - acc if acc < 2382`   | 2380–2381, 2384–2385                                |
| `acc = acc + 1 if acc > 2380`      | 2380, 2383–2384                                     |
| `acc = 4773 - acc if acc > 2385`   | 2380, 2383–2384, 2389–2390, 2393                    |
| …                                  | …                                                   |
| `acc = acc + 48 if acc < 460`      | 19 ranges, 40 numbers: the statement's list         |

Take the second row. To hold 2385 *after* `acc = 4769 - acc if acc < 2385`:

- **The line ran.** Then acc was 4769 − 2385 = 2384, and it only runs below
  2385. 2384 qualifies.
- **The line was skipped.** Then acc was already 2385, and it is only skipped
  at 2385 or above. 2385 qualifies.

So two starting values lead to one result. That is how the set grows.

In code, for each range `(a, b)`:

- `(pa, pb)` is the range before the instruction. For `acc + x` subtract x.
  For `x - acc` the ends swap: `(x - b, x - a)`.
- The first `if` keeps the part of that where the condition **allows** the
  line to run: `[lo_c, hi_c]`. Without a condition that is everything (±10²⁰).
- The other two `if`s keep the part of the *unchanged* range where the
  condition **skips** the line: `acc >= y` for `<`, `acc <= y` for `>`.

The answer is the sum of `hi - lo + 1`.

### `merge_ranges(ranges)`

Sorts, then glues a range to the previous one when they overlap or touch
(`a <= previous_end + 1`; the `+ 1` is what joins 2384 and 2385). It looks like
tidying up, but it is what makes part 2 finish. See section 5.

## 4. Why it is correct

**One line.** A value v before the line either satisfies the condition or it
doesn't, never both. If it does, the line maps it to `x + v` or `x - v`, and
both can be inverted exactly. If not, v is unchanged. The new set is exactly
the values whose one successor was in the old set.

**All lines.** Apply that from the last line to the first: the final set is
exactly the starting values that end at 2026.

**Nothing is counted twice.** The "ran" and "skipped" pieces lie on opposite
sides of the threshold, so they can't overlap. On the real input
`merge_ranges` never saw an overlap, only ranges that touch.

**±10²⁰ is far enough.** The lines' X values add up to 2.3×10¹⁴ in size, so
no value that ends at 2026 can be farther than that from it.

Two independent checks are pinned in the tests: an exhaustive scan gives the
same counts on the small and random programs, and for a sample of the real
input's ranges, the first and last value run forwards to 2026 while the values
just outside do not.

## 5. Complexity

Let L be the lines and R the ranges held at a line. Each line costs
O(R log R) in src because of the sort, though on this input the sort is cheap:
about 28 ms in all.

**R is everything.** One conditional line can double it, and 89 could in
principle give 2⁸⁹. Measured range count, walking back through the real input:

| lines undone | 1–101 (sampled) | 111 | 121 | 131 | 141   | 151    | 161    | 163     |
|--------------|----------------:|----:|----:|----:|------:|-------:|-------:|--------:|
| with merge   | 1               | 4   | 64  | 436 | 5,162 | 17,671 | 61,440 | 122,880 |

| lines undone  | 1 | 11 | 21 | 31  | 41    | 51     | 61      | 71        |
|---------------|--:|---:|---:|----:|------:|-------:|--------:|----------:|
| without merge | 1 | 4  | 16 | 256 | 2,048 | 32,768 | 203,782 | 2,895,242 |

(Sampled every 10 lines.) Without merging, the list passes 3 million ranges at
line 73 and I stopped it there. With merging, only **64 joins** happen in the
whole run, never more than one per line, and they keep the count at 1 at
every sampled point through line 101. Each early join saves a doubling on
every later line.

`bench.py`, best of 5, milliseconds:

| phase  | src     | ai     |
|--------|--------:|-------:|
| parse  | 0.010   | 0.146  |
| part 1 | 0.041   | 0.013  |
| part 2 | 417.266 | 63.159 |
| total  | 417.316 | 63.318 |

## 6. Comparison with `AI_src/day11.py`

### Same algorithm, different way to hold a set

Both walk backwards with ranges. `AI_src` stores the set as one flat sorted
list of switch points: `[3, 6, 9, 10]` means "on at 3, off at 6, on at 9, off
at 10", so 3, 4, 5 and 9. Think of it as the edge times of a digital signal.

- **Undo `acc + x`:** subtract x from every edge.
- **Undo `x - acc`:** mirror every edge and reverse the list.
- **Apply a condition:** cut the signal at the threshold. `bisect` finds the
  place, and an odd index means the cut falls while the signal is on, so an
  edge is added there.
- **Join the two sides:** one lies wholly below the cut and one wholly above,
  so `left + right` is already sorted. If both have an edge exactly at the
  cut, the signal goes off and on at the same instant, and both are dropped.

That last line is all of `merge_ranges`. Shifting or mirroring keeps every gap
the same width, so two ranges can only start touching at the cut. This is why
src never saw more than one join per line.
`test_undo_one_step_matches_a_scan_and_needs_one_join` pins it on 3,000 random
steps.

### What each idiom buys

- **Edges instead of pairs: 6.6× on part 2** (417 → 63 ms). Most of src's
  time is not the sort. With a timer added, about 110 of 440 ms was inside
  `merge_ranges`; the rest is the loop, which does several `min`/`max` calls
  and builds new tuples per range. `AI_src` does one subtraction per edge,
  and slicing does the rest.
- **No infinities.** A cut is one point, so there is no need for ±10²⁰.
- **One parse for both parts.** A regex turns each line into a `Step`, and
  `fullmatch` raises on a line it doesn't understand. src parses the text in
  each part. At 163 lines the difference is microseconds.
- **`sign` instead of an `if`:** `x + sign * acc` covers both instructions.

### Where src is just as good or clearer

src says what it means: here is a range, here is the piece that ran, here is
the piece that didn't. `(2384, 2385)` reads as itself; a flat list with
odd/even positions and an exclusive end (hence the `+ 1` when mirroring) needs
a comment. `merge_ranges` also works on any list of ranges, in any order, so
it can be reused as is. At 0.4 s, src's version is a fine place to stop.

### Bugs or complexity differences

No bugs found: both versions pass every test. `AI_src` is O(R) per line
against O(R log R), but as shown above that isn't where the time goes. One
small limit: `lo_c, hi_c = -10**20, 10**20` is a stand-in for infinity, safe
here by a factor of 400,000 but not for a program with much larger numbers.

## 7. If I were writing this in Rust

Matt's `part2`, ported. Compiled with rustc 1.99 (`-O`), it gives 40 on the
example and the accepted answer on the real input in **9.3 ms** (best of 5)
against 417 ms in Python:

```rust
struct Step { add: bool, x: i64, cond: Option<(char, i64)> }

fn parse(raw: &str) -> Vec<Step> {
    raw.lines().filter(|l| !l.trim().is_empty()).map(|line| {
        let w: Vec<&str> = line.split_whitespace().collect();
        let add = w[2] == "acc";
        let x = w[if add { 4 } else { 2 }].parse().unwrap();
        let cond = (w.len() > 5).then(|| (w[7].chars().next().unwrap(), w[8].parse().unwrap()));
        Step { add, x, cond }
    }).collect()
}

fn merge_ranges(mut ranges: Vec<(i64, i64)>) -> Vec<(i64, i64)> {
    ranges.sort_unstable();
    let mut merged: Vec<(i64, i64)> = Vec::with_capacity(ranges.len());
    for (a, b) in ranges {
        match merged.last_mut() {
            Some(last) if a <= last.1 + 1 => last.1 = last.1.max(b),
            _ => merged.push((a, b)),
        }
    }
    merged
}

fn part2(program: &[Step]) -> i64 {
    let mut possible = vec![(2026, 2026)];
    for &Step { add, x, cond } in program.iter().rev() {
        // Values for which the step runs, and (if any) for which it is skipped.
        let (runs, skips) = match cond {
            None => ((i64::MIN, i64::MAX), None),
            Some(('<', y)) => ((i64::MIN, y - 1), Some((y, i64::MAX))),
            Some((_, y)) => ((y + 1, i64::MAX), Some((i64::MIN, y))),
        };
        let mut found = Vec::with_capacity(2 * possible.len());
        let mut keep = |(a, b): (i64, i64), (lo, hi): (i64, i64)| {
            if a.max(lo) <= b.min(hi) { found.push((a.max(lo), b.min(hi))); }
        };
        for &(a, b) in &possible {
            keep(if add { (a - x, b - x) } else { (x - b, x - a) }, runs);
            if let Some(s) = skips { keep((a, b), s); }
        }
        possible = merge_ranges(found);
    }
    possible.iter().map(|(a, b)| b - a + 1).sum()
}
```

Notes for the Python reader:

- **`i64` is enough, and that is something to check.** Python's integers
  never overflow. Here values stay within about 2.3×10¹⁴ of 2026, well under
  i64's 9.2×10¹⁸. `i32` would not do.
- **`i64::MIN` / `i64::MAX` as infinity** are safe only because they are
  compared, never added to.
- **`Option<(char, i64)>`** replaces `cond, y = None, 0`: without a condition
  there is no y to misuse.
- **`merged.last_mut()`** edits the last range in place. Python tuples can't
  change, so src replaces `merged[-1]` with a new one.

## 8. Possible optimization

The edge list in section 6 is the one worth having, and it is measured there.
It would carry over to the Rust version too; that isn't measured.
