#!/usr/bin/env python3
"""Exact size of the search spaces for open cases of Erdős #1020.

For an r-uniform hypergraph on n vertices:
  N = C(n,r)          possible edges; families 2^N
  n!                  order of the symmetry group S_n
  orbits              number of S_n-orbits on families, by Burnside:
                      sum over cycle types lambda of 2^{o(lambda)} / z_lambda
                      where o(lambda) = number of cycles of the permutation
                      induced on r-subsets by a permutation of type lambda,
                      z_lambda = prod i^{m_i} m_i!.

Usage: obstacles.py   (writes a table; cases chosen to stay cheap)
"""
from math import comb, factorial, log10
from fractions import Fraction
from collections import Counter
from itertools import combinations
from functools import lru_cache

def partitions(n, maxp=None):
    if maxp is None or maxp > n: maxp = n
    if n == 0:
        yield []
        return
    for p in range(min(n, maxp), 0, -1):
        for rest in partitions(n - p, p):
            yield [p] + rest

def z_lambda(parts):
    z = 1
    for i, m in Counter(parts).items():
        z *= (i ** m) * factorial(m)
    return z

@lru_cache(maxsize=None)
def _subsets(n, r):
    subs = list(combinations(range(n), r))
    return subs, {s: i for i, s in enumerate(subs)}

def induced_cycles(n, r, parts):
    perm = list(range(n))
    pos = 0
    for p in parts:
        cyc = list(range(pos, pos + p))
        for i in range(p):
            perm[cyc[i]] = cyc[(i + 1) % p]
        pos += p
    subs, idx = _subsets(n, r)
    seen = [False] * len(subs)
    cycles = 0
    for i in range(len(subs)):
        if seen[i]:
            continue
        cycles += 1
        j = i
        while not seen[j]:
            seen[j] = True
            j = idx[tuple(sorted(perm[v] for v in subs[j]))]
    return cycles

@lru_cache(maxsize=None)
def orbits(n, r):
    tot = Fraction(0)
    for parts in partitions(n):
        tot += Fraction(2 ** induced_cycles(n, r, parts), z_lambda(parts))
    assert tot.denominator == 1
    return tot.numerator

def lg(x):
    return f"10^{log10(x):.1f}" if x > 0 else "0"

def main():
    assert orbits(3, 2) == 4, orbits(3, 2)   # sanity: 4 graphs on 3 vertices
    cases = [(4, 3), (4, 4), (5, 3)]
    print(f"{'r':>2} {'k':>2} {'n':>3} {'C(n,r)':>8} {'2^C(n,r)':>10} {'n!':>10} {'orbits':>10}", flush=True)
    for r, k in cases:
        for n in range(k * r, (r + 1) * k + 1):
            N = comb(n, r)
            print(f"{r:>2} {k:>2} {n:>3} {N:>8} {lg(2**N):>10} {lg(factorial(n)):>10} {lg(orbits(n,r)):>10}", flush=True)

if __name__ == "__main__":
    main()
