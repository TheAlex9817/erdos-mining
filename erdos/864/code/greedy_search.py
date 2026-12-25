#!/usr/bin/env python3
"""Independent greedy / local-maximality checks for Erdos #864 witnesses.

Two independent checks that do not use the reflected-core search:

  local-max: for every witness in results/witnesses_159_200.json, test whether
             any single element z in {1,...,n} can be added while keeping at
             most one repeated pair sum.  Every witness is locally maximal.

  random:    seeded randomised greedy construction from scratch for selected
             n.  Reports best sizes found.  This is a weak heuristic (it does
             not find the optimal sizes) and is recorded only as an
             independent lower-bound / sanity check.

Usage:
  python3 code/greedy_search.py --mode local-max
  python3 code/greedy_search.py --mode random --trials 100 --seed 864
"""
import argparse
import json
import os
import random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WITNESSES = os.path.join(ROOT, "results", "witnesses_159_200.json")


def n_repeated_sums(elements):
    a = list(elements)
    counts = Counter()
    for i, x in enumerate(a):
        for y in a[i:]:
            counts[x + y] += 1
    return sum(1 for v in counts.values() if v > 1)


def add_ok_with_state(A, sums, rep, x):
    """Return (ok, new_rep, new_sums_only) for adding x, state maintained by caller."""
    new = Counter([2 * x])
    for a in A:
        new[x + a] += 1
    bad = rep
    for s, c in new.items():
        old = sums.get(s, 0)
        if old <= 1 and old + c > 1:
            bad += 1
    return bad <= 1, bad, new


def randomized_greedy(n, rng):
    A = []
    sums = Counter()
    rep = 0
    order = list(range(1, n + 1))
    rng.shuffle(order)
    for x in order:
        ok, bad, new = add_ok_with_state(A, sums, rep, x)
        if not ok:
            continue
        for s, c in new.items():
            sums[s] += c
        # update rep after adding
        rep = sum(1 for s, c in sums.items() if c > 1)
        A.append(x)
    return sorted(A)


def local_max_mode():
    with open(WITNESSES, "r", encoding="utf-8") as f:
        records = json.load(f)["witnesses"]
    lines = []
    all_ok = True
    for rec in records:
        n = rec["n"]
        A = set(rec["elements"])
        addable = []
        for z in range(1, n + 1):
            if z in A:
                continue
            if n_repeated_sums(list(A | {z})) <= 1:
                addable.append(z)
        ok = len(addable) == 0
        all_ok = all_ok and ok
        lines.append(f"n={n} size={len(A)} addable_count={len(addable)} "
                     f"addable={addable[:10]} locally_maximal={ok}")
    lines.append(f"ALL_LOCALLY_MAXIMAL={all_ok}")
    print("\n".join(lines))
    return 0 if all_ok else 1


def random_mode(trials, seed):
    ns = [159, 160, 168, 169, 170, 180, 191, 192, 200]
    out = {"seed": seed, "trials_per_n": trials, "best": {}}
    lines = []
    for n in ns:
        rng = random.Random(seed * 1000003 + n)
        best = []
        sizes = Counter()
        for _ in range(trials):
            A = randomized_greedy(n, rng)
            sizes[len(A)] += 1
            if len(A) > len(best):
                best = A
        out["best"][str(n)] = {"size": len(best), "elements": best,
                               "size_histogram": {str(k): v for k, v in sorted(sizes.items())}}
        lines.append(f"n={n} trials={trials} best_greedy_size={len(best)} "
                     f"histogram={dict(sorted(sizes.items()))}")
        lines.append(f"  best_witness={best}")
    lines.append("NOTE: randomized greedy is far below the verified witnesses; it is not used to certify optimality.")
    print("\n".join(lines))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["local-max", "random"], required=True)
    ap.add_argument("--trials", type=int, default=100)
    ap.add_argument("--seed", type=int, default=864)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.mode == "local-max":
        raise SystemExit(local_max_mode())
    out = random_mode(args.trials, args.seed)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
