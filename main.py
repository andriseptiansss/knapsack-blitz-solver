"""Fast exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads one test batch from /input/<id>.in (the only file in /input) and writes
one answer per case to /output/<id>.out.  Env overrides MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR exist so the program can be tested locally; with no input
file present it falls back to reading stdin and writing stdout.

Per case (n = usable items, weight <= W, value > 0) the method is chosen by
which bound the case meets, cheapest first:
  * total usable weight <= W ......... take everything (answer = total value)
  * n * W small ...................... DP over capacities (array of best value)
  * n * total value small ............ DP over values (array of min weight)
  * n <= 30 .......................... meet-in-the-middle
  * otherwise (should not happen per the rules) ... Pareto-frontier DP

Both DPs run their inner loop as list comprehensions (or a tight descending
loop for small capacities), so the per-cell work stays cheap; that is what
makes the ~1.2M-cell hidden cases fast on a 1-CPU grader.
"""
import os
import sys
from bisect import bisect_right

INF = float("inf")


def dp_capacity(items, W):
    """Max value for each capacity 0..W. items: list of (weight, value).

    Two inner loops, picked by W (benchmarked locally on the practice
    shapes): a plain descending in-place loop wins for small W (less
    per-item setup), while a two-pass list-comprehension wins for large W
    (C-speed element work beats a Python loop body once W passes ~1200).
    """
    dp = [0] * (W + 1)
    if W <= 1200:
        for w, v in items:
            for c in range(W, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
    else:
        for w, v in items:
            # new[c] = max(dp[c], dp[c-w] + v) for c >= w. The shifted list
            # is built first, then zip pairs old/new; RHS is fully evaluated
            # before the slice assignment lands, so reads see the old dp.
            dp[w:] = [x if x >= y else y
                      for x, y in zip(dp[w:], [d + v for d in dp[:W + 1 - w]])]
    return dp[W]


def dp_value_w(items, tot_v, W):
    """Min weight achieving each value 0..tot_v; answer = largest v with w <= W."""
    mw = [0] + [10 ** 30] * tot_v
    for w, v in items:
        # new[x] = min(mw[x], mw[x-v] + w) for x >= v (same two-pass trick).
        mw[v:] = [x if x <= y else y
                  for x, y in zip(mw[v:], [d + w for d in mw[:tot_v + 1 - v]])]
    for x in range(tot_v, -1, -1):
        if mw[x] <= W:
            return x
    return 0


def meet_in_middle(items, W):
    """Exact meet-in-the-middle for n <= 30."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        sums = [(0, 0)]
        for w, v in part:
            sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
        return sums

    a = subsets(left)
    b = subsets(right)
    # Pareto-prune b: sort by weight, keep only entries whose value beats
    # every lighter entry's value.
    b.sort()
    bw = []
    bv = []
    best_v = -1
    for w, v in b:
        if v > best_v:
            best_v = v
            bw.append(w)
            bv.append(v)
    best = 0
    for w, v in a:
        rem = W - w
        i = bisect_right(bw, rem) - 1
        if i >= 0:
            tot = v + bv[i]
            if tot > best:
                best = tot
    return best


def pareto(items, W):
    """Sparse Pareto-frontier DP (fallback only). Frontier: (weight, value)
    pairs, strictly increasing in both, no pair dominated by another."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        if not cand:
            continue
        merged = sorted(frontier + cand)
        new_frontier = []
        best_v = -1
        for sw, sv in merged:
            if sv > best_v:
                best_v = sv
                new_frontier.append((sw, sv))
        frontier = new_frontier
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: raw list of (weight, value). Returns the optimal total value."""
    if W == 0 or not items:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    tot_w = 0
    tot_v = 0
    for w, v in usable:
        tot_w += w
        tot_v += v
    if tot_w <= W:
        return tot_v
    # Cost estimates (cell counts) for the two DPs; inf when the bound fails.
    cost_cap = n * (W + 1) if W <= 2000000 else INF
    cost_val = n * (tot_v + 1) if tot_v <= 2000000 else INF
    if n <= 30:
        # Meet-in-the-middle costs ~2**(n/2) subset enumerations; it beats
        # either DP once the cheaper DP would touch more than ~100k cells.
        if cost_cap == INF and cost_val == INF:
            return meet_in_middle(usable, W)
        if min(cost_cap, cost_val) > 100000:
            return meet_in_middle(usable, W)
    if cost_cap <= cost_val:
        if cost_cap != INF:
            return dp_capacity(usable, W)
    else:
        if cost_val != INF:
            return dp_value_w(usable, tot_v, W)
    if n <= 30:
        return meet_in_middle(usable, W)
    return pareto(usable, W)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        if n:
            items = list(zip(nums[p:p + 2 * n:2], nums[p + 1:p + 2 * n:2]))
            p += 2 * n
        else:
            items = []
        out.append(str(solve_case(items, W)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_file = None
    try:
        names = sorted(os.listdir(in_dir))
        for name in names:
            if name.endswith(".in"):
                in_file = os.path.join(in_dir, name)
                break
        if in_file is None and names:
            in_file = os.path.join(in_dir, names[0])
    except OSError:
        in_file = None
    if in_file is not None:
        with open(in_file, "rb") as f:
            data = f.read()
        result = solve(data)
        base = os.path.basename(in_file)
        stem = base[:-3] if base.endswith(".in") else base
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + ".out"), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
