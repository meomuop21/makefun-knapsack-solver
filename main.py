"""Exact 0/1 knapsack solver for make.fun's "0/1 Knapsack Blitz".

Reads the batch from /input/<id>.in (the only file in /input) and writes
one optimal value per case to /output/<id>.out.  Standard input is closed
and standard output is not read, so all I/O is through those files.
(When /input does not exist, e.g. local testing, it falls back to
argv[1]/stdin and argv[2]/stdout.)

Per case it picks the cheapest exact method for the bound that case
meets (see RULES.txt: every case meets at least one of four bounds):

  * all usable items fit            -> sum of values (O(n))
  * n * W small                     -> DP over capacities
  * n * total_value small           -> DP over values (min weight)
  * n <= 30 and neither DP is cheap -> meet in the middle
  * anything else (should not occur)-> Pareto-frontier DP (always exact)

Two speed-ups over v1, both exactness-preserving (verified against
brute force / an independent Pareto reference):
  * before a DP, items sharing a weight are reduced to the W//w
    highest-valued ones (a feasible set holds at most W//w of them);
  * meet in the middle prunes the Pareto frontier after every item
    instead of enumerating all 2**(n/2) subsets, and combines the
    halves with one two-pointer pass.

Only the Python standard library is used.  No item is ever dropped
except items heavier than W (never usable) and items of value 0
(taking one never helps: weight >= 1, value 0).  Note that "dominated"
items must NOT be dropped: e.g. items (1,100) and (1,99) with W=2 have
optimum 199 using both, so dropping the dominated (1,99) would be
wrong.  The DPs below are therefore run over every usable item.
"""

import os
import sys
from operator import itemgetter

INF = 1 << 62


def dp_weight(items, W):
    """Best value for each capacity 0..W. items: list of (w, v).
    List comprehensions beat map/max and explicit loops here on the
    large-W cases (measured); for W <= 512 the explicit loop wins by
    avoiding a slice copy per item, so it is used there."""
    dp = [0] * (W + 1)
    if W <= 512:
        for wi, vi in items:
            for cap in range(W, wi - 1, -1):
                nv = dp[cap - wi] + vi
                if nv > dp[cap]:
                    dp[cap] = nv
        return dp[W]
    for wi, vi in items:
        dp[wi:] = [a if a >= b else b
                   for a, b in zip(dp[wi:], [x + vi for x in dp[:W + 1 - wi]])]
    return dp[W]


def dp_value(items, W, tot_v):
    """dp[v] = min weight achieving exactly value v; answer is the
    largest v with dp[v] <= W. Same shape as dp_weight, mirrored."""
    dp = [INF] * (tot_v + 1)
    dp[0] = 0
    if tot_v <= 128:
        for wi, vi in items:
            for v in range(tot_v, vi - 1, -1):
                nw = dp[v - vi] + wi
                if nw < dp[v]:
                    dp[v] = nw
    else:
        for wi, vi in items:
            dp[vi:] = [a if a <= b else b
                       for a, b in zip(dp[vi:], [x + wi for x in dp[:tot_v + 1 - vi]])]
    for v in range(tot_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _prune(pairs):
    """Sort by weight; keep, per weight, only the largest value, and
    only pairs whose value strictly beats every lighter pair. The
    result is the Pareto frontier: weights ascending, values strictly
    increasing."""
    pairs.sort()
    out = []
    best = -1
    i = 0
    n = len(pairs)
    while i < n:
        w = pairs[i][0]
        v = pairs[i][1]
        i += 1
        while i < n and pairs[i][0] == w:
            if pairs[i][1] > v:
                v = pairs[i][1]
            i += 1
        if v > best:
            out.append((w, v))
            best = v
    return out


def _pareto(items, W):
    """All (weight, value) pairs of a set that no other pair beats,
    sorted by weight with strictly increasing value. Pruned after
    every item: the frontier after each item is identical to pruning
    once at the end, but the list stays frontier-sized throughout
    instead of growing to 2**len(items)."""
    pairs = [(0, 0)]
    for wi, vi in items:
        pairs += [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
        pairs = _prune(pairs)
    return pairs


def meet_in_middle(items, W):
    """Exact meet in the middle for n <= ~36."""
    half = len(items) // 2
    left = _pareto(items[:half], W)
    right = _pareto(items[half:], W)
    # Both frontiers are weight-ascending; as the left weight grows the
    # remaining capacity only shrinks, so the best right index only
    # moves down: one linear two-pointer pass instead of a binary
    # search per left pair.
    best = 0
    j = len(right) - 1
    for w, v in left:
        rem = W - w
        while j >= 0 and right[j][0] > rem:
            j -= 1
        if j >= 0:
            tot = v + right[j][1]
            if tot > best:
                best = tot
    return best


def _reduce_by_weight(items, W):
    """Drop items that can never be in an optimal set: for each weight
    w, a feasible set holds at most W//w items of that weight, so only
    the W//w highest-valued ones can ever be used (exchange argument:
    swap any t items of weight w for the t highest-valued ones, same
    weight, value not smaller). Preserves the exact optimum. Weight-0
    items (excluded by the rules) pass through unchanged."""
    groups = {}
    for w, v in items:
        if w == 0:
            continue
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    out = [(0, v) for w, v in items if w == 0]
    for w, vs in groups.items():
        k = W // w
        if k >= len(vs):
            out.extend((w, v) for v in vs)
        else:
            vs.sort(reverse=True)
            out.extend((w, v) for v in vs[:k])
    return out


def frontier_dp(items, W):
    """Sparse Pareto-frontier DP. Exact fallback: keeps, after each
    item, every (weight, value) pair no other pair beats."""
    frontier = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in frontier if w + wi <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for w, v in merged:
            if v > best:
                new.append((w, v))
                best = v
        frontier = new
    return frontier[-1][1]


def solve_case(items, W):
    """items: list of (weight, value) (unfiltered). Returns the
    optimal total value."""
    items = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(items)
    if n == 0 or W == 0:
        return 0
    getw = itemgetter(0)
    getv = itemgetter(1)
    tot_w = sum(map(getw, items))
    if tot_w <= W:
        return sum(map(getv, items))
    tot_v = sum(map(getv, items))
    if n == 1:
        return items[0][1]
    # Drop provably useless items (same weight, dominated values) when
    # there are enough items for the grouping to pay for itself; the
    # optimum is unchanged, but n and tot_v shrink for method choice.
    if n >= 200:
        items = _reduce_by_weight(items, W)
        n = len(items)
        tot_v = sum(map(getv, items))
    cost_w = n * (W + 1)
    cost_v = n * (tot_v + 1)
    # The rules guarantee n*W <= 2,000,000 or n*tot_v <= 2,000,000
    # (or n <= 30, or all fit) for every case, so a DP inside the
    # 2.5M-cell cap is always available when its bound holds. The cap
    # only diverts off-guarantee cases to meet-in-the-middle instead
    # of running a huge DP (e.g. n=30, W=10^6, values ~10^9).
    if cost_w <= cost_v:
        if cost_w <= 2500000:
            return dp_weight(items, W)
        if n <= 36:
            return meet_in_middle(items, W)
        return frontier_dp(items, W)
    if cost_v <= 2500000:
        return dp_value(items, W, tot_v)
    if n <= 36:
        return meet_in_middle(items, W)
    return frontier_dp(items, W)


def solve(data):
    """data: flat list of ints. Returns the list of answers."""
    if not data:
        return []
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        if n == 0:
            out.append(0)
            continue
        items = []
        ap = items.append
        for _ in range(n):
            ap((next(it), next(it)))
        out.append(solve_case(items, W))
    return out


def main():
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        if not names:
            return
        in_path = os.path.join(in_dir, names[0])
        with open(in_path, "rb") as f:
            data = list(map(int, f.read().split()))
        answers = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        stem = os.path.splitext(names[0])[0]
        with open(os.path.join(out_dir, stem + ".out"), "w") as f:
            f.write("\n".join(map(str, answers)))
            if answers:
                f.write("\n")
        return
    # Local-testing fallback only; the grader always uses /input.
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            data = list(map(int, f.read().split()))
    else:
        data = list(map(int, sys.stdin.buffer.read().split()))
    answers = solve(data)
    text = "\n".join(map(str, answers))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            f.write(text + ("\n" if answers else ""))
    else:
        sys.stdout.write(text + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
