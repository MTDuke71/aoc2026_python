# Day 01 Function Guide — Dusty Shed

Source: [`src/day01.py`](../../src/day01.py) ·
Comparison: [`AI_src/day01.py`](../../AI_src/day01.py) ·
Tests: [`tests/test_day01.py`](../../tests/test_day01.py) ·
Statement: [`day01.md`](day01.md)

Answers (accepted): **11420235** / **54025476**.

## 1. The problem

The input is a list of container IDs, one per line. Each ID stands for a
type of thing, and the same ID shows up many times.

- **Part 1:** find the three IDs that appear *most* often and multiply the
  IDs together.
- **Part 2:** the same, but with the three that appear *least* often.

The multiplication is of the **IDs**, not their counts. The counts only
decide which three IDs you pick.

Here is the statement's example, tallied:

```text
ID   count
57   6   <- most common
43   5
76   4
78   3
45   2
55   1   <- least common

part 1: 57 * 43 * 76 = 186276
part 2: 55 * 45 * 78 = 193050
```

The real input has 1,994 lines, 500 distinct IDs, all three-digit numbers
(101–999), and no leading zeros. The counts bunch up in the middle and are
sparse at both ends. That is deliberate:

```text
count:     1    2    3    4    5    6    7
# of IDs:  2    1  170  159  165    2    1
```

One ID appears 7 times and two appear 6 times, so exactly three IDs have
count 6 or more. At the other end, two appear once and one appears twice. So
"the three most common" and "the three least common" each name exactly three
IDs, with no tie at the cut-off.

## 2. Representation

`parse_input` returns `list[str]`: the non-blank lines, unchanged. Counting
happens later, inside each part.

The tally is a plain `dict` from ID (as a **string**) to count. Keeping the
IDs as strings works because no two lines spell the same number differently.
The input has no leading zeros, so `"57"` vs `"057"` never comes up. The
strings only become `int` at the very end, for the multiplication.

`splitlines()` handles both `\n` and `\r\n`, so a Windows-downloaded file
parses cleanly. `test_crlf_input` pins that.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

`splitlines()`, drop blank lines. One string per container.

### `part1(parsed) -> int`

Two steps.

**Tally.** For each line: if the ID isn't in `id_dict` yet, set it to 0;
then add 1. After the loop, `id_dict` maps each distinct ID to how many
times it appeared. This is the classic histogram loop, the same shape as
`count[x]++` over an array in C, but with a hash table in place of the array
because the keys aren't small dense integers you know ahead of time.

**Select.** `nlargest(3, id_dict, key=id_dict.get)`:

- Iterating a dict gives its **keys**, so the candidates are the IDs.
- `key=id_dict.get` ranks each ID by its count (`id_dict.get("57")` → 6).
- So it returns the three IDs with the largest counts, largest first.

For the example: `['57', '43', '76']`. These get unpacked into
`first, second, third`, converted to `int`, and multiplied.

### `part2(parsed) -> int`

The same as part 1, with `nsmallest` in place of `nlargest`. The example
gives `['55', '45', '78']` → 193050.

### Small things in the file

- The module docstring still says "Not solved yet".
- `ruff check` flags the import order (`heapq` should come before `pathlib`),
  and `ruff format` would strip the trailing spaces after the `heapq` import
  and put spaces around `*`. Cosmetic only. I haven't touched the file.

## 4. Why it is correct

The tally is exact: every line adds 1 to exactly one key, so each key ends
at its true count.

The selection is correct **as long as the boundary isn't a tie**. That is the
one assumption this solution leans on, and the statement never mentions it.
Suppose the 3rd and 4th most common IDs had the same count. Then "the three
most common" wouldn't name a single set, and both versions would quietly
choose one anyway:

- `heapq.nlargest(n, it, key=k)` is documented as equivalent to
  `sorted(it, key=k, reverse=True)[:n]`, and Python's sort is stable. So
  among tied IDs, the one that comes **first in iteration order** wins.
- A dict iterates in insertion order, so "first" means **first to appear in
  the input file**.

Verified in a scratch run: for `{'a':2, 'b':5, 'c':5, 'd':5}`,
`nlargest(2, d, key=d.get)` gives `['b', 'c']`. `'d'` loses only because it
was inserted later.

The real input avoids this by construction (the histogram in §1).
`test_real_input_has_no_tie_at_either_cut` pins it: it asserts the 3rd and
4th counts differ at both ends. If that test ever failed, the answer would
depend on the order of the lines, and the code wouldn't tell you.

Finally, both parts unpack into exactly three names. With fewer than three
distinct IDs, that unpack raises `ValueError`. The statement guarantees at
least six, so that can't happen.

## 5. Complexity

Let N = number of lines (1,994) and U = distinct IDs (500).

- Tally: O(N) dict operations.
- `nlargest(3, ...)` / `nsmallest(3, ...)`: keeps a 3-element heap while
  scanning the U keys, so O(U log 3), which is effectively O(U). No full sort.
- Each part does its own tally, so the src total is roughly 2 × O(N).

`bench.py 1`, best of 5 on the real input, in ms. These numbers held steady
over three back-to-back runs:

| phase | src | ai |
| --- | ---: | ---: |
| parse | 0.088 | 0.170 |
| part 1 | 0.142 | 0.024 |
| part 2 | 0.142 | 0.022 |
| total | 0.372 | 0.216 |

The src columns show the duplicate tally directly. Parts 1 and 2 cost the
same (0.142 ms), and almost all of that is the counting loop. The selection
itself is the ~0.02 ms you see in the ai part columns.

## 6. Comparison with `AI_src/day01.py`

Same answers. The tests run every check against both.

| | `src` | `AI_src` |
| --- | --- | --- |
| parse | non-blank lines, as strings | `Counter(map(int, raw.split()))`: the tally itself, keyed by `int` |
| tally | `if not in: = 0; += 1` loop, once per part | once, in parse |
| part 1 | `nlargest(3, d, key=d.get)`, unpack, `int()` ×3, multiply | `prod(cid for cid, _ in counts.most_common(3))` |
| part 2 | `nsmallest(...)`, same shape | `prod(nsmallest(3, counts, key=counts.__getitem__))` |

**Your tally loop is the right idea.** A dict of counts is the answer to this
problem, and `nlargest`/`nsmallest` was the right thing to go looking for.
`Counter.most_common(n)` is literally `heapq.nlargest(n, self.items(), ...)`
inside the standard library (checked with `inspect.getsource`). So part 1 in
both versions does the same selection. The difference is all in the tally and
in where it lives.

**What `Counter` buys:**

- **Less code.** Your four-line loop becomes one call, and the "is the key
  there yet?" check goes away: a missing key in a `Counter` reads as 0. A
  plain `dict` with `d[k] = d.get(k, 0) + 1`, or a `defaultdict(int)`, would
  also remove the `if`.
- **Speed.** `Counter` counts with a C helper. Measured on the real input,
  tallying the 1,994 lines as strings: your loop 0.122 ms, `Counter(lines)`
  0.049 ms.

**Counting once is a bigger win than `Counter` itself.** Because the tally
sits inside each part, src does it twice, and that accounts for nearly all of
its 0.28 ms across the two parts. Moving it into `parse_input` (a `Counter`,
or your loop) would halve that, whatever does the counting.

**Where the AI version pays:** its parse is the slowest single phase
(0.170 ms vs your 0.088), and the cost is `int()`. Measured parse variants:

| parse | ms |
| --- | ---: |
| `raw.split()` alone | 0.029 |
| `Counter(raw.split())` (string keys, like yours) | 0.102 |
| `Counter(int(t) for t in raw.split())` | 0.219 |
| `Counter(map(int, raw.split()))` (what AI_src uses) | 0.157 |

So converting all 1,994 lines to `int` costs more than counting them. Your
version converts just the six IDs it multiplies. That is the cheaper choice,
and here it's safe because there are no leading zeros. The AI version uses
`int` keys anyway because it's the more robust key: `"057"` and `"57"` would
count as one ID, not two. That robustness costs about 0.06 ms. (`map(int, …)`
replaced an earlier generator expression after this measurement; same result,
0.06 ms cheaper.)

**Where your version reads just as well:** `first, second, third = top_keys`
followed by an explicit multiply says exactly what's happening, and the
unpack is a free check that you got three. `math.prod` is shorter but adds
nothing for a fixed count of three.

**`key=id_dict.get` vs `key=counts.__getitem__`.** They do the same job here.
`.get` returns `None` for a missing key and `__getitem__` raises, but every
key being ranked came from the dict, so neither case can happen.

## 7. If I were writing this in Rust

The tally is the entry API, and it's the same shape as your loop with the
`if` folded in:

```rust
let mut counts: HashMap<u32, u32> = HashMap::new();
for line in input.lines().filter(|l| !l.trim().is_empty()) {
    *counts.entry(line.trim().parse().unwrap()).or_insert(0) += 1;
}
```

`str::lines()` strips a trailing `\r`, so CRLF is handled the same way
`splitlines()` handles it. The `trim()` is belt-and-braces.

**The tie difference matters in Rust.** Rust's `HashMap` iterates in
**randomized** order (SipHash with random seed keys), not insertion order.
Checked: the same 8-key map printed `[5, 1, 2, 6, 4, 0, 7, 3]` on one run and
`[7, 6, 0, 2, 1, 4, 5, 3]` on the next. If the input *did* have a tie at the cut-off, Python would give the
same answer on every run, and Rust could give a different one from run to
run. To make it deterministic you'd sort by `(count, id)`, or use a
`BTreeMap`. On this input it can't happen (the no-tie test), but it's the
kind of thing the port surfaces.

The selection:

```rust
let mut v: Vec<(u32, u32)> = counts.into_iter().collect(); // (id, count)
v.sort_unstable_by_key(|&(id, c)| (Reverse(c), id));
let part1: u64 = v[..3].iter().map(|&(id, _)| id as u64).product();
let part2: u64 = v[v.len() - 3..].iter().map(|&(id, _)| id as u64).product();
```

These two snippets together were compiled with `rustc -O` and run on the real
input: `part1=11420235 part2=54025476`, matching Python.

Sorting all 500 is O(U log U). `select_nth_unstable_by_key(2, …)` is the
O(U) analogue of `nlargest`. Note the `u64` for the product: three IDs up to
999 multiply to just under 10⁹, which fits in a `u32` (max ~4.29 × 10⁹), but
there's no reason to cut it close.

**The embedded framing.** IDs are 101–999, so the tally could be a
`[u16; 1000]` indexed by ID: no hashing at all, `count[id] += 1`, exactly the
C idiom. That is the natural Rust/C choice here.

## 8. Possible optimization

The array trick doesn't help in Python. Measured on the real input (tally
only, with the input already split and converted):

| tally | ms |
| --- | ---: |
| your dict loop (string keys) | 0.122 |
| `[0] * 1000` array, `a[i] += 1` loop (int keys) | 0.061 |
| `Counter(lines)` (string keys) | 0.049 |

The array loop is twice as fast as the dict loop, but it still runs Python
bytecode per line, so it loses to `Counter`'s C loop. And it needs the
`int()` conversion first, which costs more than the counting. In Rust or C
the array wins easily. In Python the one change worth making is counting once
instead of twice. Everything here is well under half a millisecond.
