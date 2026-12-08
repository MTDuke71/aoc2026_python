# Day 05 Function Guide — Rhythmic Factory

Source: [`src/day05.py`](../../src/day05.py) ·
Comparison: [`AI_src/day05.py`](../../AI_src/day05.py) ·
Tests: [`tests/test_day05.py`](../../tests/test_day05.py) ·
Statement: [`day05.md`](day05.md)

Answers (accepted): **18798** / **41088027**.

## 1. The problem

A "fancy microwave" has a screen that starts at `0` and a row of buttons,
which are the puzzle input. The input is one line:

```text
[bksp] [9] [2] [*5] [oct] [1->9] [0->3] [*9] [/2]
```

Each kind of button changes the displayed value:

| Button   | Effect                                        | Example            |
| -------- | --------------------------------------------- | ------------------ |
| `[A]`    | append the digits of A (a screen of 0 becomes A) | `0 → 3 → 33`    |
| `[*A]`   | multiply by A                                  | `123 → 1353` (`*11`) |
| `[/A]`   | divide by A, rounding down                     | `118 → 16 → 2` (`/7`) |
| `[A->B]` | replace every digit A with B                   | `101 → 808` (`1->8`) |
| `[oct]`  | rewrite the value as its octal digits          | `123 → 173 → 255`  |
| `[bksp]` | delete the last digit (one digit becomes 0)    | `26 → 2 → 0 → 0`   |

- **Part 1:** sum every distinct value reachable from 0 in **at most three**
  presses.
- **Part 2:** sum every distinct value reachable in **any number** of
  presses. The screen holds at most four digits, and a press that would push
  it past 9999 does nothing.

A short trace with the real buttons, three presses:

```text
0  --[9]-->  9  --[*5]-->  45  --[oct]-->  55
```

`45` in octal is `5·8 + 5`, so `[oct]` shows `55`. All three values (9, 45,
55) count toward part 1, because "at most three" includes one and two
presses.

### The key fact for part 2

With the four-digit limit, the screen can only ever show 0–9999. So
there are at most 10,000 values to find, however many presses are allowed.
Keep pressing every button on every value found so far, and stop when a
round turns up nothing new. On the real input that takes 12 rounds and finds
8,826 values.

## 2. Representation

- **Buttons** are kept as their text, `list[str]`, exactly as `raw.split()`
  produces them: `"[9]"`, `"[*5]"`, `"[1->9]"`. Each press looks at the text
  to decide what to do.
- **Screen values** are plain `int`s. A button that works on digits
  (append, replace, oct) goes through `str` and back to `int`.
- **Found values** are `set[int]`. A set removes duplicates as values are
  added, and the puzzle counts each distinct number once.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

`raw.split()` with no argument splits on any run of whitespace and drops it
from both ends. So a trailing `\n`, or a `\r\n` from a Windows download,
never ends up inside the last button.

### `part1_button_rules(n, input) -> int`

One press: button text `n` applied to screen value `input`. A `match` on the
text, checked top to bottom:

- `"[bksp]"` returns `input // 10`. A single digit drops to 0, and 0 stays 0.
- `case _ if "*" in n` is a **guard**: `_` matches anything, and the case
  applies only when the condition holds. `n[2:-1]` strips `[*` and `]`, so
  `[*11]` gives `11`.
- `"/"` works the same way, with `//` to round down.
- `"->"` takes A as `n[1]` and B as `n[4]`, then does a string `replace`
  on the value's digits.
- `n[1:-1].isdigit()` picks out a plain number button. If the screen shows
  0, it returns the number itself. Otherwise it appends the digits as text.
- `"[oct]"` returns `int(oct(input)[2:])`. `oct(45)` is `'0o55'`, the `[2:]`
  drops the `0o`, and `int` reads `55` back as a decimal number.
- `case _` returns the value unchanged. No real button reaches it.

### `part2_button_rules(n, input) -> int`

The same as `part1_button_rules`, plus the four-digit limit on the three
buttons that can make a number longer: `*`, append and `oct`. Each computes
its result, and returns it if it's below 10000, or the old `input` if not.
Divide, backspace and replace never add digits, so they need no check.

### `one_press`, `two_presses`, `three_presses` -> `set[int]`

Part 1 tries every sequence of buttons directly: 9 single presses, 81 pairs
and 729 triples. Each function starts from 0, applies its sequence, and
collects the final values in its own set.

### `part1(parsed) -> int`

Joins the three sets with `|` and sums the result. On the real input that's
92 distinct values (with 0), summing to 18798.

### `multiple_presses(parsed, input) -> Iterator[int]`

A **generator**: the `yield` hands back one result at a time, every button
pressed on every value in `input`. `part2` turns those results into a set.

### `part2(parsed) -> int`

```text
input = one_press(parsed)
repeat:
    next_input = (every button on every value in input) | input
    if next_input == input: stop
    input = next_input
```

The `| input` makes `input` everything found so far, not just the latest
round. The loop stops when a round adds nothing. Set sizes on the real
input, round by round:

```text
19, 92, 454, 1704, 4392, ... , 8824, 8826, 8826   (12 rounds)
```

### How the solution got here

- **Plan:** Matt worked out the brute force before writing code: 9
  buttons, 9 + 81 + 729 sequences, a set to remove duplicates. The only
  open question was turning button text into an operation.
- **Hints, part 1:** the level 1 hint was to classify each button by its
  shape. Matt first wrote a `case` for each of his own nine buttons, which
  answered part 1. The tests use other buttons, such as `[5]`, `[12]`,
  `[*11]` and `[1->8]`, so most of them failed. On request, Claude showed the
  code for a generic number button (the `isdigit()` guard). Matt made `*`,
  `/` and `->` generic himself, after a level 1 hint about the `->` indices
  being off by one.
- **Bugs the tests caught:** `/` giving floats, `[oct]` converting the wrong
  way, `//0` in place of `//10`, a global `presses` set that kept values
  between calls, and `part1` overwriting the one- and two-press sets instead
  of joining them.
- **Part 2:** a level 1 hint (at most 10,000 values, so keep going until
  nothing is new) and a short explanation of why fixed `four_presses`,
  `five_presses`, ... functions can't work (9¹⁰ ≈ 3.5 billion sequences
  at ten presses). The first version kept only the latest round. It still
  gave the right answer on the real input, for the reason in section 4. Two
  tests caught it. The `| input` fix was Matt's idea. Claude fixed its
  bracket placement at his request: `set(gen | input)` became
  `set(gen) | input`.

## 4. Why it is correct

**Part 1** checks the definition directly. Every value reachable in at most
three presses is the end of some sequence of one, two or three buttons, and
`one_press`, `two_presses` and `three_presses` together try all of them.
The value 0 itself (no presses) may or may not be in the set, but it adds 0
to the sum either way.

**Part 2.** Write *F(S)* for "every button pressed on every value in *S*".
The loop computes

```text
S₁ = one-press values
Sₖ₊₁ = Sₖ ∪ F(Sₖ)
```

- **It stops.** Each set contains the one before it, and every value is
  0–9999. A chain of growing subsets of a 10,000-element range can grow at
  most 10,000 times.
- **Nothing extra is counted.** Every value in *S₁* is one press from 0, and
  everything added later is one press from a value already found.
- **Nothing is missed.** When it stops, *F(S) ⊆ S*: no button leads
  outside the set. Any value reachable from 0 is the end of a press sequence
  whose first press lands in *S₁*, and every press after that stays inside
  *S*.

**Why the latest-round-only version still worked.** Without `| input`, the
loop kept only *F(Sₖ)*. Then a value found early is lost unless some button
leads back to it. With `[5]` alone, the rounds go `{5} → {55} → {555} →
{5555} → {5555}`, and the sum comes out as 5555 instead of 6170. The real
input has four buttons that leave 0 as 0 (`[bksp]`, `[*5]`, `[*9]`, `[/2]`).
So 0 is in every round, and each round contains the previous one: *F(Sₖ)*
includes *F({0})*, which is *S₁*, and so on up. Those buttons hid the bug.

## 5. Complexity

Let *b* be the number of buttons (9) and *V* the number of reachable values
(8,826).

- **Part 1:** `three_presses` makes 3 rule calls per triple, so the three
  functions together make 9 + 81·2 + 729·3 = **2,358** calls. That's
  O(*b*³), but small.
- **Part 2:** each round presses every button on every value found so far,
  not only the new ones. Counted on the real input: **517,995** calls to
  `part2_button_rules` over 12 rounds. The worst case is O(rounds · *V* ·
  *b*).

`bench.py`, best of 5, milliseconds:

| Phase  |     src |     ai |
| ------ | ------: | -----: |
| parse  |   0.000 |  0.004 |
| part 1 |   0.478 |  0.024 |
| part 2 | 136.225 | 14.439 |
| total  | 136.703 | 14.466 |

## 6. Comparison with `AI_src/day05.py`

The two versions use the same idea, a search over screen values, but differ
in two places: when the button text gets read, and which values get pressed
in each round.

### Buttons become functions once

```python
def make_button(label):
    match label:
        case "oct":
            return octal
        case _ if label.startswith("*"):
            k = int(label[1:])
            return lambda v: v * k
        ...

def parse_input(raw):
    return [make_button(label) for label in BUTTON_RE.findall(raw)]
```

`parse_input` returns a list of **functions**, not strings. Each one is a
`lambda` that remembers its own `k` (a *closure*). After parsing, a press is
just `press(v)`: no `match`, no slicing, no `int(...)` of the button text.
`src` does that work on every one of its 517,995 calls.

Measured per call with `timeit`, for `[*5]` on 1234: `part2_button_rules`
takes **0.21 µs** and the prebuilt function takes **0.09 µs**.

The limit is wrapped around a button in the same way, so there's one copy of
the rules instead of two:

```python
def capped(press):
    def run(v):
        w = press(v)
        return w if w <= MAX_SCREEN else v
    return run
```

`src` has `part1_button_rules` and `part2_button_rules`, which are the same
code apart from three limit checks. A fix to one has to be made to the other too. `src` also
computes each capped result twice, once to test it and once to return it.

### Only new values are pressed

```python
def reachable(buttons, max_presses=None):
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        frontier = press_all(frontier, buttons) - seen
        seen |= frontier
        presses += 1
    return seen
```

`frontier` is only the values found in the latest round. A value that's
already in `seen` has had its buttons pressed already, so pressing them again
can only find values already known. Each value is expanded once:
**79,434** button calls for part 2, against **517,995** in `src`.

The same function does part 1 with `max_presses=3`. On part 1 it makes **171**
calls, against 2,358, because it never retraces a sequence's first presses.
`three_presses` recomputes `press1` and `press2` inside the innermost loop.
Skipping values already seen is safe for "at most N presses" too: a value
first reached at depth *d* < *N* had its successors explored at depth
*d* + 1. That's a shortcut, so it is pinned by
`test_ai_pruned_search_matches_every_sequence`, which compares against every
sequence on 200 random button sets.

### Which change matters

Applying only the frontier change to `src`, with your own rule functions
(measured, not committed): part 2 goes from **136 ms to 22 ms**. Most of
the 9.4× gap is pressing every known value every round. The remaining 22 →
14 ms is the per-call string matching.

### Where your version is just as good

- **Part 1's nested loops say exactly what the statement says**: one press,
  two presses, three presses. At under half a millisecond there's nothing
  to gain, and the three functions are easy to check against the example
  list in the statement.
- **`raw.split()`** is a simpler parser than the `BUTTON_RE` regex, and
  handles CRLF just as well.
- **The `match` with guards** is the same tool `make_button` uses. The
  difference is only *when* it runs: once per button, or once per press.

### Edge cases that differ

Neither is in the real input or the statement's examples, and neither is
tested:

- **Multi-digit `[A->B]`.** `src` reads A and B as single characters,
  `n[1]` and `n[4]`. `[12->3]` makes `src` replace `1` with `>` and crash
  with `ValueError`. `AI_src` splits on `->`.
- **A five-digit number button in part 2.** `part2` starts from
  `one_press`, which uses the *part 1* rules, so the limit isn't applied
  to the first press. `[12345]` gives part 2 = 12345 in `src` and 0 in
  `AI_src`.

## 7. If I were writing this in Rust

```rust
enum Button { Append(String), Mul(u64), Div(u64), Replace(char, char), Oct, Bksp }

fn press(b: &Button, v: u64) -> u64 {
    match b {
        Button::Append(d) => if v == 0 { d.parse().unwrap() }
                             else { format!("{v}{d}").parse().unwrap() },
        Button::Mul(k) => v * k,
        Button::Div(k) => v / k,
        Button::Replace(a, c) => v.to_string().replace(*a, &c.to_string())
                                   .parse().unwrap(),
        Button::Oct => format!("{v:o}").parse().unwrap(),
        Button::Bksp => v / 10,
    }
}

fn part2(buttons: &[Button]) -> u64 {
    let mut seen = [false; 10_000];
    let mut stack = vec![0u64];
    seen[0] = true;
    while let Some(v) = stack.pop() {
        for b in buttons {
            let w = press(b, v);
            let w = if w > 9999 { v } else { w };
            if !seen[w as usize] { seen[w as usize] = true; stack.push(w); }
        }
    }
    (0..10_000u64).filter(|&v| seen[v as usize]).sum()
}
```

- **An `enum` is the parsed button.** It's `AI_src`'s "parse once" idea
  with a type: the text is read into `Mul(5)` once, and `match` checks the
  variant, not the text. The compiler checks that every
  kind of button is handled.
- **`[bool; 10_000]` instead of a `HashSet`.** The four-digit limit bounds
  every value, so a flat array indexed by the value is the set: 10 KB, no
  hashing. In embedded terms it's a 10,000-bit occupancy map. Packed as bits
  it would be 1,250 bytes.
- **Part 1 has no cap**, so in principle values can outgrow `u64`: three
  appends of a long number would. With the real input the largest part 1
  value is 999. `checked_mul`, or a `parse` that returns an error instead of
  being unwrapped, would make the limit explicit.
- **Checked:** this compiles, and gives 35332647 on the example and
  41088027 on the real buttons.
- **Order doesn't matter for part 2**, so a stack (depth-first) works as
  well as a queue. Every reachable value gets marked either way.

## 8. Possible optimization

Not needed at 14–22 ms. With the frontier change, part 2 touches each of
the 8,826 values once, which is the minimum for any search. What's left is
the cost of each press: string formatting for append, replace and oct. Those
could be done with arithmetic (`v * 10**len(d) + int(d)` for append, digit by
digit for replace), but on 79,434 calls the gain is a few milliseconds.
