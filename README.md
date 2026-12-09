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
- **Meet in the middle** (`n <= 30`, neither DP cheap): Pareto-pruned subset lists per half, combined with binary search.
- **Pareto-frontier DP** as an exact fallback for anything else.

Only unusable items are dropped (weight `> W`, or value `0`, which can never help). Dominated items are deliberately *not* dropped: e.g. items `(1, 100)` and `(1, 99)` with `W = 2` have optimum `199` using both, so dropping the dominated one would be wrong.

## Run it

```sh
python3 main.py
```

Local testing: `python3 main.py <input-file> <output-file>`.

## Verification

- All 4 public kit examples pass.
- 600 random small cases checked against brute force (all subsets), 120 medium cases against a textbook DP, 11 hand-made edge cases — 0 mismatches.
- 11 generated hidden-style test batches (1,500 small cases; 15,000-item all-fit cases; N = 20,000 with W = 60 and W = 4,000; meet-in-the-middle n = 26/28/30; N = 150 with W = 8,000; N = 500 with values 1–4) all pass, each in 0.05–0.17 s locally (caps are 1.0–1.6 s).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
