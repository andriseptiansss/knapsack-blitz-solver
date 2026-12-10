# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/andriseptiansss/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/andriseptiansss/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Fast exact 0/1 knapsack solver in Python 3.13 (standard library only, no
network). It reads a batch of cases from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out`.

## Algorithm

No single method is fast for every case, so each case is solved by the
method its own bounds make cheap. Let `n` be the number of *usable* items
(weight ≤ W, value > 0) and `totV` / `totW` their total value / weight:

1. **All fit** — if `totW ≤ W`, take everything; the answer is `totV`.
   This alone answers the huge-`N`, huge-`W` cases in linear time.
2. **DP over capacities** — when `n × W` is the cheaper DP (≤ 2,000,000 by
   the rules): `dp[c]` = best value for capacity `c`, updated per item.
   Small `W` (≤ 1200) uses a tight descending in-place loop; larger `W`
   uses a two-pass list comprehension (`max` of the old row and the
   shifted row), which benchmarks ~2× faster than `map(max, …)` here.
3. **DP over values** — when `n × totV` is cheaper: `mw[x]` = minimum
   weight achieving value `x`; the answer is the largest `x` with
   `mw[x] ≤ W`. Same two-pass list-comprehension inner loop.
4. **Meet-in-the-middle** — when `n ≤ 30` and both DPs would touch more
   than ~100,000 cells: enumerate both halves (pruned by `W`), sort and
   Pareto-prune one half, then binary-search (`bisect`) the best partner
   for each subset of the other half.
5. **Pareto-frontier DP** — fallback only, for a case meeting none of the
   four bounds (the rules guarantee this never happens).

Items heavier than `W` and value-0 items are dropped up front — they can
never improve the answer. The second public example's second case is
answered 11, not 6: items 3+4 weigh exactly `W = 7` and are worth 5+6.

## Run it

```sh
# Grading mode (files in /input and /output):
python3 main.py

# Local test mode:
MAKEFUN_INPUT_DIR=./input MAKEFUN_OUTPUT_DIR=./output python3 main.py

# Pipe mode (no /input file present — reads stdin, writes stdout):
python3 main.py < cases.in
```

## Tests

`tests/run_tests.py` checks the four public examples byte-for-byte, hand
edge cases (N=0, W=0, all items too heavy, exact fit, value-0 items, equal
items, W=10¹⁸ all-fit, greedy-by-ratio trap), 500 random small cases and
60 random meet-in-the-middle-range cases against a brute-force enumerator,
and times large generated cases per bound (DP-capacity N=150/W=8000 and
N=20000/W=60, DP-value N=500, meet-in-the-middle n=30, all-fit N=20000,
1500 small random cases). All pass; the slowest large case runs in ~0.1 s
on this machine.

---

Entered on [make.fun](https://make.fun/?ref=5n4j6ga1&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards
