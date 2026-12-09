# Day 07 Function Guide — Lava Flows

Source: [`src/day07.py`](../../src/day07.py) ·
Comparison: [`AI_src/day07.py`](../../AI_src/day07.py) ·
Tests: [`tests/test_day07.py`](../../tests/test_day07.py) ·
Statement: [`day07.md`](day07.md)

Answers (accepted): **13156,13841** / **18726,13976**.

## 1. The problem

Each line of the input places one named location in one of three ways:

```text
A is at 10606,13707          A is at fixed coordinates
B is +17,-161 from A         B is A plus an offset
D is between E and B         D is exactly halfway between E and B
```

- **Part 1:** where is `SHOVEL`? In the example, SHOVEL needs F and C, C
  needs D, D needs E and B, and B needs A. Working back down that chain gives
  `10185,13797`.
- **Part 2:** where is `X`? The statement gives no example.

Both answers are text, `"x,y"`, the way AoC takes them.

### What the real input looks like

- 786 lines, 868 distinct names.
- **608** names have a line of their own. The other **260** only ever appear
  inside other lines.
- **174** names are defined on **more than one line**: `NG is +60,-323 from
  TD` and `NG is +60,-323 from FGVM`, for example.
- One location, `QNMVM`, is halfway between two points whose y-coordinates add
  up to an odd number, so its y is **13292.5**. Nothing asked for depends on
  it.

### The trick in part 2

Follow `X` forwards and you reach `PHJDF`, which has no line of its own:

```text
X is -39,+224 from QRVB
QRVB is between PHJDF and KBH
KBH is +54,+10 from NNHDMS
```

`PHJDF` and `NNHDMS` are only mentioned, never defined. Using the lines
backwards doesn't get you there either. Repeatedly solving any line that has
exactly one unknown (forwards or backwards) stalls with 333 locations known,
none of them X. Every remaining line has two or more unknowns.

What does work is treating every line as an **equation**. A pair of lines can
say together what neither says alone:

```text
NG_x == TD_x   + 60
NG_x == FGVM_x + 60        →   TD_x == FGVM_x
```

All 786 lines together pin X down exactly, and only all of them together do.

## 2. Representation

- **Part 1:** `locations: dict[str, tuple[str, ...]]`, name → that name's
  instruction, such as `('B', 'from', '+17,-161', 'A')`. Numbers stay as text
  until they're used. A name with two lines keeps only the last one (see
  section 6, edge cases).
- **Part 2:** `instructions: list[tuple[str, ...]]`, every line, so nothing is
  overwritten. Then two dicts of Z3 unknowns, `xs` and `ys`, name → `Real`,
  one pair for each of the 868 names.

## 3. Function walkthrough

### `parse_input(raw) -> list[str]`

The stub's line splitter. `splitlines()` treats `\r\n` as one break, so CRLF
input never leaves `\r` on a number (`test_crlf_input`).

### `parse_line(line) -> (name, instruction)`

Splits on the first `" is "`: `"B is +17,-161 from A"` → `("B", "+17,-161
from A")`. The `1` in `split(" is ", 1)` stops after the first match.

### `parse_instruction(instruction) -> tuple`

Tags the instruction with its kind:

| text | result |
|---|---|
| `at 10606,13707` | `('at', '10606,13707')` |
| `+17,-161 from A` | `('from', '+17,-161', 'A')` |
| `between E and B` | `('between', 'E', 'B')` |

Names are all capitals, so looking for a lowercase `"from "` can't be
confused by a name.

### `locate(name, locations) -> (x, y)` (part 1)

*Claude wrote this with the `at` and `from` cases, at Matt's request; Matt
wrote the `between` case.* It's recursive: each call either returns at an
`at` line, or calls itself on the locations the instruction refers to.

```text
locate("D")  needs E and B
  locate("E")  -> at          -> (10379, 13888)
  locate("B")  -> from A      -> needs A
    locate("A")  -> at        -> (10606, 13707)
  B = (10606 + 17, 13707 - 161) = (10623, 13546)
D = halfway between (10379, 13888) and (10623, 13546) = (10501, 13717)
```

`int("+17")` is 17 and `int("-161")` is −161, so the sign needs no special
handling. Midpoints use `// 2`.

### `part1(parsed) -> str`

Builds `locations`, then calls `locate("SHOVEL", locations)` and formats the
pair. On the real input that's **149** calls to `locate`.

Part 1 never looks at a location SHOVEL doesn't need. That's why the
example's `G is +0,-0 from H`, where nothing defines H, never causes a
problem.

### `part2(parsed) -> str`

*Claude wrote the three steps at Matt's request, one at a time, after
showing the Z3 basics on unrelated equations.* Matt built `instructions` (a
list, so duplicate lines survive).

**Step 1: unknowns.** For each line, collect the names in it (`[0]` for
`at`; `[0]` and `[3]` for `from`; `[0]`, `[2]` and `[3]` for `between`), and
create `Real(f"{n}_x")` and `Real(f"{n}_y")` the first time each one is seen.
868 names.

**Step 2: constraints.** One per line per axis, 1,572 in total:

| line | x constraint |
|---|---|
| `A is at 10606,13707` | `A_x == 10606` |
| `B is +17,-161 from A` | `B_x == A_x + 17` |
| `D is between E and B` | `2 * D_x == E_x + B_x` |

None of these says which side is unknown. `B_x == A_x + 17` works whether A
is known or B is, which is exactly what following instructions forwards
couldn't do.

**Step 3: solve.** `s.check()` must return `sat`, and `s.model()` gives one
solution, from which `.as_fraction()` reads X. A model is only *one*
solution, so the code then adds `Or(X_x != x, X_y != y)` and checks again.
`unsat` means no other position for X is possible. Last, it checks that both
coordinates are whole numbers.

`Real` rather than `Int` matters. With `Int`, `QNMVM`'s line, `2·QNMVM_y =
26585`, has no solution, so the whole system would be `unsat`, even though X
doesn't depend on it.

### How the solution got here

- **Part 1:** Matt wrote the parser himself. He recognised the pattern and
  asked which earlier puzzle it resembled: AoC 2015 day 7 ("Some Assembly
  Required") and 2022 day 21 ("Monkey Math"). He then read his own 2015 Rust
  solution (recursive lookup with a memo) and asked for code for the next
  step. Claude wrote `locate` with `at` and `from`, and Matt added `between`.
- **Part 2:** Matt found the `KeyError` on `PHJDF` and worked out that it is
  only ever mentioned, never defined. Then:
  - a level 1 hint: a line tells you about every location in it, not only
    the one it's named after;
  - a review of his idea of storing reversed `from` entries in the dict. It
    can't store more than one entry per name, a reversed `between` isn't one
    of the three kinds, and recursion goes round in a loop;
  - a level 2 hint: treat each line as an equation and solve them as a
    system. One line at a time stalls on this input;
  - fixing the overwriting dict, which was Matt's own change, to a list;
  - Reddit suggested a "SAT solver" (really an SMT solver, Z3). Claude
    showed the Z3 basics on toy equations, then wrote the three steps of
    `part2` at Matt's request.

## 4. Why it is correct

**Part 1.** `locate` computes each location from exactly the line that
defines it, so if it returns, the answer satisfies every line it used. It
returns because the input's SHOVEL chain never revisits a location: it
bottoms out at `at` lines after 149 calls. A cycle would end in
`RecursionError`, not a wrong answer.

**Part 2.** Each instruction is an exact linear statement about coordinates,
and x and y never mix, so the input is two independent systems of linear
equations. Z3 solves linear arithmetic over the reals exactly. If it says
`sat`, every line holds in the model. If, with "X is somewhere else" added,
it says `unsat`, then every solution of the system puts X in the same place.
So the answer depends only on the lines, not on how Z3 happened to find it.

`AI_src` reaches the same X by elimination, an independent method. Both are
checked against the hand-built cases in the tests, including the ones that
need two lines together (`test_part2_two_lines_needed_together`,
`test_part2_two_betweens_of_the_same_pair`,
`test_part2_same_offset_from_two_bases`).

## 5. Complexity

Let L be the number of lines (786) and N the number of names (868).

- **Part 1:** one `locate` call per step down the chain: 149 calls. With no
  memo, a location reached by two routes is computed twice, which could grow
  exponentially on a deep enough `between` tree. On this input it doesn't.
- **Part 2:** building the model is O(L) Python calls into Z3. Solving is up
  to Z3. Timed by phase (best of 3): creating unknowns **8 ms**, adding
  constraints **44 ms**, `check` **29 ms**, uniqueness check **28 ms**.
  Over a third of the time is the Python side building expressions.

`bench.py`, best of 5, milliseconds:

| Phase  |     src |     ai |
| ------ | ------: | -----: |
| parse  |   0.044 |  0.918 |
| part 1 |   0.431 | 36.421 |
| part 2 | 112.487 | 36.003 |
| total  | 112.962 | 73.341 |

## 6. Comparison with `AI_src/day07.py`

### One solver for both parts, by hand

`AI_src` turns every line into an equation, the same table as step 2, and
solves each axis by **Gauss–Jordan elimination over `fractions.Fraction`**:

```python
def equation(ins, axis):
    match ins:
        case At(name, xy):           return {name: 1}, xy[axis]
        case From(name, offset, base): return {name: 1, base: -1}, offset[axis]
        case Between(name, a, b):    return {name: 2, a: -1, b: -1}, 0   # (merged if a == b)
```

`solve_axis` takes the equations one at a time:

1. substitute every unknown already used as a pivot;
2. if nothing is left, the equation added no new information (or
   contradicts the others, which raises);
3. otherwise, its first unknown becomes a new pivot: scale it to 1 and
   remove it from every earlier row.

The rows stay fully reduced, so a row with only its pivot left is that
unknown's value, and no choice of the free unknowns can change it. That's the
same guarantee as Z3's second `check`, built into the method. On each axis
**622** of the 868 names come out fixed, including X. `QNMVM`'s y comes out
as `26585/2`: `Fraction` keeps the half exactly, and nothing is rounded.

**What it buys:** no dependency, and every step can be inspected. It's the
same arithmetic you'd do by hand for simultaneous equations.

**What it costs:** more code than the three Z3 steps, and the code is easy to
get subtly wrong (forgetting to drop zero coefficients, or to reduce earlier
rows). The tests caught nothing here, but they're the only safety net.

### Speed

- **Part 2:** `ai` 36 ms against `src` 112 ms. Each `solve_axis` takes
  about 18 ms. Z3 is a general solver, and the Python-to-Z3 calls that build
  the model cost 52 ms before it starts solving.
- **Part 1:** your recursion is **85× faster** (0.43 ms against 36 ms). It
  only follows the 149 steps SHOVEL needs. `AI_src` solves the whole system
  for one location, and solves it again in part 2. Sharing one solve between
  the parts would save one of the two 36 ms solves.

### Where your version is clearer

- **`locate` reads like the statement.** At, offset, halfway: one `if` each,
  and the recursion follows the chain the statement walks through.
- **The Z3 constraints are the equations as written**, `2 * D == E + B`.
  There's no matrix or pivot to keep track of. For a one-off puzzle, letting
  a solver do the algebra is a perfectly good engineering choice.
- **String tags** (`'at'`, `'from'`, `'between'`) do the same job as
  `AI_src`'s three dataclasses. The dataclasses add type checking and
  `match` patterns, but no extra behaviour.

### Edge cases that differ

None of these occurs in the real input or the tests:

- **A duplicate line that SHOVEL needs.** Part 1 keeps only the last line
  for each name. With `SHOVEL is at 5,7` followed by `SHOVEL is +1,+1 from
  M`, `src` raises `KeyError: 'M'` (run and checked). `AI_src` uses both
  lines and returns `5,7`.
- **A half-coordinate on SHOVEL's path.** `// 2` rounds down without
  warning: SHOVEL halfway between `0,0` and `1,1` gives `0,0` in `src`
  (checked). `AI_src` raises, because the true position is `1/2,1/2`.

## 7. If I were writing this in Rust

Part 1, your recursion, with the instruction as an `enum`:

```rust
enum Instr<'a> {
    At(i64, i64),
    From(i64, i64, &'a str),
    Between(&'a str, &'a str),
}

fn locate(name: &str, map: &HashMap<&str, Instr>,
          memo: &mut HashMap<String, (i64, i64)>) -> (i64, i64) {
    if let Some(&p) = memo.get(name) { return p; }
    let p = match map[name] {
        Instr::At(x, y) => (x, y),
        Instr::From(dx, dy, base) => {
            let (x, y) = locate(base, map, memo);
            (x + dx, y + dy)
        }
        Instr::Between(a, b) => {
            let (x1, y1) = locate(a, map, memo);
            let (x2, y2) = locate(b, map, memo);
            ((x1 + x2).div_euclid(2), (y1 + y2).div_euclid(2))
        }
    };
    memo.insert(name.to_string(), p);
    p
}
```

- **`&'a str` borrows names from the input text.** No `String` is allocated
  per name, and the lifetime `'a` says the map can't outlive the input it
  points into. Python's tuples of strings copy nothing either, but nothing
  checks that for you.
- **`div_euclid(2)`** matches Python's `// 2` for negative numbers too. Plain
  `/` in Rust rounds towards zero, so `-3 / 2` is `-1`, while `-3 // 2` in
  Python is `-2`.
- **`"+17".parse::<i64>()` is `Ok(17)`.** Rust accepts a leading `+`, just as
  `int()` does.
- **The memo** is your 2015 `Circuit::memo`. It's not needed for this input,
  but it guards against a `between` tree that revisits locations.
- **Part 2 in Rust:** the `z3` crate binds the same library, so the three
  steps translate almost line for line. For no dependency, `AI_src`'s
  elimination works in Rust with a small rational type: two `i64`s reduced by
  gcd on each operation.
- **Checked:** this compiles (with a parser that fills the map), and gives
  `(10185, 13797)` on the example and `(13156, 13841)` on the real input.

## 8. Possible optimization

For `src` part 2, most of the 112 ms is fixed cost around the solve: building
1,572 Z3 expressions from Python, then solving a second time for the
uniqueness check. Neither is worth changing for a one-off answer. If the
check had to run often, `AI_src`'s elimination gives uniqueness with no second
solve.
