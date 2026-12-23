#!/usr/bin/env python3
"""Independent brute-force enumerator for Erdos #287 (distinct unit fractions).

Enumerates every set 2 <= n_1 < ... < n_k <= N with sum 1/n_i = 1, using
exact rational arithmetic (fractions.Fraction) and a safe floating-point
upper-bound prune.  Reports the maximum consecutive gap of every solution.

This is a deliberately simple second implementation used to cross-check the
C searcher (search287.c) on small N.
"""
import sys
from fractions import Fraction


def enumerate_solutions(N, target=Fraction(1), lo=2):
    # suffix_max[d] = sum_{i=d}^{N} 1/i as float (upper bound with margin used
    # only for pruning; exactness is checked with Fraction at every node).
    suf = [0.0] * (N + 2)
    for d in range(N, lo - 1, -1):
        suf[d] = suf[d + 1] + 1.0 / d
    sols = []

    def rec(rem, last, cur):
        if rem == 0:
            sols.append(tuple(cur))
            return
        # next denominator must satisfy 1/d <= rem  =>  d >= ceil(q/p)
        d0 = max(last + 1, -(-rem.denominator // rem.numerator))
        for d in range(d0, N + 1):
            unit = Fraction(1, d)
            if unit > rem:
                break
            rest = rem - unit
            # conservative prune: even taking every denominator left
            # (all of them) cannot reach `rest`
            if rest != 0 and float(rest) > suf[d + 1] * (1 + 1e-12) + 1e-12:
                continue
            rec(rest, d, cur + [d])

    rec(target, lo - 1, [])
    return sols


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    sols = enumerate_solutions(N)
    sols.sort(key=lambda s: (len(s), s))
    print(f"N={N} solutions={len(sols)}")
    for s in sols:
        gaps = [b - a for a, b in zip(s, s[1:])]
        print(" ".join(map(str, s)), " maxgap=", max(gaps) if gaps else 0)
    # exact re-verification of every solution
    for s in sols:
        assert len(set(s)) == len(s) and s[0] > 1
        assert sum(Fraction(1, x) for x in s) == 1
    # nothing outside the list: recompute with a second, independent method
    # (recursive descent on the smallest missing denominator is the same tree,
    # so instead we check the complement by a full powerset for tiny N)
    if N <= 12:
        import itertools
        found = set(sols)
        brute = set()
        for k in range(1, N):
            for c in itertools.combinations(range(2, N + 1), k):
                if sum(Fraction(1, x) for x in c) == 1:
                    brute.add(c)
        assert brute == found, (brute ^ found)
        print(f"powerset cross-check for N={N}: OK ({len(brute)} solutions)")


if __name__ == "__main__":
    main()
