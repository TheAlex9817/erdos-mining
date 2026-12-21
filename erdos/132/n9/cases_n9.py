#!/usr/bin/env python3
"""Gauge orbits of anchored cases for n = 9, k = 4, and their profiles.

A case is a 7-subset of the 32 item types (i, j, s), i, j in 0..3, s = +-1.
Gauge group (24 elements): permutations of u,v,w, A<->B, mirror.

For a case the anchor pair counts are
    base_t = #items with i=t or j=t   (t < 3),
    base_3 = 1 + #items with i=3 or j=3   (AB itself is a diameter pair).
A profile {a,b,c,m_D} (a>=b>=c>=10, m_D<=6, the diameter being m_D) is
compatible with the case iff m_D >= base_3 and the three values a,b,c can be
matched to base_0, base_1, base_2 (each at least).  The remaining
    k_t = count_t - base_t
pairs among the seven points must then realise class t exactly.

The orbit count is cross-checked with Burnside's lemma.
"""
from itertools import combinations, permutations
from anchored import ITEMS

GROUP = []
for perm in permutations(range(3)):
    pm = list(perm) + [3]
    for swap in (False, True):
        for mir in (False, True):
            def g(it, pm=pm, swap=swap, mir=mir):
                i, j, s = it
                a, b = pm[i], pm[j]
                if swap:
                    a, b = b, a
                if mir:
                    s = -s
                return (a, b, s)
            GROUP.append(g)


def image(case, g):
    return tuple(sorted(g(it) for it in case))


def canon(case):
    return min(image(case, g) for g in GROUP)


def qweight(it):
    return (1 if it[0] == 3 else 0) + (1 if it[1] == 3 else 0)


def base(case):
    b = [0, 0, 0, 0]
    for it in case:
        b[it[0]] += 1
        b[it[1]] += 1
    b[3] += 1
    return tuple(b)


def compatible(prof, basev):
    a, bb, c, mD = prof
    if mD < basev[3]:
        return False
    bs = sorted(basev[:3])
    return c >= bs[0] and bb >= bs[1] and a >= bs[2]


def all_profiles():
    out = []
    for mD in range(1, 7):
        rest = 36 - mD
        for a in range((rest + 2) // 3, rest - 19):
            for b in range((rest - a + 1) // 2, min(a, rest - a - 10) + 1):
                c = rest - a - b
                if 10 <= c <= b:
                    out.append((a, b, c, mD))
    return sorted(set(out), reverse=True)


def enumerate_cases(verbose=True):
    seen = {}
    for comb in combinations(range(32), 7):
        case = [ITEMS[t] for t in comb]
        if sum(qweight(it) for it in case) > 5:
            continue
        c = canon(case)
        if c not in seen:
            seen[c] = base(case)
    if verbose:
        print(f"gauge orbits of cases: {len(seen)}")
    return seen


def bucket(seen):
    profs = all_profiles()
    out = {p: [] for p in profs}
    for case, bv in seen.items():
        for p in profs:
            if compatible(p, bv):
                out[p].append((case, bv))
    return out


def burnside(maxq=5):
    """Orbits of 7-subsets of the 32 items with q <= maxq, by Burnside:
    fixed subsets are unions of cycles; a cycle of length L and q-type e
    contributes L to the size and L*e to q."""
    total = 0
    for g in GROUP:
        seen = set()
        cycles = []
        for it in ITEMS:
            if it in seen:
                continue
            L, cur = 0, it
            while cur not in seen:
                seen.add(cur)
                L += 1
                cur = g(cur)
            cycles.append((L, qweight(it)))
        dp = [[0] * (maxq + 1) for _ in range(8)]
        dp[0][0] = 1
        for L, e in cycles:
            nd = [row[:] for row in dp]
            for t in range(8 - L):
                for qq in range(maxq + 1 - L * e):
                    nd[t + L][qq + L * e] += dp[t][qq]
            dp = nd
        total += sum(dp[7])
    assert total % 24 == 0, total
    return total // 24


if __name__ == "__main__":
    import time
    t0 = time.time()
    seen = enumerate_cases()
    print(f"elapsed {time.time()-t0:.1f}s  burnside(q<=5) = {burnside()}")
    bk = bucket(seen)
    totpairs = sum(len(v) for v in bk.values())
    print(f"compatible (case, profile) pairs: {totpairs}")
    for p in bk:
        print(f"  {p}: {len(bk[p])}")
