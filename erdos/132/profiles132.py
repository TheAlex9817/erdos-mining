#!/usr/bin/env python3
"""Erdos #132: exact structural analysis.

Every n-point set always has its diameter as a 'rare' distance (Hopf-Pannwitz:
m(diameter) <= n). A counterexample to the first question has EXACTLY one rare
class. For such a set with k distinct distances and class multiplicities
m1..mk (one <= n, the rest >= n+1):

    C(n,2) = sum mi  =>  k-1 <= (C(n,2)-1)/(n+1)  =>  k <= kmax(n)

so a counterexample is a k-distance set with k close to the maximum possible.
"""
from math import comb


def kmax(n):
    return (comb(n, 2) - 1) // (n + 1) + 1


def profiles(n, kmax_known=None):
    """All multiplicity profiles (one class <= n, rest >= n+1) with k <= kmax."""
    T = comb(n, 2)
    K = kmax(n) if kmax_known is None else kmax_known
    out = []
    for k in range(1, K + 1):
        # one rare class r in [1..n], k-1 classes >= n+1, sum T
        r_max = T - (k - 1) * (n + 1)
        if r_max < 1:
            continue
        r_max = min(r_max, n)
        # enumerate non-rare parts >= n+1 with sum T - r
        for r in range(1, r_max + 1):
            rest = T - r
            parts = []
            def rec(remaining, slots, floor, acc):
                if slots == 0:
                    if remaining == 0:
                        parts.append(tuple(acc))
                    return
                # remaining >= slots*floor
                if remaining < slots * floor:
                    return
                for v in range(floor, remaining // slots + 1):
                    rec(remaining - v, slots - 1, floor, acc + [v])
            if k == 1:
                if rest == 0:
                    parts.append(())
            else:
                rec(rest, k - 1, n + 1, [])
            for p in parts:
                out.append(tuple(sorted((r,) + p, reverse=True)))
    # unique
    return sorted(set(out))


if __name__ == "__main__":
    print(f"{'n':>3} {'C(n,2)':>6} {'kmax':>5}  forced-profile summary")
    for n in range(4, 21):
        T = comb(n, 2)
        K = kmax(n)
        ps = profiles(n)
        ks = sorted({len(p) for p in ps})
        rmins = min(p[-1] for p in ps) if ps else None
        rmaxs = max(p[-1] for p in ps) if ps else None
        tight = [p for p in ps if len(p) == K]
        ex = tight[0] if tight else (ps[0] if ps else None)
        print(f"{n:>3} {T:>6} {K:>5}  k in {ks}, rare class r in [{rmins},{rmaxs}], "
              f"{len(ps)} profiles; widest-k example {ex}")
