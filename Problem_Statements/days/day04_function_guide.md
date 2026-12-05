# Day 04 Function Guide — Perilous Pier

Source: [`src/day04.py`](../../src/day04.py) ·
Comparison: [`AI_src/day04.py`](../../AI_src/day04.py) ·
Tests: [`tests/test_day04.py`](../../tests/test_day04.py) ·
Statement: [`day04.md`](day04.md)

Answers (accepted): **7893** / **1995**.

## 1. The problem

Each input line is a barcode made of six colours (`r o y g b v`), with `?`
wherever the colour can't be read. A printer takes a list of *k*
instructions, one colour each, and repeats that list until the barcode is
long enough, cutting off whatever runs past the end. A `?` can be printed as
any colour.

- **Part 1:** for each barcode, find the smallest *k* whose repeated output
  matches every known colour. Sum over all barcodes.
- **Part 2:** the line breaks were a mistake. Join every line into one
  barcode of 20,000 characters and find its smallest *k*.

`rgbrgbrgbr` needs 3: the printer is given `rgb` and prints
`rgb rgb rgb r`, with the final `gb` cut off. So *k* doesn't have to divide
the length.

### The key fact: groups

With *k* instructions, position *i* is printed by instruction *i mod k*.
So the barcode splits into *k* groups of positions that must all come out the
same colour. Here is `o??v???y`, which needs 5, at *k* = 4 and at *k* = 5:

```text
position   0 1 2 3 4 5 6 7
barcode    o ? ? v ? ? ? y

k = 4      group = i % 4:  0 1 2 3 0 1 2 3
           group 3 holds positions 3 and 7: v and y   -> clash, k = 4 fails

k = 5      group = i % 5:  0 1 2 3 4 0 1 2
           group 0: o ?    group 1: ? ?    group 2: ? y
           group 3: v      group 4: ?                  -> no clash, k = 5 works
```

A group is fine as long as its *known* colours are all the same. Any number
of `?`s can sit alongside them. A group of only `?`s is fine too.

The answer is the smallest *k* where every group is fine. *k* = length
always works, because every group then holds a single position. So the
search over *k* = 1, 2, 3, … always stops by the length at the latest.

## 2. Representation

The barcodes are kept as a plain `list[str]`, one string per line.
Indexing a string by position is all either part needs. Part 2 joins the
list back into one string.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

`raw.splitlines()` splits on `\n`, and on `\r\n` as one break, so a
Windows-downloaded input leaves no stray `\r` on the end of a line. Lines
that are empty or only whitespace are dropped (`if line.strip()`), which
handles a trailing newline.

### `fits(line, k) -> bool`

Answers: "can *k* instructions, repeated, print this barcode?"

- The outer loop takes each group `g` from 0 to *k* − 1.
- `range(g, len(line), k)` walks that group's positions: `g`, `g + k`,
  `g + 2k`, ….
- `known` holds the first real colour seen in the group. `?` is skipped.
  The first real colour is stored, and any later real colour that differs
  from it returns `False` straight away.
- If no group clashes, it returns `True`.

`known` is the important part. An earlier version compared every character
with the group's *first character*, `line[i % k]`. When that first
character is a `?`, it matches everything, so two different colours further
along the group never got compared. `?rv` at *k* = 1 came out as 1 instead of
2 that way, and so did the other three statement barcodes with a `?` at the
start of a group. The tests caught it.

### `min_instructions_for_line(line) -> int`

Tries *k* = 1 up to `len(line)`, inclusive, and returns the first *k* that
fits. The final `return len(line)` never runs, because *k* = length always
fits. It's there so the function visibly returns an `int` on every path.

### `part1(parsed) -> int`

Adds up `min_instructions_for_line` over the barcodes. In the real input,
2,195 of the 3,978 barcodes need just 1 instruction and the most any needs
is 8. The longest line is only 8 characters.

### `part2(parsed) -> int`

`"".join(parsed)` rebuilds the one long barcode, and the same search runs
on it. Because `parse_input` already removed the line breaks and any `\r`,
nothing extra gets joined in.

### Small things in the file

- The module docstring still says "Not solved yet. part1 and part2 raise
  NotImplementedError." It no longer matches the code.
- `main`'s comment about part 2 "still raising NotImplementedError" is
  also out of date.

### How the solution got here

This was the first day the hints went all the way to level 4.

- **First attempt:** special cases. One colour gives 1, and all colours
  distinct gives the length.
- **Second attempt:** halves. Split the line in half and compare the two
  halves.
- **Third attempt:** the search over *k*. It was right in outline, but
  compared each character with the group's first character, `?` or not.
- **Final version:** `fits` and `min_instructions_for_line` are the level 4
  hint's code. `parse_input`, `part1` and the part 2 join are Matt's.

Part 2 needed no new idea once part 1's search worked: it is part 1 on one
line.

## 4. Why it is correct

**A *k* that `fits` really works.** Build the instruction list one group at
a time: instruction `g` is the group's known colour, or any colour if the
group is all `?`. The printer puts instruction `g` at every position in group
`g`. Each of those positions is either that same known colour or a `?`. So
every known colour in the barcode is reproduced.

**A *k* that doesn't fit really fails.** If a group holds two different
known colours, the printer would need instruction `g` to be both of them at
once. No list of *k* instructions can do that.

**The first fitting *k* is the minimum.** The search tries every smaller *k*
first, and each of them failed for the reason just given.

**`known` checks the whole group.** Comparing every real colour with the
first real colour finds a clash whenever two real colours differ. If any two
differ, at least one of them differs from the first. That is the step the
first-character version missed: a `?` in front gives no colour to compare
with.

## 5. Complexity

Let *n* be the barcode's length and *k\** its answer.

`fits(line, k)` looks at each position at most once, so it costs at most *n*
steps. The search tries *k* = 1 … *k\**, so the worst case is about
*k\** × *n* steps, which is O(*n*²) when *k\** is close to *n*.

- **Part 1:** *n* ≤ 8, so each barcode is a handful of steps. The cost is
  Python's per-call overhead across 3,978 lines.
- **Part 2:** *n* = 20,000 and *k\** = 1,995. The worst-case bound is
  1,995 × 20,000 ≈ 39.9 million character checks. Counting them on the real
  input gives **36,397**: about 1,100 times fewer. Every *k* below 1,995
  hits a clash after about 8 checks on average. The one full pass, at
  *k* = 1,995, is the other 20,000. About 67% of the joined barcode is `?`,
  but two different colours still turn up in the same group almost at once.

`bench.py`, best of 5, milliseconds:

| Phase  |   src |     ai |
| ------ | ----: | -----: |
| parse  | 0.174 |  0.138 |
| part 1 | 3.042 |  8.164 |
| part 2 | 1.844 |  3.278 |
| total  | 5.060 | 11.580 |

## 6. Comparison with `AI_src/day04.py`

Both versions use the same algorithm: try *k* upward, split into groups,
reject a *k* whose group holds two different known colours. They differ in
how a group is checked.

```python
# AI_src
WILDCARD = frozenset("?")

def fits(barcode, k):
    return all(len(set(barcode[g::k]) - WILDCARD) <= 1 for g in range(k))

def min_instructions(barcode):
    return next(k for k in range(1, len(barcode) + 1) if fits(barcode, k))
```

- **`barcode[g::k]`** is a slice with step *k*. It is the group itself, as
  a string, and `range(g, len(line), k)` walks the same positions.
- **`set(...) - WILDCARD`** is the group's distinct known colours. "At most
  one" is `len(...) <= 1`. This states the rule in one line, with no `known`
  variable and no `None` case.
- **`all(...)`** stops at the first group that fails, like `fits` returning
  `False` early.
- **`next(k for k in ... if ...)`** is "the first *k* that fits", like
  `min_instructions_for_line` returning from inside the loop.

**Your loops are faster here, by measurement.** `src` is 5.1 ms in total and
`ai` is 11.6 ms. One barcode at a time with `timeit` (microseconds per call):

| barcode    | src  | ai   |
| ---------- | ---: | ---: |
| `??b?????` | 0.46 | 0.98 |
| `o??v???y` | 2.19 | 5.45 |

On 8-character strings the idioms cost more than the work: each call builds
a generator for `next`, another for `all`, a slice, a set and a set
difference. Your loop does a few comparisons and returns.

**The slice wins once a group is long.** `fits(joined, 1995)`, the one
complete pass in part 2, takes 0.88 ms in `src` and 0.47 ms in `ai`. Slicing
and building a set run in C, while the `for` loop runs one bytecode step per
character. But part 2 is mostly *failing* *k* values, and there `src`
stops after about 8 characters. `ai` builds the whole slice for group 0 first
(20,000 / *k* characters) before it can see the clash. Over every *k* up to
1,994, that adds up to 164,509 characters, against 36,397 checks in
total for `src`. That's why `ai`'s part 2 is slower overall.

**Where the idiom helps anyway:** the set version is short enough to check
by eye against the rule "at most one known colour per group". The `?`-at-the-
front bug from the third attempt can't happen in it, because a set has no
"first character" to compare against. The loop version has to get `known`
right to avoid that.

## 7. If I were writing this in Rust

```rust
fn fits(b: &[u8], k: usize) -> bool {
    (0..k).all(|g| {
        let mut known: Option<u8> = None;
        b[g..].iter().step_by(k).all(|&c| {
            if c == b'?' {
                return true;
            }
            match known {
                None => { known = Some(c); true }
                Some(prev) => prev == c,
            }
        })
    })
}

fn min_instructions(b: &[u8]) -> usize {
    (1..=b.len()).find(|&k| fits(b, k)).unwrap()
}
```

- **Bytes, not `char`s.** The input is ASCII, so `line.as_bytes()` gives
  `&[u8]` and indexing is O(1). Rust `&str` can't be indexed by position,
  because UTF-8 characters vary in width. That's a real difference from
  Python, where `line[i]` just works.
- **`step_by(k)`** is `range(g, len, k)`, and also Python's slice step
  `[g::k]`, but without copying: the iterator walks the original bytes.
- **`Option<u8>`** is `known = None`. The `match` makes the "nothing seen
  yet" case explicit, and the compiler checks both arms are handled.
- **`(1..=b.len())`** includes the length, like `range(1, len + 1)`.
  `.unwrap()` is safe because *k* = length always fits. That's the same fact
  that makes the Python `return len(line)` unreachable.
- **Part 2:** `lines.concat()` on a `Vec<&str>` joins them, then
  `.as_bytes()`.

Compiled, the 36,397 checks of part 2 would take microseconds. In embedded
terms, `fits` is a strided scan with a one-byte latch per group and an early
abort, and there's nothing to allocate.

## 8. Possible optimization

Not needed at 5 ms. For a much longer barcode with a large answer, the
search could skip *k* values without scanning them. A *k* fails whenever two
different known colours sit a multiple of *k* apart. So each clash found
rules out every *k* that divides that distance. That is more code for a gain
this input doesn't need.
