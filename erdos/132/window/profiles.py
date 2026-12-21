#!/usr/bin/env python3
"""Admissible multiplicity profiles of the open pairs, Erdos #132.

Reduction (../structural_fix/README.md): a counterexample has exactly one
rare class, the diameter, and every other class has >= n+1 pairs; the
diameter has 1 <= m_D <= min(n, C(n,2) - (k-1)(n+1)).

Two independent derivations:
  A. construct: m_D from 1..max_mD, then split the excess over n+1 among the
     k-1 other classes (non-increasing);
  B. brute force: all partitions of C(n,2) into exactly k parts with exactly
     one part <= n; the small part is then the diameter multiplicity.
They must agree.  For n = 2k the answer is the single forced profile.
"""
from math import comb

def partitions_into(parts, total):
    """non-increasing tuples of length 'parts' summing to total."""
    if total == 0:
        yield (0,) * parts
        return
    def rec(left, slots, cap, cur):
        if slots == 1:
            if 1 <= left <= cap:
                yield tuple(cur + [left])
            return
        for x in range(min(cap, left - (slots - 1)), 0, -1):
            yield from rec(left - x, slots - 1, x, cur + [x])
    yield from rec(total, parts, total, [])

def partitions_nonneg(parts, total):
    """non-increasing tuples of length 'parts' of non-negative ints summing to total."""
    if parts == 0:
        if total == 0:
            yield ()
        return
    def rec(left, slots, cap, cur):
        if slots == 1:
            if 0 <= left <= cap:
                yield tuple(cur + [left])
            return
        for x in range(min(cap, left), -1, -1):
            yield from rec(left - x, slots - 1, x, cur + [x])
    yield from rec(total, parts, total, [])

def profiles_construct(n, k):
    T = comb(n, 2)
    max_mD = min(n, T - (k - 1) * (n + 1))
    out = set()
    for mD in range(1, max_mD + 1):
        extra = T - mD - (k - 1) * (n + 1)
        if extra < 0:
            continue
        for tail in partitions_nonneg(k - 1, extra):
            # tail is non-increasing; add n+1 to each
            out.add(tuple(sorted([mD] + [n + 1 + e for e in tail], reverse=True)))
    return sorted(out, reverse=True)

def profiles_brute(n, k):
    T = comb(n, 2)
    out = set()
    for p in partitions_into(k, T):
        if sum(1 for m in p if m <= n) == 1:
            out.add(p)
    return sorted(out, reverse=True)

def main():
    print("Erdos #132 window: admissible profiles of the open pairs")
    print("(n,k)  #A  #B  m_D range   forced?")
    pairs = [(10, 5), (11, 5), (12, 5), (12, 6), (13, 6)]
    for n, k in pairs:
        A = profiles_construct(n, k)
        B = profiles_brute(n, k)
        assert A == B, (n, k)
        mDs = [p[-1] for p in A]  # smallest entry is the diameter multiplicity
        forced = "FORCED (1,n+1,...,n+1)" if len(A) == 1 else ""
        print(f"({n:2d},{k})  {len(A):2d}  {len(B):2d}  [{min(mDs)},{max(mDs)}]   {forced}")
    print()
    for n, k in [(11, 5), (13, 6)]:
        ps = profiles_construct(n, k)
        print(f"all {len(ps)} admissible profiles of ({n},{k}) as (m_1>=...>=m_{{k-1}}; m_D):")
        for p in ps:
            print("   ", p)
    print()
    print("For n = 2k the profile is forced, so the lens search is exact;")
    print("for n = 2k+1 every profile needs its own anchored search.")

if __name__ == "__main__":
    main()
