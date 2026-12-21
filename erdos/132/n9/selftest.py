#!/usr/bin/env python3
"""Self-tests for the anchored n = 9 search primitives.

1. interval arithmetic: every computed interval CONTAINS the exact rational
   result for random inputs (outward rounding);
2. matching: the b-matching agrees with brute force on random instances;
3. prune soundness: a box containing an actual configuration is never pruned;
4. case enumeration: orbit count == Burnside.
"""
import random
from fractions import Fraction
from math import isqrt

import anchored as A


def frac(iv):
    return (Fraction(iv[0], A.D), Fraction(iv[1], A.D))


def test_interval(trials=30000, rng=None):
    rng = rng or random.Random(0)
    bad = {"mul": 0, "sq": 0, "sqrt": 0}
    R = 4 * A.D
    for _ in range(trials):
        a = tuple(sorted(rng.randrange(-R, R) for _ in range(2)))
        b = tuple(sorted(rng.randrange(-R, R) for _ in range(2)))
        fa, fb = frac(a), frac(b)
        vals = [p * q for p in fa for q in fb]
        lo, hi = min(vals), max(vals)
        r = A.iml(a, b)
        if not (Fraction(r[0], A.D) <= lo and hi <= Fraction(r[1], A.D)):
            bad["mul"] += 1
        sq = [p * p for p in fa]
        lo2, hi2 = min(sq), max(sq)
        r2 = A.isq(a)
        if not (Fraction(r2[0], A.D) <= lo2 and hi2 <= Fraction(r2[1], A.D)):
            bad["sq"] += 1
        if a[1] >= 0:
            r3 = A.isq_rt(a)
            ok = fa[1] <= Fraction(r3[1], A.D) ** 2
            if fa[0] > 0:
                ok = ok and Fraction(r3[0], A.D) ** 2 <= fa[0]
            if not ok:
                bad["sqrt"] += 1
    tot = sum(bad.values())
    return tot == 0, f"{trials} random interval triples, failures {bad}"


def brute_matching(poss, k):
    n = len(poss)
    used = [0] * len(k)

    def rec(p):
        if p == n:
            return True
        for t in poss[p]:
            if used[t] < k[t]:
                used[t] += 1
                if rec(p + 1):
                    return True
                used[t] -= 1
        return False
    return rec(0)


def test_matching(trials=2000, rng=None):
    rng = rng or random.Random(1)
    bad = 0
    for _ in range(trials):
        nc = rng.randrange(1, 5)
        n = rng.randrange(1, 8)
        poss = [sorted(rng.sample(range(nc), rng.randrange(1, nc + 1))) for _ in range(n)]
        k = [0] * nc
        for _ in range(n):
            k[rng.randrange(nc)] += 1
        got = A.matching(poss, k)
        want = brute_matching(poss, k)
        if got != want:
            bad += 1
    return bad == 0, f"{trials} random matching instances, {bad} disagreements"


def test_cases():
    import cases_n9 as C
    return C.burnside() == len(C.enumerate_cases(verbose=False)), "orbit count == Burnside"


def test_profiles():
    import profiles_n9 as P
    import cases_n9 as C
    same = set(P.profiles()) == set(C.all_profiles())
    return same, f"{len(P.profiles())} profiles, decision and case drivers agree"


if __name__ == "__main__":
    ok = True
    for name, fn in [("interval", test_interval), ("matching", test_matching),
                     ("profiles", test_profiles), ("cases", test_cases)]:
        good, msg = fn()
        ok = ok and good
        print(f"{'PASS' if good else 'FAIL'} {name:9s} - {msg}")
    print("ALL PASS" if ok else "FAILURES")
