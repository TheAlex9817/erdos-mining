#!/usr/bin/env python3
"""Exact combinatorial counts for the lens reduction, Erdos #132, even n = 2k.

The lens reduction (../structural_even/README.md): a counterexample with
n = 2k points has the forced profile (1, n+1, ..., n+1).  Fix the unique
diametral pair A=(0,0), B=(1,0).  The other 2k-2 points lie in the lens and
are labelled by (i,j,s): |PA|^2 = u_i, |PB|^2 = u_j (i,j in 0..k-2),
s = sign of the y-coordinate.  A case is a (2k-2)-subset of the
2(k-1)^2 labels, at most one point per label+sign.  Gauge group:
S_{k-1} on the classes x (A<->B) x (mirror), of order 4(k-1)!.

Everything below is exact integer arithmetic.  burnside_orbits() is an
independent implementation (the cross-check against lens.py is printed).
"""
from itertools import permutations
from math import comb, factorial, gcd

def positions(nc):
    return [(i, j, s) for i in range(nc) for j in range(nc) for s in (1, -1)]

def image(it, perm, swap, mir):
    i, j, s = it
    a, b = perm[i], perm[j]
    if swap:
        a, b = b, a
    if mir:
        s = -s
    return (a, b, s)

def cycle_lengths(nc, perm, swap, mir):
    seen = set(); cycles = []
    for p in positions(nc):
        if p in seen:
            continue
        L = 0; cur = p
        while cur not in seen:
            seen.add(cur); L += 1
            cur = image(cur, perm, swap, mir)
        cycles.append(L)
    return cycles

def fixed_count(cycles, need):
    dp = [0] * (need + 1); dp[0] = 1
    for L in cycles:
        nd = dp[:]
        for t in range(L, need + 1):
            nd[t] += dp[t - L]
        dp = nd
    return dp[need]

def burnside_orbits(k):
    nc = k - 1; need = 2 * k - 2
    total = 0; nperm = 0
    for perm in permutations(range(nc)):
        for swap in (False, True):
            for mir in (False, True):
                nperm += 1
                total += fixed_count(cycle_lengths(nc, perm, swap, mir), need)
    assert total % nperm == 0
    return total // nperm

def canon_full(case, nc):
    """Complete orbit invariant: minimum over the whole gauge group."""
    best = None
    for perm in permutations(range(nc)):
        for swap in (False, True):
            for mir in (False, True):
                img = tuple(sorted(image(it, perm, swap, mir) for it in case))
                if best is None or img < best:
                    best = img
    return best

def covering_orbits(k):
    """Covering set of lens.enumerate_cases(k), deduplicated by canon_full."""
    import lens
    cases = lens.enumerate_cases(k)
    seen = set()
    for c in cases:
        seen.add(canon_full(c, k - 1))
    return len(cases), len(seen)

def main():
    print("Erdos #132 window: exact lens case counts (even n = 2k)")
    print("k  n  raw C(2(k-1)^2, 2k-2)   Burnside orbits   lens.burnside  covering/dedup")
    for k in range(2, 7):
        nc = k - 1; need = 2 * k - 2
        raw = comb(2 * nc * nc, need)
        b = burnside_orbits(k)
        import lens
        bl = lens.burnside_orbits(k)
        line = f"{k:2d} {2*k:2d} {raw:22d} {b:16d} {bl:14d}"
        if k <= 4:
            ncov, nded = covering_orbits(k)
            line += f"   {ncov}/{nded}"
            assert nded == b
        elif k == 5:
            line += "   (see make_reps.py: 970582 covering cases)"
        print(line)
        assert b == bl
    print()
    print("raw counts are the label-subset counts before gauge reduction;")
    print("Burnside orbits is the number of gauge classes (the exact work unit).")

if __name__ == "__main__":
    main()
