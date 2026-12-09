# AoC 2026 Summary

**Part 1 / Part 2 columns hold submitted, accepted answers** -- the same values
as `LOCKED` in `tests/test_dayNN.py`. A day whose answers have not been accepted
by adventofcode.com stays blank, whatever the code currently prints.

**Parse / P1 / P2 / Total are milliseconds** from `bench.py`, best of 5 on the
real input, for Matt's `src/dayNN.py`, recorded when the day was finished.
Total is the sum of the three bests. `AI_src` timings go in each guide's
comparison section, not here. `bench.py` skips a day until both parts are
written, so a 🟡 row has no timings.

AoC 2026 has 12 puzzles (Dec 1-12). Day 0 is a tutorial dry run (AoC 2019
day 1), not an AoC 2026 puzzle. It is here to prove the pipeline end to end:
module, comparison module, tests against both, locked answers, bench.

Status: ✅ both answers accepted · 🟡 in progress: code written, not every answer accepted yet · ⬜ not started.

| Day | Puzzle | Status | Part 1 | Part 2 | Parse | P1 | P2 | Total | Notes |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 00 | [The Tyranny of the Rocket Equation](day00.md) | ✅ | 3481005 | 5218616 | 0.010 | 0.007 | 0.067 | 0.085 | Dry run; [guide](day00_function_guide.md). Part 1 sums `mass // 3 - 2`; part 2 iterates that on its own output until a step is no longer positive. `AI_src` version uses a generator for the chain. |
| 01 | [Dusty Shed](day01.md) | ✅ | 11420235 | 54025476 | 0.088 | 0.142 | 0.142 | 0.372 | [Guide](day01_function_guide.md). Tally ID counts in a dict; part 1 multiplies the 3 most common IDs (`nlargest`), part 2 the 3 least common (`nsmallest`). Input is built with no tie at either cut (pinned by a test). `AI_src` counts once in parse with `Counter`; src tallies per part, which is most of its time. |
| 02 | [Fulminating Farmland](day02.md) | ✅ | 3926 | 6259 | 0.001 | 0.056 | 0.046 | 0.102 | [Guide](day02_function_guide.md). Part 1 walks the program with a 6×6 distance table. Part 2 uses every color in the fixed order r, v, b, g, y, o (pinned against a move-by-move simulation of the rule) and scores each block as `count*6 - skip` from the counts alone. Input has no `b`, which hid a missing-color bug from the real input. `AI_src` rebuilds the rearranged program and walks it, about 2× slower. |
| 03 | [Foggy Forest](day03.md) | ✅ | 334 | 1620 | 0.649 | 108.709 | 14668.809 | 14778.167 | [Guide](day03_function_guide.md). Each pair of trees is a candidate side; the other two corners are the side turned 90° (`(dx, dy) -> (-dy, dx)`). Part 1 uses same-row pairs only, looking down; part 2 uses all 1.13 M pairs and halves the count, since each square is found by exactly two of its sides (pinned on random grids). Lookups are `[x, y] in` a 1,504-item list: a set of tuples takes part 2 from 14.7 s to 0.09 s with the same algorithm. `AI_src` uses a frozenset and a `dx > 0` filter (each square found once), 0.10 s total. |
| 04 | [Perilous Pier](day04.md) | ✅ | 7893 | 1995 | 0.174 | 3.042 | 1.844 | 5.060 | [Guide](day04_function_guide.md). k instructions split a barcode into k groups (position i goes to i % k); k works when no group holds two different known colours, and k = length always works. Try k = 1, 2, ... and take the first that fits. Part 2 runs the same search on all 3,978 lines joined (20,000 chars, answer 1995). Comparing each char with the group's *first* char let a leading `?` hide clashes; tracking the first *known* colour fixed it (level 4 hint). `AI_src` checks `len(set(barcode[g::k]) - {'?'}) <= 1`, about 2× slower: idiom overhead on short lines and no early exit inside a group. |
| 05 | [Rhythmic Factory](day05.md) | ✅ | 18798 | 41088027 | 0.000 | 0.478 | 136.225 | 136.703 | [Guide](day05_function_guide.md). Microwave buttons (append, `*`, `/`, `A->B`, `oct`, `bksp`) applied to a screen starting at 0. Part 1 tries all 9 + 81 + 729 press sequences and sums the distinct results. Part 2 caps the screen at 4 digits, so at most 10,000 values: press every button on every value found, merge, repeat until nothing is new (12 rounds, 8,826 values). A latest-round-only version still got the right answer because four buttons map 0 to 0; the tests caught it. `AI_src` parses buttons into functions once and expands only new values: 79 k button calls vs 518 k, 14.5 ms vs 136.7 ms (frontier alone takes src to 22 ms). |
| 06 | [Obscured Airfield](day06.md) | ✅ | 1298 | 44,57 | 0.077 | 0.927 | 1.481 | 2.485 | [Guide](day06_function_guide.md). Wiring list of a 41×41 grid; corners have 2 wires, sides 3, interior 4. Part 1 walks from a corner half a side, turns in, walks half again: "straight ahead" is the neighbour that shares only the current light with the previous one (38 steps). Part 2 places every light at (row, col) (row 0 walked straight, each later light the one unplaced neighbour of the light above), then tries the 8 orientations (swap, mirror x, mirror y), taking the shift from light 1 and checking lights 2 and 3. Claude wrote `create_all_rows` and the orientation search on request; Matt found x = 60 − row, y = col + 26 by hand. `AI_src` reads (row, col) off BFS distances from two corners; slower for part 1 (places all 1,681 lights vs walking 40), 3.96 ms total. |
| 07 | [Lava Flows](day07.md) | ✅ | 13156,13841 | 18726,13976 | 0.044 | 0.431 | 112.487 | 112.962 | [Guide](day07_function_guide.md). Named locations: `at x,y`, an offset `from` another, or `between` two others. Part 1 follows SHOVEL's chain recursively (`locate`, 149 calls; same shape as AoC 2015 day 7). Part 2's X depends on names no line defines (260 of 868 are only mentioned, 174 are defined twice), and solving one line at a time stalls at 333 known; every line becomes an equation per axis and Z3 solves all 1,572 at once, with a second check that X is unique. `Real`, not `Int`: one unrelated location is at y = 13292.5. Claude wrote `locate`'s at/from cases and part 2's three Z3 steps on request. `AI_src` does Gauss-Jordan elimination over `Fraction`, no Z3: 36 ms per part (src part 1 is 85× faster; src part 2 is 3× slower). |
| 08 | (unlocks Dec 8) | ⬜ |  |  |  |  |  |  |  |
| 09 | (unlocks Dec 9) | ⬜ |  |  |  |  |  |  |  |
| 10 | (unlocks Dec 10) | ⬜ |  |  |  |  |  |  |  |
| 11 | (unlocks Dec 11) | ⬜ |  |  |  |  |  |  |  |
| 12 | (unlocks Dec 12) | ⬜ |  |  |  |  |  |  |  |
