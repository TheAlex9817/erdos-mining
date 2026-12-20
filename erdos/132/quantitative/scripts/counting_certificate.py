#!/usr/bin/env python3
"""Exact certificate for the pair-counting reduction (Erdos #132 quantitative line).

Facts certified here, all with exact integer/rational arithmetic:

  Lemma 1 (pair count).  For an n-point set with k realised distances and R
  rare ones (1 <= m(d) <= n):
        R >= (k(n+1) - C(n,2)) / n .
  Equivalently, with T = C(n,2), a multiplicity profile with k classes and R
  rare classes exists iff  R + (k-R)(n+1) <= T  (popular classes are unbounded
  above, rare classes are bounded by n).

  Corollary.  If k >= floor(n/2) + s with s >= 1 then
        R >= s+1 (n odd),      R >= s+2 (n even).

  Tightness for odd n.  For n = 2t+1 and k = t+1 the bound reads exactly
  R >= 2 and it is attained arithmetically by
        (2t+2, ..., 2t+2, r1, r2)   with r1 + r2 = t + 2, 1 <= r1, r2 <= 2t+1.
  Hence no argument using only sum(m) = C(n,2) can improve R >= 2 for odd n
  at k = floor(n/2)+1: the obstruction is geometric, not numerical.

Run:  python3 scripts/counting_certificate.py
"""
from fractions import Fraction
from math import comb, ceil


def pair_bound(n, k):
    """Lemma 1 lower bound on the number of rare classes, as an exact Fraction."""
    return Fraction(k * (n + 1) - comb(n, 2), n)


def min_rare_by_bruteforce(n, k):
    """Min #(parts <= n) over ALL multisets of k positive ints summing to C(n,2)."""
    T = comb(n, 2)
    if k > T:
        return None
    best = [None, None]

    def rec(rem, parts, last, acc):
        if parts == 0:
            if rem == 0:
                r = sum(1 for x in acc if x <= n)
                if best[0] is None or r < best[0]:
                    best[0] = r
                    best[1] = tuple(sorted(acc, reverse=True))
            return
        if rem < parts * last:
            return
        for x in range(last, rem // parts + 1):
            rec(rem - x, parts - 1, x, acc + [x])

    rec(T, k, 1, [])
    return best[0], best[1]


def check_pair_bound_against_bruteforce(nmax=10):
    """For every n <= nmax and every k, brute force must equal ceil(Lemma 1)."""
    rows = []
    for n in range(3, nmax + 1):
        T = comb(n, 2)
        for k in range(1, min(T, 12) + 1):
            brute = min_rare_by_bruteforce(n, k)
            if brute is None:
                continue
            b = pair_bound(n, k)
            formula = max(0, ceil(b))
            formula = min(formula, k)
            assert brute[0] == formula, (n, k, brute[0], formula, float(b))
            assert brute[1] is None or sum(brute[1]) == T
            rows.append((n, k, brute[0]))
    return len(rows)


def check_corollary_constants(nmax=2000):
    """k >= floor(n/2)+s implies R >= s+1 (odd) / s+2 (even), exactly."""
    checked = 0
    for n in range(5, nmax + 1):
        for s in range(1, n + 1):
            k = n // 2 + s
            b = pair_bound(n, k)
            if n % 2 == 1:
                assert b > s, (n, s, b)
            else:
                assert b > s + 1, (n, s, b)
            checked += 1
    return checked


def check_odd_tightness(nmax=201):
    """Odd n, k = t+1: the profile (2t+2)^(t-1), r1, r2 attains R = 2 exactly."""
    rows = []
    for n in range(5, nmax + 1, 2):
        t = n // 2
        T = comb(n, 2)
        if t < 2:
            continue
        # choose r1, r2 with r1 + r2 = t + 2 inside [1, n]
        r1 = min(t + 1, n)
        r2 = t + 2 - r1
        assert 1 <= r2 <= n
        prof = [n + 1] * (t - 1) + [r1, r2]
        assert len(prof) == t + 1 and sum(prof) == T, (n, prof, T)
        assert sum(1 for m in prof if m <= n) == 2
        assert sum(1 for m in prof if m > n) == t - 1
        rows.append((n, tuple(sorted(prof, reverse=True))))
    return rows


def check_even_boundary(nmax=200):
    """Even n = 2t, k = t+1: the bound R >= 3 is attained arithmetically."""
    rows = []
    for n in range(6, nmax + 1, 2):
        t = n // 2
        T = comb(n, 2)
        prof = [n + 1] * (t - 2) + [n, 1, 1]
        assert len(prof) == t + 1 and sum(prof) == T, (n, prof, T)
        assert sum(1 for m in prof if m <= n) == 3
        rows.append((n, tuple(sorted(prof, reverse=True))))
    return rows


def check_kmax_identity(nmax=200):
    """For a set with exactly one rare class, k <= floor((C(n,2)-1)/(n+1)) + 1."""
    rows = []
    for n in range(4, nmax + 1):
        T = comb(n, 2)
        kmax = (T - 1) // (n + 1) + 1
        # one rare class r in [1,n], k-1 popular classes >= n+1
        assert r_feasible(n, kmax)
        if kmax < T:
            assert not r_feasible(n, kmax + 1)
        rows.append((n, kmax))
    return rows


def r_feasible(n, k):
    """Can k classes exist with exactly one rare class?"""
    T = comb(n, 2)
    return any(1 <= r <= n and (k - 1) * (n + 1) <= T - r <= (k - 1) * T
               for r in range(1, n + 1))


def verify_all():
    return {
        "pair_bound_vs_bruteforce_cases": check_pair_bound_against_bruteforce(10),
        "corollary_cases": check_corollary_constants(2000),
        "odd_tight_profiles": check_odd_tightness(201),
        "even_boundary_profiles": check_even_boundary(200),
        "kmax_rows": check_kmax_identity(200),
    }


if __name__ == "__main__":
    res = verify_all()
    for key, val in res.items():
        if isinstance(val, list):
            print(f"{key}: OK  ({len(val)} rows, first={val[0]}, last={val[-1]})")
        else:
            print(f"{key}: OK  ({val} cases)")
    print("ALL EXACT COUNTS VERIFIED")
