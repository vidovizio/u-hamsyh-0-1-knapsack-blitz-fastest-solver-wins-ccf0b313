[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vidovizio/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vidovizio/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — exact solver

`main.py` (Python 3.13, standard library only) reads one test file from
`/input/<id>.in` and writes the exact optimal value of every case in the
batch to `/output/<id>.out`, one line per case.

## Method

Every case is guaranteed to meet at least one of four bounds, so the solver
picks, per case, the exact method that is fast under a bound the case meets:

1. Items heavier than the capacity are dropped. If the usable items' total
   weight fits the capacity, the answer is their total value.
2. With at most 30 usable items it runs meet in the middle: both halves are
   enumerated, one half is pruned to its nondominated frontier and binary
   searched for each subset of the other half.
3. Otherwise it runs a DP over capacities or a DP over values, whichever
   the case's own numbers make cheaper (`n × W` against `n × total value`).
   Both DPs move their inner loops into C-level list operations, and items
   that share a weight and value are grouped and split into 1, 2, 4, …
   bundles, which keeps repeated-item cases exact and fast.
4. A nondominated-frontier solver stands behind the dispatch as a fallback,
   so any case shape is still answered exactly.

Parsing is a single pass over the file's bytes; the usable totals the
dispatch needs are accumulated during that same pass.

## Local measurement

- Kit grade-local (dev pack): 100/100, 4 of 4 public examples passed, and
  the regrade reproduced the outputs byte for byte.
- A stress suite shaped like the hidden tests (1,500 small cases; 15,000-item
  all-fit cases; a 20,000-item case with 250 usable items; meet-in-the-middle
  cases of 26/28/30 items; a 20,000-item case at W = 60; value-DP cases of
  500 items) was cross-checked against independent reference solvers
  (textbook DP loops, brute force, a Pareto frontier): every answer matched.
- The slowest stress file took 0.14 s of wall time on this machine,
  interpreter start included, against per-file caps of 1.5–1.6 s.
- A 300-batch fuzz against brute force found no mismatch.
