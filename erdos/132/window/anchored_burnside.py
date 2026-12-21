#!/usr/bin/env python3
"""Anchored case counts for odd n = 2k+1 (the (11,5) and (13,6) window).

Same combinatorial setup as ../n9/cases_n9.py: the diameter is 1 and a
diametral pair A,B is fixed.  Items are (i,j,s), i,j in 0..k-1, where label
k-1 is the diameter class (|PA|^2 = 1) and the others are the non-diameter
squared classes; s is the mirror sign.  A case has n-2 = 2k-1 items.
q = number of incidences with the diameter label, and m_D >= 1 + q
(AB itself is a diameter pair), so q <= qmax = k+1 because m_D <= k+2.

Gauge group: permutations of the k-1 non-diameter classes (the diameter
label is fixed) x (A<->B) x (mirror), order 4(k-1)!.

Burnside with a q counter: a fixed subset is a union of cycles; a cycle of
length L whose items have q-weight e contributes L items and L*e to q.
Validation: n = 9 (k = 4) must give the published 129,313 orbits (q <= 5).
"""
from itertools import permutations

def qweight(it, d):
    return (1 if it[0] == d else 0) + (1 if it[1] == d else 0)

def items_of(k):
    d = k - 1
    return [(i, j, s) for i in range(k) for j in range(k) for s in (1, -1)], d

def image(it, perm, d, swap, mir):
    i, j, s = it
    a, b = perm[i], perm[j]
    if i == d: a = d
    if j == d: b = d
    if swap:
        a, b = b, a
    if mir:
        s = -s
    return (a, b, s)

def cycles(it_list, perm, d, swap, mir):
    seen = set(); out = []
    for p in it_list:
        if p in seen:
            continue
        L = 0; cur = p
        while cur not in seen:
            seen.add(cur); L += 1
            cur = image(cur, perm, d, swap, mir)
        out.append((L, qweight(p, d)))
    return out

def burnside(k, qmax=None):
    it_list, d = items_of(k)
    need = 2 * k - 1
    if qmax is None:
        qmax = k + 1
    total = 0; nperm = 0
    for perm in permutations(range(k - 1)):
        perm = list(perm) + [k - 1]
        for swap in (False, True):
            for mir in (False, True):
                nperm += 1
                dp = [[0] * (qmax + 1) for _ in range(need + 1)]
                dp[0][0] = 1
                for L, e in cycles(it_list, perm, d, swap, mir):
                    nd = [row[:] for row in dp]
                    for t in range(need + 1 - L):
                        for q in range(qmax + 1 - L * e):
                            if dp[t][q]:
                                nd[t + L][q + L * e] += dp[t][q]
                    dp = nd
                total += sum(dp[need])
    assert total % nperm == 0
    return total // nperm, nperm

def main():
    print("Anchored cases for odd n = 2k+1 (diameter pair fixed)")
    print("k  n  qmax  group  orbits(q<=qmax)")
    known = {4: 129313}
    for k in (2, 3, 4, 5, 6):
        b, g = burnside(k)
        tag = f"  [published {known[k]}]" if k in known else ""
        print(f"{k:2d} {2*k+1:2d} {k+1:4d} {g:5d}  {b}{tag}")
        if k in known:
            assert b == known[k]
    print()
    print("For comparison: the completed n=9 search used all 129,313 orbits")
    print("(16 profiles, about one hour on 16 cores).")

if __name__ == "__main__":
    main()
