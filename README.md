# makefun-knapsack-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/meomuop21/makefun-knapsack-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/meomuop21/makefun-knapsack-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact, fast 0/1 knapsack solver in pure Python 3.13 (standard library only), built for make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty, $2 in USDC. It reads a batch of cases from `/input/<id>.in` and writes one optimal value per case to `/output/<id>.out`.

## How it works

Every case meets at least one of the four bounds in the rules, and the solver picks the cheapest exact method per case:

- **All usable items fit** (`total weight <= W`): answer is the sum of values — O(n).
- **DP over capacities** (`n * W` small): classic DP, written with list comprehensions (measured ~2x faster than `map(max, ...)` and faster than explicit loops on large W; an explicit loop is used for tiny W where slice copies dominate).
- **DP over values** (`n * total value` small): `dp[v] = min weight` for exact value `v`, mirrored the same way.
- **Meet in the middle** (`n <= 30`, neither DP cheap): Pareto-pruned subset lists per half, pruned after every item and combined with one two-pointer pass.
- **Pareto-frontier DP** as an exact fallback for anything else.
- Before a DP, items sharing a weight are reduced to the `W // w` highest-valued ones (a feasible set holds at most that many of weight `w`) — this cuts the N = 20,000, W = 60 case from 20,000 items to ~261 with the identical optimum.

Only unusable items are dropped (weight `> W`, or value `0`, which can never help). Dominated items are deliberately *not* dropped: e.g. items `(1, 100)` and `(1, 99)` with `W = 2` have optimum `199` using both, so dropping the dominated one would be wrong.

## Run it

```sh
python3 main.py
```

Local testing: `python3 main.py <input-file> <output-file>`.

## Verification

- All 4 public kit examples pass.
- 1,000 random small cases checked against brute force (all subsets), plus 3,000 more in an independent review — 0 mismatches; 16 hand-made edge cases — 0 mismatches.
- 10 generated hidden-style test batches (1,500 small cases; 15,000-item all-fit cases; N = 20,000 with W = 60 and W = 4,000; meet-in-the-middle n = 26/28/30; N = 150 with W = 8,000; N = 500 with values 1–4; 40 mixed cases; 20 practice-like cases) all pass, each in 0.03–0.16 s locally (caps are 1.0–1.6 s; the grader runs ~4–5× slower, so the margin is thinnest on the N = 500, values 1–4 test at ~0.16 s).
- The two v2 speed-ups were each verified separately: the weight-reduction against brute force (100 trials) and an independent Pareto reference (40 trials, n = 200–250); the incremental Pareto prune against the v1 meet-in-the-middle on 12 random/correlated n = 26–30 cases — 0 mismatches.
- Peak memory ~15 MB locally (limit 1,024 MB); two runs on the same input produce byte-identical output.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
