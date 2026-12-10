# Day 08 Function Guide — Word Pass

Source: [`src/day08.py`](../../src/day08.py) ·
Comparison: [`AI_src/day08.py`](../../AI_src/day08.py) ·
Tests: [`tests/test_day08.py`](../../tests/test_day08.py) ·
Statement: [`day08.md`](day08.md)

Answers (accepted): **mdjtkvmdqwdjwvmd** / **wtkvvwjdqwtkdmvw**.

> **Where this solution came from.** Matt took this day's solution from a
> Reddit post and adapted it to the repo's five-name layout, then worked
> through it with Claude, one function at a time, until he understood it. It
> is the first day not written from scratch. Section 3 is the record of that
> walkthrough.

## 1. The problem

A short **seed** is extended one step at a time. On step N, take the N
letters starting at the Nth letter, reverse them, and append them:

```text
seed     abcde
step 1   abcde + a              (letter 1)
step 2   abcdea + cb            (letters 2-3, reversed)
step 3   abcdeacb + edc         (letters 3-5, reversed)
...
step 11  ...71 letters
```

The password is `length` letters read from position `start` (1-based).

- **Part 1:** the input asks for 16 letters starting at position 1,622 of
  seed `tqwjdmvk`. Even that small case needs about 55 steps.
- **Part 2:** add 100,000,000,000,000 to the start. The string would have to
  be about 10¹⁴ letters long (100 TB), which is far too big to build.

So the solution never builds the string. It works **backwards** from each
position it needs, to the seed.

## 2. Representation

- The input is kept as its split lines; the seed, start and length are pulled
  out by position (`parsed[0][1]`, `parsed[1][2]`, `parsed[2][2]`).
- **Positions are 1-based** everywhere, as in the statement. The only
  conversion to Python's 0-based indexing is `seed[position - 1]` in
  `find_letter`.
- Nothing else is stored. Each password letter is found from two formulas
  and one index mapping.

## 3. Function walkthrough

### `calculate_length(steps, l)` — length after n steps

```python
return l + steps * (steps + 1) / 2
```

Step k adds k letters, so after n steps the string has

```text
L(n) = l + 1 + 2 + ... + n = l + n(n+1)/2
```

the seed length plus the nth triangular number. For seed `abcde` (l = 5):

| n    | 0 | 1 | 2 | 3  | 4  | 5  | 6  | 7  | 8  | 9  | 10 | 11 |
|------|---|---|---|----|----|----|----|----|----|----|----|----|
| L(n) | 5 | 6 | 8 | 11 | 15 | 20 | 26 | 33 | 41 | 50 | 60 | 71 |

These are the lengths of the strings in the statement's diagram (pinned by
`test_example_steps_simulation_matches_statement`).

`/` makes the result a float; `find_prev` converts it back with `int()`.
That's exact here: n(n+1) is about 2×10¹⁴ in part 2, well under 2⁵³, the
point where doubles stop representing every integer.

### `calculate_steps(length, l)` — which step wrote position p

```python
return (1 + (1 + 8 * (length - l)) ** 0.5) / 2 - 1
```

This is `calculate_length` run backwards. Given a position p, set L(n) = p
and solve for n:

```text
l + n(n+1)/2 = p
n² + n - 2(p - l) = 0
n = (-1 + √(1 + 8(p - l))) / 2        (positive root of the quadratic)
```

The code writes this as `(1 + √…)/2 - 1`. That's the same number, since
(1 + x)/2 − 1 = (−1 + x)/2.

The result is a float, and its fractional part matters. With l = 5:

| p  | calculate_steps(p, 5) | ceil | meaning                         |
|----|-----------------------|------|---------------------------------|
| 55 | 9.51                  | 10   | inside step 10's block (51–60)  |
| 59 | 9.90                  | 10   | inside step 10's block          |
| 60 | 10.0 exactly          | 10   | the last letter step 10 wrote   |
| 61 | 10.09                 | 11   | the first letter step 11 wrote  |

A whole number means p is the last letter of a step's block. A fraction
means p is inside the next block, and rounding **up** gives the step that
wrote it. So `find_prev` calls `ceil(calculate_steps(...))`.

In register terms, it's like finding which allocation a byte offset falls in
when the blocks grow 1, 2, 3, …. The block boundaries are triangular
numbers, so inverting them takes a square root rather than a division.

#### The `isqrt` trap

`math.isqrt` is the usual cure for floating-point square roots, but it is
**not** a drop-in replacement here. Matt tried

```python
return (1 + math.isqrt(1 + 8 * (length - l))) / 2 - 1
```

and the password came out one letter wrong. `isqrt` returns the *floor* of
the root, so the fraction that `ceil` depends on is gone before `ceil` ever
sees it. Position 61:

- float: √449 = 21.19, so (1 + 21.19)/2 − 1 = 10.09, and `ceil` gives **11** ✓
- isqrt: isqrt(449) = 21, so (1 + 21)/2 − 1 = 10.0, and `ceil` gives **10** ✗

On the example, positions 61–65 come out as step 10 instead of 11: the first
part of every block is misassigned. With that change, the statement example
reads `dabcaecd` instead of `dceacbed`, and `test_part1_statement_example`
fails (checked by patching the function and running the tests).

The correct integer version treats `isqrt` as a guess that can be one step
low and fixes it with an exact check. That's `step_of` in `AI_src`:

```python
n = (isqrt(1 + 8 * (p - l)) - 1) // 2        # largest n with L(n) <= p
return n if l + n * (n + 1) // 2 >= p else n + 1
```

**Is the float version safe?** For this puzzle, yes, by a wide margin.
Measured: comparing `ceil` of the float formula with the exact integer
answer on both sides of step boundaries, there were no disagreements in any
sampled window up to L(n) ≈ 2.25×10¹⁵. The first failure found was at
L(n) ≈ 6.8×10¹⁵ (n = 116,704,647). Part 2's positions are about 10¹⁴, so
that's roughly 68× headroom. `test_copy_rule_at_large_positions` checks both
implementations at positions up to about 1.25×10¹⁵.

(The triple-quoted string under `calculate_steps` in the source describes
`calculate_steps`. Because it sits *between* the functions, it isn't a
docstring of either one; Python evaluates it and throws it away.)

### `find_prev(position, seed_length)` — where a letter was copied from

```python
steps = ceil(calculate_steps(position, seed_length))
return int(calculate_length(steps, seed_length)) - position + steps
```

Every letter after the seed is a copy of an earlier one. This returns the
earlier position. Take step 10 of the example: it copies positions 10–19,
reversed, into positions 51–60.

```text
source:       10  11  12  13  14  15  16  17  18  19
written to:   51  52  53  54  55  56  57  58  59  60
copied from:  19  18  17  16  15  14  13  12  11  10
```

Because of the reversal, the **last** letter written (60 = L(10)) is a copy
of the **first** source letter (10). Each position you go back from L(n) is
one position forward in the source:

```text
source = n + (L(n) - p)
```

which is the return line, rearranged.

| p  | n  | L(n) | L(n) − p + n |
|----|----|------|--------------|
| 60 | 10 | 60   | 10           |
| 55 | 10 | 60   | 15           |
| 51 | 10 | 60   | 19           |

### `find_letter(params, position)` — follow the copies down to the seed

```python
while position > len(params["seed"]):
    position = find_prev(position, len(params["seed"]))
return params["seed"][position - 1]
```

The source position may itself be a copy, so keep hopping until the position
is inside the seed:

```text
60   step 10 wrote it  ->  10
10   step 3 wrote it   ->   4
 4   in the seed "abcde"   ->  'd'
```

At part 2's scale (example seed, start 60 + 10¹⁴):

```text
100,000,000,000,060 -> 26,534,397 -> 12,148 -> 259 -> 45 -> 14 -> 5 -> 'e'
```

Each hop takes p to roughly √(2p), so 10¹⁴ comes down to the seed in six
hops. On the real part 2 input, every letter takes 5 or 6 hops.

### `password(params)` — read each letter independently

```python
return "".join(
    find_letter(params, position)
    for position in range(params["start"], params["start"] + params["length"])
)
```

`range(start, start + length)` is exactly `length` positions, since the end
of a range is excluded. Each letter is resolved independently; neighbouring
positions can follow completely different chains.

### `part1` / `part2`

Both pull seed, start and length out of the parsed tokens and build a dict.
Part 2 adds `OFFSET` (10¹⁴) to the start; nothing else changes
(`test_part2_is_part1_shifted_by_the_offset`).

## 4. Why it is correct

The argument has three parts.

1. **The blocks are known.** Step n writes positions L(n−1)+1 … L(n). This
   is just the length formula, and `calculate_steps` + `ceil` returns exactly
   that n for any p > l.
2. **Each written letter is a known earlier letter.** Step n writes source
   positions n … 2n−1, reversed, so the letter at p is the letter at
   n + L(n) − p. For this to make sense, those source positions must already
   exist when step n runs: 2n − 1 ≤ L(n−1). Expanding,
   L(n−1) − (2n − 1) = (n² − 5n + 2)/2 + l, which is smallest at n = 2 and
   n = 3, where it equals l − 2. So it holds whenever the seed has at least
   2 letters. (With a 1-letter seed, step 2 would copy letters 2 and 3 of a
   2-letter string, which the statement doesn't define.)
3. **The loop ends.** The source is at most 2n − 1 ≤ L(n−1) < p, so every
   hop strictly decreases the position, and it stops once it reaches the
   seed.

The tests check this against `extend`, a direct forward simulation of the
rule: every single position of the first 600 letters for seeds of length 2,
3, 5, 8 and 13; 20 random windows up to position 20,000; and windows that
start, end and straddle step boundaries. Positions near 10¹⁴ can't be
simulated, so there the tests check the copy rule itself (the last letters of
step n's block are positions n, n+1, … reversed).

## 5. Complexity

Let k be the password length (16).

- Per letter: one hop per level, and each hop is O(1) arithmetic plus a
  square root. The position goes p → about √(2p), so the number of hops
  grows like log log p, which is effectively constant: 5–6 hops at 10¹⁴.
- Total: O(k · log log p) time, O(1) extra space. The string is never built.

Measured on the real input: src calls `calculate_steps` **51** times for
part 1 and **93** times for part 2.

`bench.py`, best of 5, milliseconds:

| phase  | src   | ai    |
|--------|------:|------:|
| parse  | 0.001 | 0.001 |
| part 1 | 0.019 | 0.005 |
| part 2 | 0.035 | 0.009 |
| total  | 0.054 | 0.015 |

## 6. Comparison with `AI_src/day08.py`

### Ranges instead of single letters

`AI_src` uses the same backwards idea but changes the unit of work. src
traces each letter separately: 16 chains for a 16-letter password. `AI_src`
traces a **range** of positions at once:

```text
positions lo..hi, all written by step n
    == source positions (top - hi)..(top - lo), reversed,   where top = n + L(n)
```

It's the same `find_prev` formula applied to both ends of the range. A run
of letters one step copied comes back as one reversed slice. If a range
crosses a step boundary, `read` cuts it there and handles each piece
separately:

```python
while lo <= hi:
    if lo <= seed_len:                       # in the seed: slice it
        end = min(hi, seed_len)
        pieces.append(seed[lo - 1 : end])
    else:                                    # in step n's block: recurse on the source range
        n = step_of(lo, seed_len)
        block_end = length_after(n, seed_len)
        end = min(hi, block_end)
        top = n + block_end
        pieces.append(read(seed, top - end, top - lo)[::-1])
    lo = end + 1
```

Measured: `step_of` is called **10** times for part 1 and **15** for part 2,
against src's 51 and 93. The 16-letter window rarely splits, so most levels
are a single slice. That's where the ~4× speedup in the table comes from.

But at 0.054 ms total, src is already instant. The range version only
matters for long passwords. Measured at part 2's start, with longer windows
(one run each, so treat the times as rough):

| password length | `AI_src` `step_of` calls | `AI_src` | src       |
|----------------:|-------------------------:|---------:|----------:|
| 10,000          | 6,426                    | 4.2 ms   | 38.4 ms   |
| 100,000         | 64,359                   | 51.2 ms  | 218.6 ms  |

The gain is smaller than you might guess. A long window's source range lands
in the early part of the string, where the blocks are short, so it splits
into many pieces. The calls still grow linearly, at about 0.64 per letter
instead of src's ~6.

### Other differences, and what each buys

- **Integer arithmetic** (`isqrt`, `//`, the correction step). It is exact
  for any position, while the float version is good to about 6.8×10¹⁵
  (section 3). Here that buys correctness by construction instead of by
  margin. The answer doesn't change.
- **A `Params` dataclass** parsed by field name (`fields["Seed"]`) instead of
  token positions (`parsed[1][2]`). It reads better, and it doesn't break if
  a label gains a word. It isn't faster.
- **`password(params, offset)`** makes part 2 literally part 1 with an
  offset, instead of copying the parameter extraction into both parts.

### Where src is clearer

Point lookup is the easier thing to reason about. "Where did *this* letter
come from?" has one answer and one formula, and `find_letter` is a three-line
loop. The range version has to handle cutting at block boundaries, a range
partly inside the seed, and a recursion that reverses whole slices. Those are
more places for an off-by-one, which is why the tests hammer boundaries. For
a 16-letter password, src's version is the one to read first.

### Bugs or complexity differences

There are no bugs affecting the answers: both pass all 121 tests and agree
on the real input. The only real difference is the float precision limit
above, and that is about 68× beyond part 2.

## 7. If I were writing this in Rust

The positions fit easily in `u64` (10¹⁴ ≪ 1.8×10¹⁹), and `u64::isqrt` is in
the standard library (checked on rustc 1.99), so the whole thing is integer
arithmetic with no float or `ceil`:

```rust
fn length_after(n: u64, l: u64) -> u64 {
    l + n * (n + 1) / 2
}

fn step_of(p: u64, l: u64) -> u64 {
    let n = ((1 + 8 * (p - l)).isqrt() - 1) / 2;
    if length_after(n, l) >= p { n } else { n + 1 }
}

fn letter(seed: &[u8], mut p: u64) -> u8 {
    let l = seed.len() as u64;
    while p > l {
        let n = step_of(p, l);
        p = n + length_after(n, l) - p;
    }
    seed[(p - 1) as usize]
}

fn password(seed: &str, start: u64, len: u64) -> String {
    (start..start + len)
        .map(|p| letter(seed.as_bytes(), p) as char)
        .collect()
}
```

Notes for the Python reader:

- The seed is ASCII, so `&[u8]` indexing is O(1) and safe. Python strings
  hide the bytes-vs-chars question; Rust makes you choose.
- `8 * (p - l)` at 10¹⁴ is about 8×10¹⁴, far below `u64::MAX`. In debug
  builds an overflow would panic, not wrap, so a too-large input fails
  loudly.
- `p - l` underflows (and panics in debug) if p ≤ l. The `while p > l` guard
  is what prevents that, which is the same contract as src's loop condition.
- `(start..start + len).map(...).collect()` is the same shape as the
  generator inside `"".join(...)`.

## 8. Possible optimization

None is needed at 0.05 ms. If the password were long, the range method in
`AI_src` is the step to take (4–9× in the measurements in section 6). For a
truly huge window, the next idea would be to build the first few million
letters forwards once, then cut every range off as soon as it falls inside
that prefix. That isn't implemented or measured here.
