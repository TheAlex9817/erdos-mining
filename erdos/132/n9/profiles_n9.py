#!/usr/bin/env python3
"""Erdos #132, n = 9: the multiplicity profiles a counterexample could have.

A counterexample has EXACTLY ONE rare class (Hopf-Pannwitz: the diameter is
always rare).  By Theorem A (../structural/README.md), for n = 9 the number
of distance classes is k = floor(n/2) = 4 exactly, the rare class is the
diameter D with m_D <= (n+3)/2 = 6, and every other class has >= n+1 = 10.

Total pairs C(9,2) = 36, so the profiles are the multisets
    {a, b, c, m_D},  a >= b >= c >= 10,  1 <= m_D <= 6,  a+b+c+m_D = 36.

This script derives them and re-checks the reduction arithmetic exactly.
"""

N = 9
T = N * (N - 1) // 2
K = N // 2


def profiles():
    out = []
    for mD in range(1, K + 3):          # 1 .. 6
        rest = T - mD
        for a in range((rest + 2) // 3, rest - 19):   # a >= b >= c >= 10
            for b in range(min(a, rest - a), 0, -1):
                c = rest - a - b
                if 10 <= c <= b <= a:
                    out.append((a, b, c, mD))
    return sorted(set(out), reverse=True)


def main():
    ps = profiles()
    print(f"n = {N}, pairs = {T}, k = floor(n/2) = {K}")
    print("Theorem A arithmetic, k = 1..8: 1+(k-1)(n+1) <= C(n,2) <= n+(k-1)(n+1)")
    possible = []
    for k in range(1, 9):
        lo = 1 + (k - 1) * (N + 1)
        hi = N + (k - 1) * (N + 1)
        if lo <= T <= hi:
            possible.append(k)
            print(f"   k={k}: possible ({lo} <= {T} <= {hi})")
    print("   possible k:", possible, " (only k = n//2)")
    assert possible == [K]
    print("counterexample profile: (a,b,c,m_D), a>=b>=c>=10, m_D<=6")
    print(f"{len(ps)} profiles:")
    for p in ps:
        assert sum(p) == T and p[3] <= 6 and p[0] >= p[1] >= p[2] >= 10
        print("   ", p)
    # independent re-derivation: all partitions of 36 into 4 parts with
    # exactly one part <= 9, then check the small part is <= 6
    cnt = 0
    bad = []
    for a in range(1, T + 1):
        for b in range(1, a + 1):
            for c in range(1, b + 1):
                d = T - a - b - c
                if not (1 <= d <= c):
                    continue
                p = (a, b, c, d)
                if sum(1 for m in p if m <= N) == 1:
                    cnt += 1
                    if p[3] > 6:
                        bad.append(p)
    print(f"check: {cnt} partitions of 36 into 4 parts with exactly one part <= 9;")
    print(f"       all have the small part <= 6: {not bad}  (violations: {bad})")
    assert cnt == len(ps) == 16 and not bad


if __name__ == "__main__":
    main()

