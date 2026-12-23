#!/usr/bin/env python3
"""Local search over blow-up part sizes for Erdos #128.

For base B, part sizes a (sum n) and k = floor(n/2), the exact minimum of e(S)
over k-sets is exact_min(B, a, k).  We maximize it over a and compare with the
threshold floor(n^2/50)+1.  A positive slack is a counterexample.
"""
import random, sys
from blowup_exact_min import exact_min, c5_edges, petersen_edges

def search(E, p, n, restarts, rng):
    k = n // 2
    thr = n * n // 50 + 1
    best = (-10**9, None, None)
    for r in range(restarts):
        if r == 0:
            parts = [n // p] * p
            for i in range(n % p):
                parts[i] += 1
        else:
            cuts = sorted(rng.randrange(n + 1) for _ in range(p - 1))
            parts = [b - a for a, b in zip([0] + cuts, cuts + [n])]
        cur, c = exact_min(E, p, parts, k)
        improved = True
        while improved:
            improved = False
            for i in range(p):
                for j in range(p):
                    if i == j or parts[i] == 0:
                        continue
                    parts2 = parts[:]
                    parts2[i] -= 1
                    parts2[j] += 1
                    val, cc = exact_min(E, p, parts2, k)
                    if val > cur:
                        cur, c, parts = val, cc, parts2
                        improved = True
        if cur - thr > best[0]:
            best = (cur - thr, parts[:], c)
    return best, thr

def main():
    rng = random.Random(1)
    for name, E, p, lo, hi in [("C5", c5_edges(), 5, 5, 41),
                              ("Petersen", petersen_edges(), 10, 11, 31)]:
        worst = -10**9
        for n in range(lo, hi):
            (slack, parts, c), thr = search(E, p, n, 2, rng)
            if slack > worst:
                worst = slack
                print(f"{name} n={n}: best min-threshold={slack} parts={parts} counts={c} thr={thr}", flush=True)
        print(f"{name}: worst slack found = {worst}", flush=True)

if __name__ == "__main__":
    main()
