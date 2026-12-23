#!/usr/bin/env python3
"""Exact verification of Chvatal's conjecture (Erdos #701) on small ground sets.

Ground set [n] = {0,...,n-1}.  A family is a frozenset of ints (bitmasks).
A down-set is a family closed under taking subsets.

Conjecture (Chvatal 1974): for every down-set F there is x with
    max{|F'| : F' subset of F, F' intersecting} <= |{A in F : x in A}|.

Intersecting follows Mathlib Set.Intersecting: all pairs (a,b), a=b included,
must be non-disjoint; hence no member is empty.

This prototype is for n <= 4 where all 2^(2^n) families are enumerated.
"""
from itertools import combinations


def subsets_of(n):
    return range(1 << n)


def is_downset(F):
    members = set(F)
    for A in members:
        B = A
        while True:
            if B not in members:
                return False
            if B == 0:
                break
            B = (B - 1) & A
    return True


def down_closure(sets):
    out = set()
    for A in sets:
        B = A
        while True:
            out.add(B)
            if B == 0:
                break
            B = (B - 1) & A
    return frozenset(out)


def intersecting(F):
    for A in F:
        if A == 0:
            return False
        for B in F:
            if A & B == 0:
                return False
    return True


def brute_max_intersecting(F):
    F = list(F)
    best = 0
    for mask in range(1 << len(F)):
        sub = [F[i] for i in range(len(F)) if mask >> i & 1]
        if len(sub) > best and intersecting(sub):
            best = len(sub)
    return best


def max_star(F, n):
    return max(sum(1 for A in F if A >> x & 1) for x in range(n))


def main():
    for n in range(1, 5):
        U = 1 << n
        ndown = 0
        worst_gap = None
        tight = []
        for fam in range(1 << U):
            F = frozenset(A for A in range(U) if fam >> A & 1)
            if not is_downset(F):
                continue
            ndown += 1
            m = brute_max_intersecting(F)
            s = max_star(F, n)
            gap = m - s
            if worst_gap is None or gap > worst_gap[0]:
                worst_gap = (gap, sorted(F), m, s)
            if gap == 0 and m > 0:
                tight.append((sorted(F), m, s))
        print(f"n={n}: downsets={ndown} worst gap={worst_gap[0]} "
              f"at F={worst_gap[1]} m={worst_gap[2]} maxstar={worst_gap[3]}")
        print(f"   tight with m>0: {len(tight)}")
        for F, m, s in tight[:12]:
            print(f"     F={F} m={m}")


if __name__ == "__main__":
    main()
